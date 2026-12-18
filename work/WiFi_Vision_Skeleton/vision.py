#!/usr/bin/env python3
"""WiFi Vision Skeleton: local, experimental sensing and illustrative avatars."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import random
import re
import shutil
import subprocess
import threading
import time
import webbrowser
from radio import WifiReader, FeitReader
from engine import Engine

ROOT=Path(__file__).resolve().parent

class Demo:
    """Explicitly synthetic UI demonstration, never used to train a live model."""
    def __init__(self):
        self.start=time.monotonic(); self.history=[]; self.last=-1; self.rng=random.Random(542)
    def state(self,now):
        tick=int((now-self.start)*8); phase=(now-self.start)%35
        stages=[(7,'none'),(14,'walking'),(21,'jumping'),(28,'running'),(35,'sitting')]
        pose=next(p for end,p in stages if phase<end)
        amp={'none':.15,'walking':2.4,'jumping':5,'running':4,'sitting':.18}[pose]
        signal=-56+amp*math.sin(phase*({'jumping':9,'running':12}.get(pose,5)))+.2*self.rng.random()
        motion=abs(amp*math.sin(phase*7))
        if tick!=self.last:
            self.history=(self.history+[{'t':now,'signal':signal,'motion':motion}])[-240:]; self.last=tick
        return dict(mode='demo',status='Simulated activity' if pose!='none' else 'Simulated quiet link',pose=pose,prediction=pose if pose!='none' else 'unknown',margin=None,signal=signal,unit='synthetic dBm',detail='Generated example data - no radio connected',motion=motion,threshold=1,age=0,calibration=None,error=None,message='Demo cycles through sample animations. No measurements or human detection.',history=self.history,vector=[math.sin(i*.4+phase)*amp for i in range(48)],recording=None,counts={},model=False,report=None,feature_ready=False,can_calibrate=False,packet_count=0)

def diagnose():
    print('WiFi Vision | read-only hardware report')
    for args in [['uname','-r'],['lspci','-nnk'],['lsusb'],['iw','dev']]:
        if not shutil.which(args[0]): print(args[0]+': not installed'); continue
        try:
            r=subprocess.run(args,capture_output=True,text=True,timeout=5)
            out=r.stdout.strip() or r.stderr.strip()
            if args[0]=='lspci':
                lines=out.splitlines(); out='\n'.join(line for i,l in enumerate(lines) if 'network controller' in l.lower() or 'wireless' in l.lower() for line in lines[i:i+4]) or 'No PCI wireless controller identified.'
            print('\n$ '+' '.join(args)+'\n'+out)
        except (OSError,subprocess.TimeoutExpired) as e: print(e)
    try:
        s=WifiReader().read(); print(f'\nConnected Wi-Fi: {s.detail}, {s.signal} {s.unit}')
    except RuntimeError as e: print('\nNo RSSI reading: '+str(e))
    print('\nCSI availability must be checked against chipset, driver, and capture tool documentation. Monitor mode is not sufficient.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(); modes.add_argument('--demo',action='store_true'); modes.add_argument('--csi-file',type=Path)
    p.add_argument('--source-mac'); p.add_argument('--interface'); p.add_argument('--check',action='store_true'); p.add_argument('--diagnose',action='store_true')
    p.add_argument('--port',type=int,default=8765); p.add_argument('--interval',type=float); p.add_argument('--no-browser',action='store_true')
    a=p.parse_args()
    if a.diagnose: diagnose(); return 0
    if a.csi_file and not re.fullmatch(r'(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}',a.source_mac or ''): p.error('CSI mode requires --source-mac for your own authorized transmitter.')
    if a.source_mac and not a.csi_file: p.error('--source-mac requires --csi-file')
    if not 1024<=a.port<=65535: p.error('Port must be between 1024 and 65535.')
    mode='demo' if a.demo else 'csi' if a.csi_file else 'rssi'
    interval=a.interval if a.interval is not None else .15 if mode=='csi' else .5
    if not .08<=interval<=1: p.error('Interval must be between .08 and 1 seconds.')
    # A new capture avoids accidentally replaying old activity as live measurements.
    if mode=='csi' and a.csi_file.exists() and a.csi_file.stat().st_size>0:
        p.error('Use a new empty or not-yet-created capture file. Start this app before starting capture.')
    demo=Demo() if a.demo else None
    reader=None if a.demo else FeitReader(a.csi_file,a.source_mac) if a.csi_file else WifiReader(a.interface)
    if a.check:
        if demo: print('Demo available; no actual sensor used.'); return 0
        if mode=='csi': print('CSI reader configured; start a fresh FeitCSI capture after launching the dashboard.'); return 0
        try: s=reader.read(); print(f'{s.detail}: {s.signal:.2f} {s.unit}'); return 0
        except RuntimeError as e: print(e); return 1
    engine=Engine(mode); lock=threading.RLock(); stop=threading.Event()
    def sampler():
        while not stop.is_set():
            began=time.monotonic()
            try:
                s=reader.read()
                with lock: engine.feed(s,time.monotonic())
            except (RuntimeError,OSError,ValueError) as e:
                with lock:
                    # A short empty CSI poll is normal. A sustained gap resets the model.
                    if mode!='csi' or engine.last_t is None or time.monotonic()-engine.last_t>=1.8 or 'Waiting for' not in str(e):
                        engine.lost(str(e))
            stop.wait(max(.01,interval-(time.monotonic()-began)))
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def reply(self,body,code=200,kind='application/json; charset=utf-8'):
            if not isinstance(body,bytes): body=json.dumps(body,allow_nan=False).encode()
            self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'"); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
        def valid_host(self): return self.headers.get('Host') in (f'127.0.0.1:{a.port}',f'localhost:{a.port}')
        def do_GET(self):
            if not self.valid_host(): return self.reply({'error':'Forbidden'},403)
            if self.path=='/': return self.reply((ROOT/'dashboard.html').read_bytes(),kind='text/html; charset=utf-8')
            if self.path=='/api/state':
                with lock: state=demo.state(time.monotonic()) if demo else engine.state(time.monotonic())
                return self.reply(state)
            return self.reply({'error':'Not found'},404)
        def do_POST(self):
            if not self.valid_host() or self.headers.get('Origin')!=('http://'+self.headers.get('Host','')): return self.reply({'error':'Forbidden'},403)
            if demo: return self.reply({'error':'Demo does not accept live training or calibration.'},409)
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<=size<=1024: return self.reply({'error':'Invalid request size'},400)
                payload=json.loads(self.rfile.read(size) or b'{}')
                if not isinstance(payload,dict): raise ValueError('Invalid request.')
                with lock:
                    if self.path=='/api/calibrate': engine.calibrate(time.monotonic())
                    elif self.path=='/api/trial': engine.start_trial(payload.get('label'),time.monotonic())
                    elif self.path=='/api/train': engine.fit()
                    elif self.path=='/api/reset': engine.reset()
                    else: return self.reply({'error':'Not found'},404)
            except (ValueError,TypeError) as e: return self.reply({'error':str(e)},409)
            return self.reply({'ok':True})
    try: server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    except OSError as e: p.error(f'Cannot start local server: {e}. Try --port 8766.')
    thread=None
    if not demo: thread=threading.Thread(target=sampler,daemon=True); thread.start()
    url=f'http://127.0.0.1:{a.port}/'
    print(f'WiFi Vision Skeleton | {mode.upper()}\n{url}\nCtrl+C to stop. Use only with consent. No identity or real joint reconstruction.',flush=True)
    if not a.no_browser: threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        stop.set(); server.server_close()
        if thread: thread.join(timeout=5)
    return 0

if __name__=='__main__': raise SystemExit(main())
