import csv
import io
import math
import struct
import tempfile
import time
import unittest
from pathlib import Path
from radio import Sample, FeitReader, parse_iw_link, parse_windows, use_station_signal
from engine import Engine, RangeTest, features, train
from event_log import DisturbanceLog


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
        link='Connected to aa:bb:cc:dd:ee:ff (on wlan0)\n freq: 2412\n signal: -57 dBm\n'
        s=parse_iw_link(link+' RX: 8200 bytes (42 packets)\n','wlan0')
        self.assertEqual(s.signal,-57)
        self.assertEqual(s.rx_packets,42)
        self.assertIsNone(parse_iw_link(link,'wlan0').rx_packets)
        self.assertIsNone(parse_iw_link('Not connected.','wlan0'))

    def test_rx_counter_comparison_stays_on_the_same_link(self):
        e=Engine('rssi')
        for index,(key,count) in enumerate((('a',42),('a',42),('a',44),('a',1))):
            reading=sample(-55,key)
            reading.rx_packets=count
            e.feed(reading,index*.5)
        self.assertEqual([row.get('rx_advanced') for row in e.history],[None,False,True,None])
        reading=sample(-60,'new link')
        reading.rx_packets=100
        e.feed(reading,2)
        self.assertNotIn('rx_advanced',e.history[-1])

    def test_linux_station_averages_and_fallback(self):
        link=parse_iw_link('Connected to aa:bb:cc:dd:ee:ff\n freq: 2462\n signal: -32 dBm','wlan0')
        station='Station aa:bb:cc:dd:ee:ff (on wlan0)\n signal avg: -28 [-28] dBm\n beacon signal avg: -26 dBm'
        average=use_station_signal(link,station,'average')
        instant=use_station_signal(link,station,'instant')
        beacon=use_station_signal(link,station,'beacon')
        self.assertEqual((average.signal,instant.signal,beacon.signal),(-28,-32,-26))
        self.assertEqual(average.instant_signal,-32)
        self.assertNotEqual(average.key,instant.key)
        fallback=use_station_signal(link,station.replace('aa:bb:cc:dd:ee:ff','11:22:33:44:55:66'),'average')
        self.assertEqual((fallback.signal,fallback.key),(-32,instant.key))
        self.assertIsNone(fallback.average_signal)

    def test_disturbance_log_records_once_and_survives_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'events.csv'
            log=DisturbanceLog(path)
            e=Engine('rssi',on_disturbance=log.record)
            e.threshold=2
            e.shift_threshold=1
            for tick in range(32):
                e.feed(sample(-55 if tick<15 else -59),tick*.5)
            self.assertEqual(e.disturbance_count,1)
            self.assertEqual(len(log.recent),1)
            rows=list(csv.DictReader(io.StringIO(DisturbanceLog(path).csv_data().decode())))
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['trigger'],'Variation')
            self.assertEqual(float(rows[0]['variation_peak']),4)
            self.assertEqual(float(rows[0]['variation_threshold']),2)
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
        self.assertEqual(e.state(9.5)['disturbance_count'],0)

        for i in range(20,32):
            e.feed(sample(-72 if i==20 else -55),i*.5)
        self.assertEqual(e.state(15.5)['disturbance_count'],0)

        for i in range(32,37):
            e.feed(sample(-59),i*.5)
        self.assertEqual(e.state(18)['pose'],'motion')
        self.assertEqual(e.state(18)['disturbance_count'],1)
        self.assertEqual(e.state(18)['last_disturbance_age'],0)
        for i in range(37,48):
            e.feed(sample(-59),i*.5)
        self.assertEqual(e.state(23.5)['pose'],'none')
        self.assertEqual(e.state(23.5)['disturbance_count'],1)

        for i in range(48,53):
            e.feed(sample(-55),i*.5)
        self.assertEqual(e.state(26)['disturbance_count'],2)
        self.assertEqual(e.state(28)['pose'],'none')
        with self.assertRaisesRegex(ValueError,'usable radio data'):e.calibrate(28)
        e.calibrate(26)
        self.assertEqual(e.state(26)['disturbance_count'],0)
        self.assertIsNone(e.state(26)['last_disturbance_age'])
        e.lost('disconnected');self.assertIsNone(e.threshold);self.assertEqual(e.state(26)['pose'],'none')
        with self.assertRaises(ValueError):e.start_trial('walking',26)
    def test_rssi_sustained_weak_shift(self):
        e=Engine('rssi',delay=0)
        e.feed(sample(-55),0)
        e.calibrate(0)
        for tick in range(1,55):
            e.feed(sample(-70 if tick==44 else -55),tick*.5)
        self.assertEqual(e.shift_threshold,1)
        self.assertEqual(e.state(27)['disturbance_count'],0)

        for tick in range(55,73):
            e.feed(sample(-57),tick*.5)
            self.assertLessEqual(e.score,e.threshold)
        self.assertEqual(e.state(36)['disturbance_count'],1)
        self.assertEqual(e.state(36)['pose'],'none')
        e.feed(sample(-65,'new link'),36.5)
        self.assertIsNone(e.state(36.5)['shift_threshold'])
        self.assertEqual(e.state(36.5)['disturbance_count'],0)

    def test_rssi_rejects_marginal_shift_without_corroboration(self):
        e=Engine('rssi')
        e.set_rssi_profile('strict',0)
        e.threshold=2
        e.shift_threshold=1
        for tick in range(26):
            e.feed(sample(-55 if tick<15 else -56.25),tick*.5)
        self.assertEqual(e.state(12.5)['disturbance_count'],0)

    def test_rssi_accepts_agreement_without_a_strong_spike(self):
        e=Engine('rssi')
        e.set_rssi_profile('strict',0)
        e.threshold=2.5
        e.shift_threshold=2.5
        for tick in range(26):
            e.feed(sample(-55 if tick<15 else -58),tick*.5)
        self.assertEqual(e.state(12.5)['disturbance_count'],1)

    def test_sensitive_mode_keeps_the_marginal_shift(self):
        e=Engine('rssi')
        e.threshold=2
        e.shift_threshold=1
        for tick in range(26):
            e.feed(sample(-55 if tick<15 else -56.25),tick*.5)
        self.assertEqual(e.state(12.5)['disturbance_count'],1)
        e.set_rssi_profile('strict',12.5)
        self.assertEqual(e.state(12.5)['rssi_profile'],'strict')
        self.assertEqual(e.state(12.5)['disturbance_count'],0)
        self.assertIsNone(e.state(12.5)['threshold'])

    def test_variation_ceiling_is_bound_to_first_averaged_link(self):
        e=Engine('rssi',delay=0,duration=10,variation_ceiling=2.25)
        for start,link in ((0,'first'),(11,'second')):
            reading=sample(-55,link)
            reading.signal_source='average'
            e.feed(reading,start)
            e.calibrate(start)
            for tick in range(1,21):
                reading=sample(-55 if tick%2 else -60,link)
                reading.signal_source='average'
                e.feed(reading,start+tick*.5)
            self.assertGreater(e.calibrated_variation,2.25)
            expected=2.25 if link=='first' else e.calibrated_variation
            self.assertEqual(e.threshold,expected)

    def test_rssi_single_spike_at_slowest_poll_rate(self):
        e=Engine('rssi',delay=0,duration=20)
        e.feed(sample(-55),0)
        e.calibrate(0)
        for second in range(1,31):
            e.feed(sample(-80 if second==22 else -55),second)
        self.assertIsNotNone(e.threshold)
        self.assertEqual(e.state(30)['disturbance_count'],0)

    def test_range_test_separates_quiet_and_walking_alerts(self):
        trial=RangeTest(3.5,0,'strict')
        for now in (6,8,16,22,32,55,79.5):
            trial.observe(now,event_started=True)
            trial.record(now,sample(-56),1,2,.5,1,True,True)
        self.assertIsNone(trial.csv_data())
        trial.observe(105,event_started=False)
        result=trial.state(105)
        self.assertEqual(result['phase'],'complete')
        self.assertEqual(result['distance'],3.5)
        self.assertEqual(result['quiet_alerts'],2)
        self.assertEqual(result['walk_hits'],2)
        rows=list(csv.DictReader(io.StringIO(trial.csv_data().decode())))
        self.assertEqual(len(rows),result['samples'])
        self.assertEqual([row['phase'] for row in rows if row['phase']=='walk'],['walk','walk'])
        self.assertEqual(rows[0]['signal_unit'],'dBm')
        self.assertEqual(rows[0]['profile'],'strict')
        self.assertEqual(rows[0]['rx_advanced'],'True')

    def test_range_test_interrupts_on_link_change(self):
        e=Engine('rssi')
        e.feed(sample(-55),0)
        with self.assertRaisesRegex(ValueError,'Calibrate'):e.start_range_test(3,0)
        e.threshold=2
        e.start_range_test(3,.5)
        self.assertEqual(e.state(.5)['range_test']['phase'],'prepare')
        e.feed(sample(-55,'new link'),1)
        self.assertEqual(e.state(1)['range_test']['phase'],'interrupted')

    def test_link_change(self):
        e=Engine('rssi');e.feed(sample(-55),0);e.feed(sample(-54),.5)
        self.assertEqual(len(e.state(.5)['history']),2)
        e.threshold=2;e.hold_until=5;e.feed(sample(-60,'b'),1)
        self.assertIsNone(e.threshold);self.assertEqual(e.state(1)['pose'],'none')
        self.assertEqual(e.state(1)['history'],[{'t':1,'signal':-60,'motion':None}])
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
