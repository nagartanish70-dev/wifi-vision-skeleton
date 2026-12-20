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

    def test_approach_needs_two_channels_below_beacon(self):
        for change,expected in [(-4,True),(0,False),(4,False)]:
            cue=RouteCue()
            for i in range(125):
                moving=i>=100
                pulse=moving and i%2==0
                cue.observe(i/10,(-60-8*pulse,-60+change*pulse,
                                  -60-4*(moving and i%4==0)),i)
            self.assertEqual(cue.state(12.4)=='beacon',expected)
            self.assertIsNone(cue.state(13.1))

    @staticmethod
    def ramp(width=4, gap=False, slowdown=True):
        # Distribute changes over six two-second bins, then slow down.
        counts=[0]*6+[5,5,6,6,6,10]+[5 if slowdown else 10]*2
        model=Passage()
        high=False
        for i in range(280):
            k=counts[i//20]
            if (i*k)%20<k:
                high=not high
            if gap and 240<=i<250:
                continue
            model.observe(i/10,-61+width*high,i)
            yield i/10,model

    def test_ramp_needs_new_readings_and_slowdown(self):
        for options in [dict(gap=True),dict(slowdown=False),dict(width=3)]:
            self.assertFalse(any(p.matched for t,p in self.ramp(**options)))
        hits=[]
        for t,p in self.ramp():
            if p.gradual_event:
                self.assertFalse(p.matched)
                start=t
            if p.matched:
                self.assertGreaterEqual(t-start,2)
                self.assertEqual(p.trial.pending,start)
                self.assertTrue(p.after(start-12))
                self.assertFalse(p.after(start-11))
                self.assertTrue(p.cooling(t))
                hits.append(t)
        self.assertEqual(len(hits),1)
        self.assertEqual(p.count,1)

    def test_surge_needs_quiet_baseline_and_both_receiver_channels(self):
        for prior,instant,driver,expected in [(0,12,6,True),(2,12,6,False),
                                               (0,6,6,False),(0,12,2,False)]:
            cue=RouteCue()
            for i in range(130):
                moving=i>=100
                pulse=moving and i%2==0
                beacon=-60-(4*(i%4<2) if moving else prior*(i%2))
                cue.observe(i/10,(-60-instant*pulse,-60-driver*pulse,beacon),i)
            self.assertEqual(cue.state(12.9)=='beacon',expected)

    @staticmethod
    def prolonged_ramp(width=6, gap=False, slowdown=True):
        counts=[0]*6+[5,5,6,6,6,10]+[13,14]+[0 if slowdown else 14]*6
        model=Passage()
        high=False
        for i in range(400):
            k=counts[i//20]
            if (i*k)%20<k:
                high=not high
            if gap and 270<=i<280:
                continue
            model.observe(i/10,-60-width*high,i)
            yield i/10,model

    def test_long_ramp_keeps_its_start_when_peak_strengthens(self):
        hits=[]
        for t,p in self.prolonged_ramp():
            if p.gradual_event:
                ramp=t
            if p.rising:
                self.assertEqual(p.ramp_at,ramp)
            if p.matched:
                self.assertTrue(28<=t<30)
                self.assertAlmostEqual(p.burst_start,ramp-12)
                self.assertGreaterEqual(p.peak,.60)
                self.assertLessEqual(p.settled,.30)
                self.assertIsNone(p.ramp_at)
                self.assertIsNotNone(p.trial.pending)
                hits.append(t)
        self.assertEqual(len(hits),1)
        self.assertEqual(p.count,1)

    def test_strong_peak_shortcut_needs_range_continuity_and_drop(self):
        # A smaller excursion still qualifies under the original four-second
        # slowdown rule, but must never take the faster path.
        self.assertEqual([p.rise_lead for t,p in self.prolonged_ramp(width=4) if p.matched],[4.0])
        for options in [dict(gap=True),dict(slowdown=False)]:
            with self.subTest(options=options):
                self.assertFalse(any(p.matched for t,p in self.prolonged_ramp(**options)))

    def test_continuous_motion_when_baseline_is_already_active(self):
        for width,driver,expected in [(4,4,'beacon'),(2,4,None),(4,1,None)]:
            cue=RouteCue()
            for i in range(120):
                cue.observe(i/10,(-60-8*(i%2),-60-driver*(i%2),
                                   -60-width*((i//2)%2)),i)
            self.assertEqual(cue.state(11.9),expected)
            cue.observe(12,(-60,-60,-60),120,hit=True)
            self.assertIsNone(cue.state(12))
            cue.observe(13,(-60,-60,-60),125)
            self.assertIsNone(cue.state(13))

    def test_fast_onset_filters_spikes_and_weak_channels(self):
        def window(instant=10,driver=3):
            return [(i/10,-60-instant*(i%2),-60-driver*(i%2),
                     -60-4*((i//2)%2)) for i in range(20)]
        self.assertTrue(RouteCue.fast_onset(1.9,window()))
        self.assertFalse(RouteCue.fast_onset(1.9,window(6)))
        self.assertFalse(RouteCue.fast_onset(1.9,window(driver=1)))
        self.assertFalse(RouteCue.fast_onset(1.9,window()[6:]))
        isolated=[(t,i,g,-60-5*(t==1.5)) for t,i,g,b in window()]
        self.assertFalse(RouteCue.fast_onset(1.9,isolated))
        one_half=[(t,i,g,b if t>=1 else -60) for t,i,g,b in window()]
        self.assertFalse(RouteCue.fast_onset(1.9,one_half))

    def test_fast_warning_clears_when_samples_stop(self):
        cue=RouteCue()
        for i in range(120):
            active=i>=100
            cue.observe(i/10,(-60-10*(i%2)*active,-60-3*(i%2)*active,
                              -60-4*((i//2)%2)*active),i)
        self.assertEqual(cue.state(11.9),'beacon')
        self.assertIsNone(cue.state(12.6))
        cue.observe(13,(-60,-60,-60),1)
        self.assertIsNone(cue.state(13))
