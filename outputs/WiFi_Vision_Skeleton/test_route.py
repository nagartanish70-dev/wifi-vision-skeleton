import unittest
from types import SimpleNamespace
from chair import key_for
from route_match import Route

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.rows=[[i/2,-62,-62+(5 if i>=58 else 0),-65+(5 if 18<=i<31 else 0)] for i in range(65)]
        self.record=dict(reason='Arrived',baseline=0,end=32,link=key_for('desk'),rows=self.rows)

    def replay(self,data,key='desk'):
        m=Route(self.record)
        for t,(_,_,a,b) in zip([r[0] for r in self.rows],data):
            m.feed(t,SimpleNamespace(key=key,average_signal=a,beacon_signal=b))
        return m

    def test_order_and_link(self):
        m=self.replay(self.rows)
        self.assertEqual(m.count,1)
        self.assertTrue(m.state(32)['active'])
        self.assertFalse(m.state(34)['active'])
        self.assertEqual(self.replay(reversed(self.rows)).count,0)
        self.assertEqual(self.replay(self.rows,'other').count,0)
        self.assertEqual(self.replay([self.rows[0]]*65).count,0)

    def test_reject_interrupted(self):
        with self.assertRaises(ValueError):
            Route(dict(self.record,reason='Time limit'))

class StairTests(unittest.TestCase):
    def make(self):
        from route_match import StairPattern
        samples=[[i/10,-62,-62+3*int(i>300),-64+2*int(190<=i<270)] for i in range(401)]
        record=dict(link='test',baseline=10,end=40,reason='Arrived',rows=samples)
        return StairPattern([record,record])

    def test_sustained_recovery_only(self):
        for recovery,expected in [(0,0),(3,0),(9,1)]:
            m=self.make()
            for i in range(300):
                b=-66 if i==100 else -62 if 101<=i<101+10*recovery else -64
                m.observe(i/10,[-62,-63,b])
            self.assertEqual(m.count,expected)
            self.assertFalse(m.state(32)['ready'])

    def test_gap_clears_partial_match(self):
        m=self.make()
        for i in range(300):
            if 100<i<115:continue
            m.observe(i/10,[-62,-63,-64 if i<100 else -66 if i==100 else -62])
        self.assertEqual(m.count,0)

    def test_no_display_points_while_waiting_or_after_weak_recovery(self):
        m=self.make()
        for i in range(230):
            level=-66 if i==100 else -63 if 110<=i<150 else -64
            m.observe(i/10,[-62,-63,level])
            if i==155:self.assertTrue(m.dips)
        self.assertEqual(m.count,0)
        self.assertTrue(m.history)
        self.assertTrue(all(score==0 for _,score in m.history))

class FreshBeaconTests(unittest.TestCase):
    def simulate(self,counter):
        m=StairTests().make()
        m.require_counter=True
        checks=[]
        for i in range(231):
            b=-66 if i==100 else -62 if i>100 else -64
            m.observe(i/10,[-62,-63,b],counter(i))
            checks.extend(m.decisions)
        return m,checks

    def test_fresh_equal_strength_can_count(self):
        m,_=self.simulate(lambda i:i)
        self.assertEqual(m.count,1)
        self.assertEqual(m.state(23)['coverage'],'ready')

    def test_packet_only_dip_ignored(self):
        m,_=self.simulate(lambda i:99 if i==100 else i)
        self.assertEqual(m.count,0)

    def test_held_average_cannot_confirm(self):
        m,c=self.simulate(lambda i:min(i,140))
        self.assertEqual(m.count,0)
        self.assertEqual(c[0][-1],'sparse recovery')
        self.assertEqual(m.state(23)['coverage'],'paused')

    def test_late_gap_blocks_even_with_many_rows(self):
        m,c=self.simulate(lambda i:min(i,175))
        self.assertEqual(m.count,0)
        self.assertGreater(c[0][2],50)

    def test_counter_jump_not_many_votes(self):
        m,c=self.simulate(lambda i:i if i<=100 else 100+(i//20-5)*100)
        self.assertEqual(m.count,0)
        self.assertLess(c[0][2],6)

    def test_counter_reset_cancels_candidate(self):
        for replacement in (0,None):
            m,c=self.simulate(lambda i:replacement if i==130 else i)
            self.assertEqual(m.count,0)
            self.assertFalse(c)
