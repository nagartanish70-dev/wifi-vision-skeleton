import unittest
from route_cue import RouteCue
from passage import Passage
from test_gradual import slow_build

class RouteCueTests(unittest.TestCase):
    def test_flat_needs_both_channels_and_fresh_readings(self):
        for driver,instant,expected in [(3,True,'driver'),(0,True,None),(3,False,None)]:
            cue=RouteCue()
            seen=[]
            for i in range(180):
                moving=110<=i<150
                inst=-60+(6*(i%2) if moving and instant else 0)
                cue.observe(i/10,(inst,-60+driver*moving,-60),i)
                if cue.state(i/10):seen.append(cue.state(i/10))
            self.assertEqual(seen[0] if seen else None,expected)
            self.assertIsNone(cue.state(18))

    def test_static_counter_and_break_reset(self):
        cue=RouteCue()
        for i in range(160):
            cue.observe(i/10,(-60+6*(i%2),-56,-60),0)
        self.assertIsNone(cue.state(16))
        self.assertLessEqual(len(cue.window),1)
        cue.observe(17,(-60,-60,None),1)
        self.assertFalse(cue.window)

    def test_gradual_signal_requires_further_evidence_and_slowdown(self):
        p=Passage()
        for t,level,c in slow_build():
            p.observe(t,level,c)
        self.assertIsNotNone(p.gradual_at)
        self.assertFalse(p.candidates)
        for i in range(240,291):
            if i%2==0:level=-124-level
            p.observe((i+1)/10,level,i)
        self.assertTrue(p.rising)
        self.assertEqual(p.count,0)
        for i in range(291,390):
            p.observe((i+1)/10,level,i)
        self.assertEqual(p.count,1)
