#!/usr/bin/env python3
"""WiFi Vision PC: experimental RF-motion sensing, not a person detector."""
from collections import deque
from dataclasses import dataclass, replace
import math
import os
from pathlib import Path
import platform
import random
import re
import shutil
import statistics
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parent

@dataclass
class Sample:
    vector: list
    signal: float
    unit: str
    key: str
    detail: str
    floor: float
    frames: int = 1
    packet_changes: tuple = ()
    rx_packets: int | None = None
    station: str | None = None
    instant_signal: float | None = None
    average_signal: float | None = None
    beacon_signal: float | None = None
    signal_source: str | None = None


def command(args):
    try:
        flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        env = dict(os.environ, LC_ALL='C') if os.name != 'nt' else None
        p = subprocess.run(args, capture_output=True, text=True, errors='replace',
                           timeout=4, creationflags=flags, env=env)
        return p.stdout + '\n' + p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        raise RuntimeError(str(e)) from e


def parse_windows(text, interface=None):
    # English netsh output, with optional newer RSSI field.
    blocks = re.split(r'(?im)^\s*Name\s*:\s*', text)[1:]
    for block in blocks:
        lines = block.splitlines()
        if not lines:
            continue
        name = lines[0].strip()
        if interface and name.casefold() != interface.casefold():
            continue
        fields = {}
        for line in lines[1:]:
            m = re.match(r'^\s*([^:]+?)\s*:\s*(.*)$', line)
            if m:
                fields[m[1].strip().lower()] = m[2].strip()
        if fields.get('state', '').lower() != 'connected':
            continue
        rssi = re.match(r'^(-?\d+(?:\.\d+)?)', fields.get('rssi', ''))
        quality = re.match(r'^(\d+)\s*%', fields.get('signal', ''))
        if rssi and -120 <= float(rssi[1]) < 0:
            value, unit, floor = float(rssi[1]), 'dBm', 2.0
        elif quality and 0 <= int(quality[1]) <= 100:
            value, unit, floor = float(quality[1]), '% quality', 4.0
        else:
            continue
        ap = fields.get('ap bssid', fields.get('bssid', fields.get('ssid', '?')))
        key = f'windows:{name}:{ap}:{fields.get("channel", "?")}:{unit}'
        return Sample([value], value, unit, key, f'Windows WLAN / {name}', floor)
    if 'location' in text.lower() or 'access is denied' in text.lower():
        raise RuntimeError('Windows may require Location permission for WLAN readings. Settings > Privacy & security > Location.')
    raise RuntimeError('No connected Wi-Fi interface with readable signal. Check Wi-Fi, interface name and English netsh output.')


def parse_iw_link(text, iface):
    ap = re.search(r'(?im)^\s*Connected to\s+([0-9a-f:]{17})', text)
    rssi = re.search(r'(?im)^\s*signal:\s*(-?\d+(?:\.\d+)?)\s*dBm', text)
    if not ap or not rssi:
        return None
    value = float(rssi[1])
    if not -120 <= value < 0:
        return None
    freq = re.search(r'(?im)^\s*freq:\s*(\d+)', text)
    rx = re.search(r'(?im)^\s*RX:\s*\d+ bytes\s*\((\d+) packets\)', text)
    key = f'linux:{iface}:{ap[1].lower()}:{freq[1] if freq else "?"}'
    return Sample([value], value, 'dBm', key, f'Linux iw / {iface}', 2.0,
                  rx_packets=int(rx[1]) if rx else None, station=ap[1].lower(),
                  instant_signal=value, signal_source='instant')


def station_signal(text,label):
    match=re.search(r'^\s*'+re.escape(label)+r':\s*(-?\d+(?:\.\d+)?)\b',text,re.M)
    value=float(match[1]) if match else None
    return value if value is not None and -120<=value<0 else None


def use_station_signal(sample,text,requested_source):
    if expected_station:=sample.station:
        station=re.search(r'^Station\s+([\da-f:]{17})\b',text,re.M|re.I)
        if not station or station[1].lower()!=expected_station:
            text=''
    average=station_signal(text,'signal avg')
    beacon=station_signal(text,'beacon signal avg')
    candidates={'instant':sample.signal,'average':average,'beacon':beacon}
    source=requested_source if candidates[requested_source] is not None else 'instant'
    value=candidates[source]
    label={'instant':'instant RSSI','average':'driver-averaged RSSI','beacon':'averaged beacon RSSI'}[source]
    detail=f'{sample.detail} · {label}'
    if source!=requested_source:
        detail+=' (requested reading unavailable)'
    return replace(sample,vector=[value],signal=value,key=f'{sample.key}:{source}',detail=detail,
                   average_signal=average,beacon_signal=beacon,signal_source=source)


class WifiReader:
    def __init__(self, iface=None, rssi_source='average'):
        self.iface = iface
        self.rssi_source = rssi_source
        self.os = platform.system()
        self.selected = None

    def read(self):
        if self.os == 'Windows':
            sample = parse_windows(command(['netsh', 'wlan', 'show', 'interfaces']), self.iface or self.selected)
            if not self.selected:
                self.selected = sample.detail.split(' / ', 1)[1]
            return sample
        if self.os != 'Linux':
            raise RuntimeError('Supported operating systems: Windows and Linux.')
        if shutil.which('iw'):
            if self.iface or self.selected:
                interfaces = [self.iface or self.selected]
            else:
                interfaces = re.findall(r'(?m)^\s*Interface\s+(\S+)', command(['iw', 'dev']))
            for name in interfaces:
                s = parse_iw_link(command(['iw', 'dev', name, 'link']), name)
                if s:
                    self.selected = name
                    # Query the associated peer only. An unavailable station statistic falls back to link RSSI.
                    try:
                        station=command(['iw','dev',name,'station','get',s.station])
                    except RuntimeError:
                        station=''
                    return use_station_signal(s,station,self.rssi_source)
            raise RuntimeError('No associated Wi-Fi interface found by iw. Connect Wi-Fi and check --interface.')
        # /proc/net/wireless is a compatibility fallback, not supported by every driver.
        try:
            rows = Path('/proc/net/wireless').read_text().splitlines()[2:]
        except OSError:
            rows = []
        for row in rows:
            if ':' not in row:
                continue
            name, values = row.split(':', 1)
            name = name.strip()
            if (self.iface or self.selected) and name != (self.iface or self.selected):
                continue
            try:
                q, value = map(float, values.split()[1:3])
            except (ValueError, IndexError):
                continue
            if q > 0 and -120 <= value < 0:
                self.selected = name
                return Sample([value], value, 'dBm', f'proc:{name}', f'Linux /proc / {name} (AP changes not detectable)', 2.0)
        raise RuntimeError('No readable Wi-Fi data. Install iw (e.g. sudo apt install iw), then connect to your router.')


def csi_record(header, data):
    size = struct.unpack_from('<I', header, 0)[0]
    rx, tx = header[46], header[47]
    n = struct.unpack_from('<I', header, 52)[0]
    flags = struct.unpack_from('<I', header, 92)[0]
    mac = header[68:74].hex(':')
    if not (1 <= rx <= 8 and 1 <= tx <= 8 and 8 <= n <= 4096 and size == 4 * rx * tx * n == len(data)):
        return None
    # Group log-amplitudes per antenna/stream. Center by median to reduce common gain shifts.
    magnitudes = [20*math.log10(max(1, math.hypot(i, q))) for i, q in struct.iter_unpack('<hh', data)]
    center = statistics.median(magnitudes)
    if center <= 0:
        return None
    vector = []
    groups = min(24, n // 2)
    for stream in range(rx * tx):
        start = stream * n
        for g in range(groups):
            a, b = start + g*n//groups, start + (g+1)*n//groups
            vector.append(statistics.median(magnitudes[a:b]) - center)
    signature = (rx, tx, n, flags & 0x0002ff00)
    return mac, signature, vector, center


class FeitReader:
    """Tail FeitCSI's documented 272-byte-header binary capture format."""
    def __init__(self, path, mac):
        self.path = Path(path)
        self.mac = mac.lower()
        self.offset = 0
        self.signature = None
        self.identity = None
        self.generation = 0
        self.last_vec = None
        self.last_packet_t = None

    def read(self):
        try:
            f = self.path.open('rb')
        except OSError as e:
            raise RuntimeError(f'Waiting for FeitCSI capture: {self.path.name}') from e
        vectors, levels, changes = [], [], []
        with f:
            stat = os.fstat(f.fileno())
            identity = (stat.st_dev, stat.st_ino)
            if self.identity is not None and (identity != self.identity or stat.st_size < self.offset):
                self.offset, self.signature = 0, None
                self.generation += 1
                self.last_vec = None
                self.last_packet_t = None
            self.identity = identity
            f.seek(self.offset)
            # Bounded work per update. Only complete records advance the offset.
            for _ in range(512):
                header = f.read(272)
                if len(header) < 272:
                    break
                size = struct.unpack_from('<I', header)[0]
                if not 0 < size <= 4*8*8*4096:
                    raise RuntimeError('Invalid FeitCSI record size; use a new raw .dat capture file.')
                data = f.read(size)
                if len(data) < size:
                    break
                self.offset = f.tell()
                if header[68:74].hex(':') != self.mac:
                    continue
                record = csi_record(header, data)
                if record is None:
                    continue
                _, signature, vec, center = record
                if self.signature is None:
                    self.signature = signature
                if signature != self.signature:
                    continue
                stamp = struct.unpack_from('<Q', header, 12)[0] / 1e6
                # The documented capture timestamp is host microseconds. Do not
                # present buffered historical captures as live radio measurements.
                if stamp > 1_000_000_000 and abs(time.time()-stamp) > 3:
                    continue
                if self.last_vec is not None and (not stamp or not self.last_packet_t or 0 < stamp-self.last_packet_t < .5):
                    changes.append(statistics.median(abs(x-y) for x,y in zip(vec,self.last_vec)))
                self.last_vec, self.last_packet_t = vec, stamp
                vectors.append(vec)
                levels.append(center)
            if stat.st_size - self.offset > 2_000_000:
                raise RuntimeError('CSI reader is falling behind. Use a fresh capture and lower frame rate.')
        if not vectors:
            raise RuntimeError('Waiting for new CSI frames matching the selected source MAC and initial format.')
        vec = [statistics.median(col) for col in zip(*vectors)]
        key = f'csi:{self.generation}:{self.mac}:{self.signature}'
        return Sample(vec, statistics.median(levels), 'relative dB', key,
                      f'FeitCSI / {self.signature[2]} subcarriers / {len(vectors)} frames in sample', .55, len(vectors), tuple(changes))


def quantile(values, p):
    v = sorted(values)
    pos = (len(v)-1)*p
    lo = int(pos)
    hi = min(lo+1, len(v)-1)
    return v[lo]+(v[hi]-v[lo])*(pos-lo)


