import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace
import json
from direction_trial import DirectionTrial,estimate,recorded_trial,METHOD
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

    def test_wait_and_expire(self):
        p=SimpleNamespace(changes=self.bins((20,24,5)),fresh=0,rising=True,matched=False)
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
            self.assertEqual(indexed.validation['up']['correct'],1)
            self.assertEqual(indexed.validation['down']['wrong'],1)
            for p in Path(folder).glob('*.json'):
                data=json.loads(p.read_text())
                self.assertEqual(data['trial_method'],METHOD)
                self.assertEqual(data['estimates'],recorded_trial(data))
                data['gaps']=[[32,'test gap']]
                self.assertFalse(recorded_trial(data))
                del data['trial_method']
                p.write_text(json.dumps(data))
            self.assertEqual(sum(WalkSession(folder,refs).compare.validation['up'].values()),0)
