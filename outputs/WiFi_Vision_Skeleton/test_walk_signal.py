import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from walk_signal import WalkSignal, features, train, score, windows, load_weights
from route_cue import RouteCue


class WalkSignalTests(unittest.TestCase):
    def test_fit_and_translation(self):
        x=[(i/10,-65+6*(i%2),-64+3*(i%2),-63+4*(i%2)) for i in range(25)]
        moving=features(x)
        self.assertEqual(moving,features([(t,a+5,b+5,c+5) for t,a,b,c in x]))
        quiet=features([(t,-60,-60,-60) for t,*_ in x])
        model=train([moving]*8,[quiet]*4)
        self.assertGreater(score(model,moving),score(model,quiet))

    def test_repeated_counters_and_loss(self):
        data=dict(rows=[(i/10,-60,-60,-60) for i in range(40)],counters=[(0,0)]*40)
        self.assertEqual(list(windows(data)),[])
        data['counters']=[(0,i if i!=20 else None) for i in range(40)]
        self.assertEqual(list(windows(data)),[])

    def test_weights_are_link_specific(self):
        with patch('walk_signal.MODEL') as path:
            path.read_text.return_value=json.dumps(dict(version=1,link='home',weights=[1]*13))
            self.assertIsNone(load_weights('away'))
            self.assertEqual(load_weights('home'),[1]*13)
            path.read_text.return_value='{}'
            self.assertIsNone(load_weights('home'))

    def test_requires_recent_independent_warning_and_fresh_data(self):
        signal=WalkSignal([3.]+[0.]*12)
        p=SimpleNamespace(ready=True,last_hit=None,short=SimpleNamespace(detected=False))
        history=[]
        def feed(i,warning=False):
            t=i/10
            p.fresh=t
            history.append((t,-60-8*(i%2),-60-5*(i%2),-60-4*(i%2)))
            signal.observe(t,history,p,warning)
            return signal.active(t)
        for i in range(50):self.assertFalse(feed(i))
        self.assertTrue(feed(50,True))
        self.assertTrue(feed(51))
        for i in range(52,100):feed(i)
        self.assertFalse(feed(100))
        self.assertTrue(feed(101,True))
        p.last_hit=10.2
        self.assertFalse(feed(102))
        self.assertIsNone(signal.support)

    def test_route_reset_preserves_model_but_clears_evidence(self):
        cue=RouteCue()
        cue.learned.weights=[1]*13
        cue.learned.support=10
        cue.fresh=10
        self.assertEqual(cue.state(10),'beacon')
        cue.observe(11,(-60,-60,-60),7)
        self.assertIsNone(cue.state(11))
        self.assertEqual(cue.learned.weights,[1]*13)

    def test_early_advisory_requires_fresh_burst_and_consistent_scores(self):
        def replay(cooling=False,weak=False,burst=True):
            signal=WalkSignal([2.]+[0.]*12)
            p=SimpleNamespace(ready=True,last_hit=None,short=SimpleNamespace(detected=False),
                              cooling=lambda t:cooling)
            history=[]
            for i in range(40):
                p.fresh=i/10
                history.append((p.fresh,-60,-61,-62))
                p.short.detected=burst and i==39
                signal.weights[0]=.5 if weak and i==35 else 2.
                signal.observe(p.fresh,history,p,False)
            self.assertIsNone(signal.anchor)
            self.assertFalse(signal.active(5))
            return signal.active(3.9)
        self.assertTrue(replay())
        self.assertFalse(replay(cooling=True))
        self.assertFalse(replay(weak=True))
        self.assertFalse(replay(burst=False))
