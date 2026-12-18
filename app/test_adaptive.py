import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from route_match import adaptive_fraction,StairPattern
from walk_compare import Compare

class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        self.refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2

    def run_case(self,adaptive=True,late=True,relative=False,drop=False):
        m=StairPattern(self.refs,require_counter=True,relative_driver=True,adaptive=adaptive)
        for i in range(241):
            # 52 of 90 recovery readings above baseline. Same gain in either order.
            high=148<=i<200 if late else 110<=i<162
            b=-66 if i==100 else -62 if high else -64
            d=-62 if relative else -63
            m.observe(i/10,[-62,d if i==100 else -60,b],min(i,158) if drop else i)
            if m.matched:return m.hit_type
        return None

    def test_late_only(self):
        self.assertEqual(self.run_case(),'late')
        self.assertIsNone(self.run_case(adaptive=False))
        self.assertIsNone(self.run_case(late=False))
        self.assertIsNone(self.run_case(relative=True))
        self.assertIsNone(self.run_case(drop=True))

    def test_no_stale_replay(self):
        with self.assertRaises(ValueError):StairPattern(self.refs,adaptive=True)

    def test_sparse_or_flat_windows_keep_regular_threshold(self):
        rows=[(i/10,-63) for i in range(10,100)]
        self.assertEqual(adaptive_fraction(rows,0,10,-64),.65)
        self.assertEqual(adaptive_fraction(rows[40:],0,10,-64),.65)
        self.assertEqual(adaptive_fraction([],0,10,-64),.65)

    def test_old_experimental_data_replayed_and_preserved(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'guided-stair-old.json'
            d=dict(schema='guided-stair-v1',link='demo',start_unix=1,cue=15,
                   comparison_method='relative-driver-v1',relative_hits=[15],
                   hits_after_cue=[],rows=[],counters=[],decisions=[],
                   result=dict(reason='Stopped',limited=True,seconds=31,fresh=0,matches=0))
            p.write_text(json.dumps(d))
            c=Compare(Path(folder),self.refs)
            self.assertEqual(c.recent[0]['relative'],[])
            self.assertTrue(c.recent[0]['replay'])
            self.assertEqual(json.loads(p.read_text()),d)
