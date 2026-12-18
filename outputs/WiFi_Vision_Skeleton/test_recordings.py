import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from recordings import History,save_report,save_new
from engine import Engine,RangeTest
from room import RoomMonitor,WalkTest


class Retention(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def test_collision_and_reports(self):
        p=self.root/'sample.json'
        save_new(p,b'original')
        other=save_new(p,b'additional')
        self.assertEqual(p.read_bytes(),b'original')
        self.assertEqual(other.read_bytes(),b'additional')
        for n in range(3):
            save_report(p,dict(n=n))
        versions={v.read_bytes() for v in (self.root/'history').glob('chair-*.json')}
        self.assertEqual(versions,{b'original',b'{"n": 0}',b'{"n": 1}',b'{"n": 2}'})
        self.assertEqual(json.loads(p.read_text()),{'n':2})

    def test_no_duplicate_exports_or_replay(self):
        engine=Engine('rssi')
        room=RoomMonitor()
        h=History(self.root)
        room.test=WalkTest(0)
        room.test.result='passed'
        room.test.replayed=True
        h.capture(engine,room,1)
        self.assertFalse(list(self.root.iterdir()))
        room.test=WalkTest(1)
        room.test.recording_link='test'
        room.test.trace.append([.5,-40,-41,-42])
        room.test.result='stopped'
        room.last_alert=2
        engine.range_test=RangeTest(1,1)
        engine.range_test.samples.append((1,2,3))
        engine.stop_range_test()
        engine.trials=[{'label':'still','features':[[1,2]]}]
        for i in range(4):h.capture(engine,room,i+2)
        self.assertIsNone(h.error)
        self.assertEqual(len(list(self.root.iterdir())),4)
        self.assertEqual(len((self.root/'room-alerts.jsonl').read_text().splitlines()),1)
        self.assertEqual(json.loads(next(self.root.glob('walk-*')).read_text())['samples'],room.test.trace)
