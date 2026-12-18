import math
import struct
import tempfile
import time
import unittest
from pathlib import Path
from radio import Sample, FeitReader, parse_iw_link, parse_windows
from engine import Engine, features, train


def sample(v,key='a',packets=()):
    return Sample([v],v,'dBm',key,'test',2,1,packets)


def record(values, mac=bytes.fromhex('aabbccddeeff'), stamp=0, flags=0x200):
    h=bytearray(272); struct.pack_into('<I',h,0,len(values)*4);struct.pack_into('<Q',h,12,stamp)
    h[46:48]=bytes([1,1]);struct.pack_into('<I',h,52,len(values));h[68:74]=mac;struct.pack_into('<I',h,92,flags)
    return bytes(h)+b''.join(struct.pack('<hh',v,0) for v in values)


def trials(separated=True):
    result=[]
    for label,base in [('empty',0),('walking',3),('jumping',8)]:
        for i in range(3):
            result.append({'label':label,'features':[[((base if separated else 0)+i*.015+j*.006)*(1+k*.02) for k in range(12)] for j in range(4)]})
    return result


class Tests(unittest.TestCase):
    def test_iw(self):
        s=parse_iw_link('Connected to aa:bb:cc:dd:ee:ff (on wlan0)\n freq: 2412\n signal: -57 dBm\n','wlan0')
        self.assertEqual(s.signal,-57);self.assertIsNone(parse_iw_link('Not connected.','wlan0'))
    def test_windows(self):
        s=parse_windows('Name : Wi-Fi\n State : connected\n Signal : 76%\n Rssi : -62\n')
        self.assertEqual((s.signal,s.unit),(-62,'dBm'))
    def test_partial_csi_filter_and_delta(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'capture.dat'; now=int(time.time()*1e6)
            a=record([100,110,120,130,140,150,160,170],stamp=now)
            b=record([100,110,120,130,220,230,240,250],stamp=now+100000,flags=0x201)
            p.write_bytes(record([100]*8,mac=bytes.fromhex('112233445566'))+a+b[:100]);r=FeitReader(p,'aa:bb:cc:dd:ee:ff')
            s=r.read(); self.assertEqual(s.frames,1)
            with self.assertRaises(RuntimeError):r.read()
            with p.open('ab') as f:f.write(b[100:])
            s2=r.read(); self.assertEqual(s2.frames,1);self.assertEqual(len(s2.packet_changes),1);self.assertNotEqual(s.vector,s2.vector)
    def test_old_csi_not_live(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'capture.dat';p.write_bytes(record([100]*8,stamp=int((time.time()-20)*1e6)))
            with self.assertRaises(RuntimeError):FeitReader(p,'aa:bb:cc:dd:ee:ff').read()
    def test_feature_quality(self):
        rows=[(i*.15,1+(i%4)*.1,(.1,.3,.8,.4)) for i in range(21)]
        self.assertEqual(len(features(rows)),12);self.assertIsNone(features(rows[:4]));self.assertIsNone(features([(t,d,()) for t,d,_ in rows]))
    def test_validated_model(self):
        m,report=train(trials()); self.assertTrue(report['passed']);self.assertIsNotNone(m)
        self.assertEqual(m.predict(trials()[4]['features'][1])[0],'walking');self.assertEqual(m.predict([100]*12)[0],'unknown')
    def test_bad_training(self):
        m,report=train(trials(False));self.assertFalse(report['passed']);self.assertIsNone(m)
        with self.assertRaises(ValueError):train(trials()[:2])
    def test_rssi_detection_and_stale(self):
        e=Engine('rssi',delay=0,duration=8);e.feed(sample(-55),0);e.calibrate(0)
        for i in range(1,20):e.feed(sample(-55),i*.5)
        self.assertIsNotNone(e.threshold);self.assertEqual(e.state(9.5)['pose'],'none')
        for i in range(20,25):e.feed(sample(-60 if i%2==0 else -50),i*.5)
        self.assertEqual(e.state(12)['pose'],'motion');self.assertEqual(e.state(15)['pose'],'none')
        e.lost('disconnected');self.assertIsNone(e.threshold);self.assertEqual(e.state(15)['pose'],'none')
        with self.assertRaises(ValueError):e.start_trial('walking',15)
    def test_link_change(self):
        e=Engine('rssi');e.feed(sample(-55),0);e.threshold=2;e.hold_until=5;e.feed(sample(-60,'b'),1)
        self.assertIsNone(e.threshold);self.assertEqual(e.state(1)['pose'],'none')
    def test_training_session(self):
        e=Engine('csi');e.feed(sample(-55),0);e.threshold=2;e.start_trial('walking',0)
        for i in range(1,136):
            t=i*.15;v=-55+math.sin(t*8)*3
            e.feed(sample(v,packets=(.2,.3,.5,.8,.5)),t)
        self.assertEqual(len(e.trials),1);self.assertGreaterEqual(len(e.trials[0]['features']),3)
        self.assertIsNone(e.recording);self.assertIsNone(e.model)
    def test_unknown_and_estimated_pose(self):
        e=Engine('csi'); e.feed(sample(-55),0);e.threshold=2;e.model,_=train(trials());e.activity='jumping'
        self.assertEqual(e.state(0)['pose'],'jumping');e.activity='empty';self.assertEqual(e.state(0)['pose'],'none');e.activity='unknown';self.assertEqual(e.state(0)['pose'],'none')
        e.lost('no data');self.assertEqual(e.state(1)['pose'],'none');self.assertIsNone(e.model)

if __name__=='__main__':unittest.main()
