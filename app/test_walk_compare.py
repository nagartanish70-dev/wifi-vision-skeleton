from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from route_match import StairPattern
from walk_compare import Compare
from walk_session import WalkSession
from stair_trace import StairTrace

class CompareTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        self.records=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2

    def run_walk(self,dip=200,stale=False):
        walk=WalkSession(self.folder,self.records)
        m=StairPattern(self.records,require_counter=True)
        t=StairTrace()
        walk.start(0,0,walk.id)
        for i in range(351):
            now=i/10
            values=[-62,-62 if i==dip else -60,-66 if i==dip else -64 if i<dip else -62]
            beacon=min(i,dip+20) if stale else i
            m.observe(now,values,beacon)
            walk.compare.observe(now,values,beacon,m,walk.cue)
            t.record(now,values,(i,beacon),m)
        walk.finish(35,t,m,walk.id)
        self.assertEqual(m.count,0)
        return walk.state(35)['compare']

    def test_experimental_only_and_reload(self):
        c=self.run_walk()
        self.assertEqual(c['relative_count'],1)
        self.assertEqual(c['recent'][0]['main'],[])
        self.assertEqual(c['recent'][0]['relative'],[15])
        self.assertFalse(c['recent'][0]['replay'])
        self.assertEqual(Compare(self.folder,self.records).state(0)['recent'],c['recent'])

    def test_legacy_replay_does_not_change_files(self):
        self.run_walk()
        p=next(self.folder.glob('guided-stair-*.json'))
        d=json.loads(p.read_text())
        del d['relative_hits']
        p.write_text(json.dumps(d))
        before=p.read_bytes()
        c=Compare(self.folder,self.records)
        self.assertEqual(c.recent[0]['relative'],[15])
        self.assertTrue(c.recent[0]['replay'])
        self.assertEqual(c.shadow.count,0)
        self.assertEqual(p.read_bytes(),before)

    def test_pre_cue_dip_is_only_in_session(self):
        c=self.run_walk(dip=110)
        self.assertEqual(c['relative_count'],1)
        self.assertEqual(c['recent'][0]['relative'],[])

    def test_stale_evidence_rejected(self):
        self.assertEqual(self.run_walk(stale=True)['relative_count'],0)

    def test_control_does_not_change_walk_number(self):
        w=WalkSession(self.folder,self.records)
        w.start(0,0,w.id,'pc')
        w.finish(90,StairTrace(),w.compare.shadow,w.id)
        c=self.run_walk()
        self.assertTrue(c['recent'][1]['pc'])
        self.assertEqual(c['recent'][0]['number'],1)
        self.assertEqual(Compare(self.folder,self.records).state(0)['recent'],c['recent'])

    def test_descent_saved_separately_and_reloaded(self):
        self.run_walk()
        w=WalkSession(self.folder,self.records)
        with self.assertRaises(ValueError):
            w.start(0,45,w.id,'down')
        w.start(0,0,w.id,'down')
        self.assertEqual(w.state(0)['direction'],'down')
        self.assertEqual(w.state(14)['phase'],'still')
        self.assertEqual(w.state(15)['phase'],'walk')
        m=StairPattern(self.records,require_counter=True)
        trace=StairTrace()
        for i in range(361):
            t=i/10
            v=[-62,-62,-63+(i%2 if 200<=i<280 else 0)]
            m.observe(t,v,i)
            w.compare.observe(t,v,i,m,w.cue)
            trace.record(t,v,(i,i),m)
        w.finish(36,trace,m,w.id)
        self.assertEqual(len(list(self.folder.glob('guided-stair-*.json'))),1)
        saved=json.loads(next(self.folder.glob('guided-descent-*.json')).read_text())
        self.assertEqual(saved['direction'],'down')
        self.assertEqual(saved['cue'],15)
        self.assertEqual(saved['label'],'downstairs')
        self.assertEqual(len(saved['passage_hits']),1)
        c=self.run_walk()
        self.assertEqual([(r['direction'],r['number']) for r in c['recent']],
                         [('up',2),('down',1),('up',1)])
