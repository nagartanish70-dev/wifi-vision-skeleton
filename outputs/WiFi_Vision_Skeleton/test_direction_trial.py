import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace
import json
from direction_trial import timing_estimate,map_decision,TIMING_METHOD,LEGACY_METHOD,baseline_estimate,DirectionTrial,estimate,recorded_trial,METHOD
from passage import Passage
from walk_session import WalkSession
from route_match import StairPattern
from stair_trace import StairTrace


class DirectionTests(unittest.TestCase):
    @staticmethod
    def bins(rates):
        return [(i/10, int((i+39)%40<rates[(i+39)//40])) for i in range(-39,81)]

    def test_shapes(self):
        for rates,guess in [((24,14,6),'up'),((20,24,5),'down'),((19,18,15),'unclear')]:
            self.assertEqual(estimate(self.bins(rates),0)['guess'],guess)
        self.assertIsNone(estimate(self.bins((24,14,6))[:90],0)['rates'])

    def test_rebound_and_sparse_windows(self):
        def halves(counts):
            return [((i-39)/10, int(i%20<counts[i//20])) for i in range(120)]
        rebound=halves([12,12,6,6,7,8])
        self.assertEqual(baseline_estimate(rebound,0)['guess'],'unclear')
        self.assertEqual(estimate(rebound,0)['guess'],'up')
        for case in (halves([18,6,6,6,7,8]),rebound[9:]):
            self.assertEqual(estimate(case,0)['guess'],'unclear')
        tail=halves([9,9,11,11,4,7])
        self.assertEqual(baseline_estimate(tail,0)['guess'],'down')
        self.assertEqual(estimate(tail,0)['guess'],'unclear')

    def test_automatic_history(self):
        with TemporaryDirectory() as folder:
            def compare():
                return WalkSession(folder,[dict(link='demo',baseline=10,end=40,reason='Arrived',
                    rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)])]*2).compare
            c=compare()
            for i in range(10):
                d=dict(method=LEGACY_METHOD,observed_unix=i,guess='up',
                       link='other' if i==9 else 'demo',during_test=i==8)
                if i==7:
                    d.update(method=METHOD,timing=dict(method=TIMING_METHOD,guess='down',score=.2,weak=False),
                             map_source='conflict',map_guess='unclear')
                (Path(folder)/f'direction-trial-{i}.json').write_text(json.dumps(d))
                c.note_automatic(d)
            restored=compare().state(20)['automatic']
            self.assertEqual(restored,list(c.automatic))
            self.assertEqual(len(restored),5)
            self.assertTrue(restored[0]['stamp'].endswith(':07'))
            self.assertNotIn('link',restored[0])
            self.assertEqual(restored[0]['map_guess'],'unclear')
            self.assertEqual(restored[0]['timing']['guess'],'down')
            self.assertNotIn('timing',restored[1])

    def test_timing_is_weighted_and_cautious(self):
        def sample(weights):
            return timing_estimate([(i/10, weights.get(i,0)) for i in range(-45,55)],0)
        early=sample({-10:4,10:1,41:100,-40:100})
        self.assertEqual((early['score'],early['guess']),(-.6,'up'))
        self.assertEqual(map_decision('unclear',early,[45,40,25]),('up','timing'))
        self.assertEqual(map_decision('down',early,[45,40,25]),('unclear','conflict'))
        self.assertEqual(map_decision('up',early,[45,40,25]),('up','both'))
        late=sample({-10:1,10:4})
        self.assertEqual(map_decision('unclear',late,[45,40,25]),('down','timing'))
        weak=sample({-10:1,11:1})
        self.assertEqual(weak['guess'],'down')
        self.assertEqual(map_decision('unclear',weak,[45,40,25]),('unclear','weak'))
        self.assertEqual(sample({})['guess'],'unclear')
        self.assertIsNone(timing_estimate([(i/10,1) for i in range(-39,25)],0)['score'])

    def test_timing_cannot_draw_an_arrow_for_a_one_sided_burst(self):
        for guess,rates in [('up',[52.8,17.1,0]),('down',[12,50,20]),('up',None)]:
            timing=dict(guess=guess,weak=False)
            self.assertEqual(map_decision('unclear',timing,rates),('unclear','one_sided'))
        self.assertEqual(map_decision('unclear',timing,[50,20,10]),('up','timing'))

    def test_energy_only_uses_fresh_beacons(self):
        p=Passage()
        for i,(value,n) in enumerate([(-62,1),(-62,2),(-80,2),(-60,3),(-59,4)]):
            p.observe(i/10,value,n)
        self.assertEqual(list(p.energy),[(.3,4),(.4,1)])
        p.observe(1.5,-59,5)
        self.assertFalse(p.energy)

    def test_wait_and_expire(self):
        p=SimpleNamespace(energy=[],changes=self.bins((20,24,5)),fresh=0,rising=True,matched=False)
        m=DirectionTrial()
        m.track(0,p)
        p.rising=False
        p.matched=True
        m.track(5,p)
        self.assertTrue(m.state(5,True)['checking'])
        self.assertIsNone(m.result)
        p.matched=False
        p.fresh=8
        m.track(8,p)
        self.assertEqual(m.state(8,True)['current']['guess'],'down')
        self.assertIsNone(m.state(8,False)['current'])
        self.assertIsNone(m.state(14,True)['current'])

    def test_same_signal_both_buttons(self):
        rows=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        refs=[dict(link='demo',baseline=10,end=40,reason='Arrived',rows=rows)]*2
        with TemporaryDirectory() as folder:
            for kind in ('walk','down'):
                s=WalkSession(folder,refs)
                s.start(0,0,s.id,kind)
                trace=StairTrace()
                main=StairPattern(refs,require_counter=True)
                b=-62
                for i in range(410):
                    t=i/10
                    if 220<=i<260 and i%3==0 or 260<=i<300 and i%3!=0 or 300<=i<340 and i%3==0:
                        b=-125-b
                    v=[-61,-61,b]
                    main.observe(t,v,i)
                    s.compare.observe(t,v,i,main,s.cue)
                    trace.record(t,v,(i,i),main)
                s.finish(41,trace,main,s.id)
            indexed=WalkSession(folder,refs).compare
            down,up=indexed.recent
            self.assertEqual(down['estimate'],up['estimate'])
            self.assertEqual(up['estimate']['guess'],'up')
            self.assertEqual(up['estimate']['timing']['method'],TIMING_METHOD)
            for label in ['up','down']:
                self.assertEqual(sum(indexed.timing_validation[label].values()),1)
            self.assertEqual(indexed.validation['up']['correct'],1)
            self.assertEqual(indexed.validation['down']['wrong'],1)
            for p in Path(folder).glob('*.json'):
                data=json.loads(p.read_text())
                self.assertEqual(data['trial_method'],METHOD)
                self.assertEqual(data['estimates'],recorded_trial(data))
                data['trial_method']=LEGACY_METHOD
                p.write_text(json.dumps(data))
                older=WalkSession(folder,refs).compare
                self.assertTrue(any(e['trial_method']==LEGACY_METHOD and not e['trial_replay']
                                    for e in older.recent))
                self.assertEqual(sum(sum(v.values()) for v in older.previous_validation.values()),1)
                data['gaps']=[[32,'test gap']]
                self.assertFalse(recorded_trial(data))
                del data['trial_method']
                p.write_text(json.dumps(data))
            restored=WalkSession(folder,refs).compare
            self.assertEqual(sum(restored.validation['up'].values()),0)
            self.assertEqual(sum(restored.timing_validation['up'].values()),0)
