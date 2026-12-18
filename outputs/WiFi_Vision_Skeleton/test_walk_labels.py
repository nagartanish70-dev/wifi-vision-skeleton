import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from walk_session import WalkSession
from walk_labels import guided,load_record
from stair_trace import StairTrace


class WalkLabels(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        self.refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2
        self.w=WalkSession(self.folder,self.refs)

    def test_report_only_changes_label_and_scoring(self):
        path=self.folder/'guided-descent-111.json'
        sample=dict(schema='guided-stair-v1',start_unix=1,link='demo',cue=15,end=35,rows=[],counters=[],decisions=[],
                    direction='down',label='downstairs',hits_after_cue=[],passage_hits=[15],
                    passage_method=self.w.compare.passage.method,trial_method=self.w.compare.state(1)['trial_method'],
                    estimates=[dict(guess='down',burst=15,seconds=18)],
                    result=dict(reason='Stopped',matches=0,limited=False,seconds=20,fresh=190))
        path.write_text(json.dumps(sample))
        before=path.read_bytes()
        label=dict(schema='walk-label-v1',source=path.name,direction='up',sha256=hashlib.sha256(before).hexdigest())
        path.with_name('reported-'+path.name).write_text(json.dumps(label))
        c=WalkSession(self.folder,self.refs).compare
        self.assertEqual(c.validation['up']['wrong'],1)
        self.assertEqual(c.validation['down']['correct'],0)
        self.assertTrue(c.recent[0]['corrected'])
        self.assertEqual(list(guided(self.folder,'demo','down')),[])
        self.assertEqual(list(guided(self.folder,'demo','up'))[0]['estimates'],sample['estimates'])
        self.assertEqual(path.read_bytes(),before)
        path.write_bytes(before+b' ')
        with self.assertRaises(ValueError):load_record(path)

    def test_arrival_survives_retry(self):
        w=self.w
        w.start(0,0,w.id,'down')
        for t,a in [(3,'pc'),(25,'wrong')]:
            with self.assertRaises(ValueError):
                w.finish(t,StairTrace(),w.compare.shadow,w.id,arrival=a)
        with patch('walk_session.save_new',side_effect=OSError):
            with self.assertRaises(ValueError):
                w.finish(35,StairTrace(),w.compare.shadow,w.id,arrival='pc')
        w.finish(39,StairTrace(),w.compare.shadow,w.id)
        g=load_record(next(self.folder.glob('guided-stair-*.json')))
        self.assertEqual((g['direction'],g['selected_direction'],g['arrival'],g['end']),('up','down','pc',35))
        self.assertEqual(w.compare.recent[0]['direction'],'up')

    def test_router_and_pc_control(self):
        w=self.w
        w.start(0,0,w.id)
        w.finish(37,StairTrace(),w.compare.shadow,w.id,arrival='router')
        self.assertEqual(w.compare.recent[0]['direction'],'down')
        w.start(42,0,w.id,'pc')
        with self.assertRaises(ValueError):w.finish(65,StairTrace(),w.compare.shadow,w.id,arrival='pc')
