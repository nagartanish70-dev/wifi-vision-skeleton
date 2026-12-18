import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from short_motion import ShortMotion,score_spot
from passage import Passage
from walk_session import WalkSession
from stair_trace import StairTrace


class ShortChecks(unittest.TestCase):
    def test_fast_activity_does_not_increment_passage(self):
        p=Passage()
        for i in range(301):
            p.observe(i/10,-60-3*int(200<=i<222 and i%2),i)
        self.assertEqual(p.short.count,1)
        self.assertEqual(p.count,0)
        self.assertFalse(p.short.state(30)['active'])

    def test_overlapping_triggers_do_not_double_count(self):
        # A rapid 3-second fluctuation can independently satisfy both rules.
        p=Passage()
        for i in range(351):
            p.observe(i/10,-60-3*int(200<=i<230 and i%2),i)
        self.assertEqual((p.short.count,p.count),(1,1))

    def test_only_fresh_readings(self):
        for increment in (0,1):
            q=ShortMotion()
            for i in range(70):
                q.observe(i/10,-60-3*(i%2),i*increment)
            self.assertEqual(q.count,increment)
            self.assertFalse(q.state(9)['active'])
            q.observe(9,-60,200)
            self.assertFalse(q.state(9)['active'])
            self.assertIsNone(q.state(9)['rate'])

    @staticmethod
    def refs():
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        return [dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2

    def test_spot_timer_save_and_restore(self):
        with TemporaryDirectory() as folder:
            w=WalkSession(folder,self.refs())
            with self.assertRaises(ValueError):w.start(10,0,w.id,'spot-unknown')
            w.start(10,0,w.id,'spot-door')
            trace=StairTrace()
            model=w.compare.shadow
            for i in range(201):
                v=[-62,-61,-62+3*int(90<=i<140 and i%2)]
                trace.record(10+i/10,v,(i,i),model)
            for t,phase in [(10,'spot-still'),(18,'spot-move'),(26,'spot-finish')]:
                self.assertEqual(w.state(t)['phase'],phase)
            with self.assertRaises(ValueError):w.finish(21,trace,model,w.id,arrival='pc')
            with patch('walk_session.save_new',side_effect=OSError):
                with self.assertRaises(ValueError):w.finish(30,trace,model,w.id)
            w.finish(32,trace,model,w.id)
            d=json.loads(next(Path(folder).glob('spot-check-*.json')).read_text())
            self.assertEqual(d['check']['status'],'detected')
            self.assertEqual(d['check'],score_spot(d))
            self.assertEqual(d['end'],20)
            self.assertEqual(w.compare.total,0)
            restored=WalkSession(folder,self.refs())
            self.assertEqual(restored.state(35)['coverage']['points']['door'],dict(hits=1,attempts=1,last='detected'))
            self.assertEqual(restored.state(35)['coverage']['points']['router']['attempts'],0)
            self.assertEqual(score_spot(dict(d,gaps=[[9,'lost']]))['status'],'limited')
            for i,r in enumerate(d['rows']):r[3]=-61
            self.assertEqual(score_spot(d)['status'],'missed')
            for i,r in enumerate(d['rows'][:80]):r[3]=-61+3*(i%2)
            self.assertEqual(score_spot(d)['status'],'noisy')
            w.start(40,0,w.id,'spot-router')
            w.finish(41,trace,model,w.id)
            self.assertEqual(w.state(42)['coverage']['last']['status'],'stopped')
            self.assertEqual(w.state(42)['coverage']['points']['router']['attempts'],0)
