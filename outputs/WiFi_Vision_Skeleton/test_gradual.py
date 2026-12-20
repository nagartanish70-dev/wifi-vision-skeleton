"""The gradual cue must not turn weak signal changes into passage counts."""
import unittest
from passage import Passage
from turn_walk import replay_gradual


def slow_build():
    level=-60
    for i in range(240):
        # 12 quiet seconds, then 30%, 27.5%, 47.5% changes in successive bins.
        if 120<=i<132 or 160<=i<171 or 221<=i<240:
            level=-124-level
        yield (i+1)/10,level,i


class GradualTests(unittest.TestCase):
    def test_provisional_cue_only(self):
        p=Passage()
        for t,level,n in slow_build():
            p.observe(t,level,n)
        self.assertTrue(p.state(24)['gradual'])
        self.assertTrue(p.gradual_after(10))
        self.assertFalse(p.gradual_after(15))
        self.assertFalse(p.state(25)['gradual'])
        self.assertFalse(p.rising)
        self.assertFalse(p.candidates)
        for i in range(240,340):
            p.observe((i+1)/10,level,i)
        self.assertFalse(p.state(34)['gradual'])
        self.assertEqual(p.count,0)

    def test_replay_never_joins_gaps_or_old_readings(self):
        data=dict(rows=[[t,0,0,v] for t,v,_ in slow_build()],
                  counters=[[0,n] for _,_,n in slow_build()],cue=10,end=24,gaps=[])
        self.assertIsNotNone(replay_gradual(data))
        self.assertIsNone(replay_gradual(dict(data,gaps=[[15,'lost']])))
        self.assertIsNone(replay_gradual(dict(data,cue=15)))
        self.assertIsNone(replay_gradual(dict(data,counters=[[0,1]]*240)))

    def test_new_rise_logged_once(self):
        p=Passage()
        events=[]
        for t,level,n in slow_build():
            p.observe(t,level,n)
            if p.gradual_event:events.append(p.gradual_event)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]['method'],Passage.gradual_method)
        self.assertEqual(events[0]['quiet_rate'],0)
        self.assertGreaterEqual(events[0]['peak_rate'],.35)
        p.observe(24.01,level,n)
        self.assertIsNone(p.gradual_event)

    def test_first_short_is_relative_to_walk(self):
        from turn_walk import replay_cues
        rows=[[i/10,0,0,-60+4*(i%2)] for i in range(120)]
        d=dict(rows=rows,counters=[[i,i] for i in range(120)],gaps=[],cue=7,end=12)
        self.assertEqual(replay_cues(d)[0],3)
        self.assertIsNone(replay_cues(dict(d,end=9))[0])
        self.assertIsNone(replay_cues(dict(d,gaps=[[9.6,'lost']]))[0])
