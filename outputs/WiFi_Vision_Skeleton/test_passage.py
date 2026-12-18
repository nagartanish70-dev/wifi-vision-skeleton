import json
import unittest
from passage import Passage, recorded_hits, replay
from walk_session import WalkSession
from stair_trace import StairTrace
from route_match import StairPattern
from tempfile import TemporaryDirectory
from pathlib import Path


def sample(i):
    return (i/10,-60,-61,-62+(i%2 if 200<=i<280 else 0),i,i)


class BurstTests(unittest.TestCase):
    def test_sequence_and_timeout(self):
        p=Passage()
        rising=False
        hits=[]
        for i in range(351):
            t,_,_,b,_,n=sample(i)
            p.observe(t,b,n)
            rising |= p.rising
            if p.matched:
                self.assertTrue(p.after(15))
                self.assertFalse(p.after(24))
                hits.append(t)
        self.assertTrue(rising)
        self.assertEqual(len(hits),1)
        self.assertTrue(p.state(35)['active'])
        self.assertFalse(p.state(36)['active'])
        self.assertIsNone(p.state(36)['rate'])
        p.reset()
        self.assertEqual(p.count,1)
        self.assertFalse(p.ready)

    def test_missing_and_sparse(self):
        raw=list(map(sample,range(351)))
        for counter in (lambda i:None,lambda i:0,lambda i:i//2,lambda i:i%230):
            self.assertFalse(list(replay([(*r[:-1],counter(i)) for i,r in enumerate(raw)])))
        self.assertFalse(list(replay(raw,[22])))
        self.assertFalse(list(replay(raw[:220]+raw[230:])))
        self.assertFalse(list(replay([(i/10,0,0,i%2,0,i) for i in range(500)])))
        self.assertFalse(list(replay([(i/10,0,0,-60,0,i) for i in range(500)])))

    def test_independent_live_and_history(self):
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2
        with TemporaryDirectory() as folder:
            walk=WalkSession(folder,refs)
            main=StairPattern(refs,require_counter=True)
            trace=StairTrace()
            walk.start(0,0,walk.id)
            for i in range(351):
                t,*v,x,n=sample(i)
                main.observe(t,v,n)
                walk.compare.observe(t,v,n,main,walk.cue)
                trace.record(t,v,(x,n),main)
            live=walk.state(35,trace)
            self.assertEqual(live['fresh'],201)
            self.assertEqual(live['elapsed'],20)
            self.assertEqual(live['gaps'],0)
            walk.finish(35,trace,main,walk.id)
            path=next(Path(folder).glob('guided-stair-*.json'))
            data=json.loads(path.read_text())
            self.assertEqual(data['passage_method'],Passage.method)
            self.assertEqual(len(data['passage_hits']),1)
            self.assertEqual(recorded_hits(data),data['passage_hits'])
            self.assertFalse(WalkSession(folder,refs).compare.recent[0]['passage_replay'])
            self.assertLess(data['passage_rise'],data['passage_hits'][0])
            self.assertEqual(data['passage_rise'],live['compare']['rise'])
            saved=walk.compare.recent[0]
            self.assertEqual(saved['fresh'],live['fresh'])
            self.assertEqual(saved['lead'],round(20-data['passage_hits'][0],2))
            self.assertFalse(saved['rise_replay'])
            del data['passage_rise']
            path.write_text(json.dumps(data))
            recovered=WalkSession(folder,refs).compare.recent[0]
            self.assertTrue(recovered['rise_replay'])
            self.assertEqual(recovered['rise'],saved['rise'])
            self.assertFalse(recovered['passage_replay'])
            del data['passage_method']
            path.write_text(json.dumps(data))
            before=path.read_bytes()
            compare=WalkSession(folder,refs).compare
            self.assertTrue(compare.recent[0]['passage_replay'])
            self.assertEqual(compare.recent[0]['passage'],data['passage_hits'])
            self.assertEqual(compare.passage.count,0)
            self.assertEqual(path.read_bytes(),before)

    def test_no_prep_events_on_guided_radar(self):
        p=Passage()
        rose=False
        for i in range(351):
            t,_,_,b,_,n=sample(i)
            p.observe(t,b,n)
            rose |= p.rising_after(15)
            self.assertFalse(p.rising_after(26))
            self.assertFalse(p.after(26))
        self.assertTrue(rose)
        self.assertEqual(p.count,1)

    def test_stages_track_signal_and_clear_on_gap(self):
        p=Passage()
        phases=[]
        for i in range(451):
            t,_,_,b,_,n=sample(i)
            p.observe(t,b,n)
            s=p.state(t)
            phase=next((key for key in ('active','rising','early','quiet') if s[key]),None)
            if phase and (not phases or phases[-1]!=phase):
                phases.append(phase)
        self.assertEqual(phases,['early','rising','active','quiet'])
        self.assertGreater(p.early_lead,p.rise_lead)
        self.assertEqual(len(s['events']),1)
        self.assertEqual(s['count'],1)
        self.assertTrue(s['history'])
        p.reset()
        self.assertFalse(p.state(46)['early'])
        self.assertFalse(p.state(46)['quiet'])
        self.assertEqual(p.state(46)['history'],[])
        self.assertEqual(p.state(46)['count'],1)

    def test_short_preview_does_not_count(self):
        p=Passage()
        early=False
        for i in range(451):
            t=i/10
            p.observe(t,-62+int(200<=i<224 and i%2),i)
            early |= p.state(t)['early']
        self.assertTrue(early)
        self.assertFalse(p.state(t)['early'])
        self.assertEqual(p.count,0)

    def test_persisted_signal_history_excludes_other_links(self):
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2
        with TemporaryDirectory() as folder:
            c=WalkSession(folder,refs).compare
            for i in range(8):
                record=dict(link='demo' if i<7 else 'other',method=Passage.method,
                            observed_unix=i,duration=12+i,peak_rate=.46,during_test=False)
                c.note_passage(record)
                (Path(folder)/f'beacon-burst-{i}.json').write_text(json.dumps(record))
            log=WalkSession(folder,refs).compare.state(12)['passages']
            self.assertEqual(log,list(c.passages))
            self.assertEqual(len(log),5)
            self.assertEqual(log[0]['duration'],18)
            self.assertNotIn('link',log[0])
