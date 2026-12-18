import unittest,json,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from walk_session import WalkSession
from stair_trace import StairTrace

class WalkTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.w=WalkSession(folder.name)
        self.t=StairTrace()
        self.m=SimpleNamespace(link='sample',recovery=9.63)
    def test_pair_and_repeat(self):
        w=self.w
        w.start(0,45,w.id)
        active=w.id
        with self.assertRaises(ValueError):w.start(1,0,active)
        self.assertEqual(w.state(44)['phase'],'prepare')
        self.assertEqual(w.state(45)['phase'],'still')
        self.assertEqual(w.state(60)['phase'],'walk')
        for i in range(900):
            hit=i in (621,750)
            self.t.rows.append((i/10,-61,-62,-63,i,i,'test',0,[[9.7,-65,80,2,1,'match']] if hit else [],int(hit),hit))
        w.finish(90,self.t,self.m,active)
        self.assertEqual(w.last['matches'],1)
        self.assertFalse(w.last['limited'])
        w.start(91,0,w.id)
        with self.assertRaises(ValueError):w.finish(95,self.t,self.m,active)
        w.finish(95,self.t,self.m,w.id)
        self.assertEqual(w.last['reason'],'Stopped early')
        files=sorted(w.folder.glob('*.json'))
        self.assertEqual(len(files),2)
        self.assertEqual(len(json.loads(files[0].read_text())['rows']),900)
        self.assertEqual(w.last['samples'],0)
    def test_timeout_and_retry(self):
        w=self.w
        w.start(1,0,w.id)
        with patch('walk_session.save_new',side_effect=OSError):
            with self.assertRaises(ValueError):w.finish(201,self.t,self.m,w.id)
        self.assertTrue(w.running)
        w.finish(210,self.t,self.m,w.id)
        self.assertEqual(w.last['reason'],'Time limit')
        self.assertEqual(w.last['seconds'],180)
        self.assertEqual(w.last['matches'],0)
