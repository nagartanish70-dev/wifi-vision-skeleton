import unittest
from live_motion import LiveMotion


class LiveTests(unittest.TestCase):
    def setUp(self):
        self.m = LiveMotion()

    def feed(self, start, end, move):
        for n in range(start, end):
            offset = 4 if move and n%2 else 0
            self.m.observe(n/10, (-51+offset,-52+offset,-50+offset), n)

    def test_repeat_without_count_timer(self):
        self.feed(0,14,True)
        self.assertTrue(self.m.active)
        self.feed(14,22,False)
        self.assertFalse(self.m.active)
        self.feed(22,30,True)
        self.assertTrue(self.m.active)

    def test_stale_reset_and_duplicates(self):
        self.feed(0,14,True)
        self.m.observe(1.8,(-50,-50,-50),13)
        self.assertEqual(self.m.state(2),dict(rate=None,active=False))
        self.feed(20,21,True)
        self.assertIsNone(self.m.rate)
        self.feed(21,35,True)
        self.m.observe(3.5,(-50,-50,-50),1)
        self.assertFalse(self.m.active)
        self.assertIsNone(self.m.rate)

    def test_one_spike_or_flat_driver(self):
        self.feed(0,12,False)
        self.feed(12,14,True)
        self.feed(14,30,False)
        self.assertFalse(self.m.active)
        for i in range(30,55):
            self.m.observe(i/10,(-51,-52,-51+5*(i%2)),i)
            self.assertFalse(self.m.active)
