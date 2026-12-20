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
            v=[-62,-62,-63+(4*(i%2) if 200<=i<280 else 0)]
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

class GradualHistoryTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        self.refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2

    def test_history_link_and_session_counts(self):
        c=Compare(self.folder,self.refs)
        for i,key in enumerate(['demo','demo','elsewhere']):
            event=dict(quiet_rate=.08,transition_rate=.2,peak_rate=.45,method=c.passage.gradual_method,
                       observed_unix=1700000000+i,link=key,during_test=i==1,verified=False)
            c.note_gradual(event)
            (self.folder/f'gradual-rise-{i}.json').write_text(json.dumps(event))
        self.assertEqual(c.free_count,1)
        self.assertEqual(c.passage.count,0)
        restored=Compare(self.folder,self.refs)
        self.assertEqual(restored.free_count,0)
        self.assertEqual(list(restored.gradual_log),list(c.gradual_log))
        self.assertEqual(len(c.gradual_log),2)
        self.assertEqual(c.gradual_log[0]['rates'],[8,20,45])

    def test_outside_clock_pauses_during_tests_and_gaps(self):
        c=Compare(self.folder,self.refs)
        m=StairPattern(self.refs,require_counter=True)
        for i in range(301):
            c.observe(i/10,[-60,-61,-62],i,m,None)
        self.assertTrue(9<c.free_seconds<11)
        before=c.free_seconds
        c.begin()
        for i in range(301,351):
            c.observe(i/10,[-60,-61,-62],i,m,31)
        c.observe(35.1,[-60,-61,-62],350,m,None)
        c.observe(35.2,[-60,-61,-62],351,m,None)
        c.observe(39,[-60,-61,-62],352,m,None)
        self.assertEqual(c.free_seconds,before)


class TimelineTests(unittest.TestCase):
    def test_fresh_seconds_gaps_and_expiration(self):
        from walk_compare import SignalTimeline
        from passage import Passage
        p=Passage()
        p.fresh=1.1
        p.ready=True
        p.short.rate=38
        timeline=SignalTimeline()
        timeline.observe(1.1,p,'driver')
        p.fresh=1.2
        p.short.rate=20
        p.matched=True
        timeline.observe(1.2,p,None)
        p.matched=False
        timeline.observe(2.1,p,None)
        p.fresh=3.2
        p.ready=False
        timeline.observe(3.2,p,None)
        p.ready=True
        p.fresh=4.4
        timeline.observe(4.4,p,None)
        self.assertEqual(timeline.state(4.5),[(3,38,2),(0,20,0)])
        self.assertEqual(timeline.state(121.1),[(117,20,0)])
        self.assertEqual(timeline.state(125),[])

    def test_one_tick_per_live_burst(self):
        from walk_compare import SignalTimeline
        from passage import Passage
        from test_passage import sample
        timeline=SignalTimeline()
        p=Passage()
        for i in range(350):
            t,_,_,beacon,_,counter=sample(i)
            p.observe(t,beacon,counter)
            timeline.observe(t,p,None)
        stages=[stage for _,_,stage in timeline.state(35)]
        self.assertIn(1,stages)
        self.assertEqual(stages.count(2),1)

    def test_cooldown_warning_tracks_fresh_activity_without_another_burst(self):
        from walk_compare import SignalTimeline
        from passage import Passage
        p=Passage()
        p.last_hit=p.resume_hit=10
        p.count=1
        p.ready=p.supported=p.highlight=True
        p.rate=29
        p.short.rate=43
        line=SignalTimeline()
        def sample(t,detected):
            p.fresh=t
            p.short.detected=detected
            if detected:
                p.short.last=t
                p.short.until=t+4
            line.observe(t,p,None)
            return line.elevated
        self.assertFalse(sample(15.9,True))
        self.assertFalse(sample(16.2,False))
        self.assertFalse(sample(16.3,True))
        self.assertFalse(sample(16.4,True))
        self.assertFalse(sample(16.5,True))
        self.assertTrue(sample(16.7,True))
        self.assertTrue(sample(17.1,False))
        self.assertFalse(sample(18.3,False))
        self.assertEqual([level for _,_,level in line.state(18.3)],[0,1,1,0])
        self.assertEqual(p.count,1)
        p.reset()
        line.observe(19,p,None)
        self.assertFalse(line.warning)
        self.assertIsNone(line.hold_until)
