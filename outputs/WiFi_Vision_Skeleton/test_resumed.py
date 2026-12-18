import unittest
from passage import Passage


class ResumedTests(unittest.TestCase):
    def run_stream(self,second=335,width=55,gap=False,amplitude=4):
        p=Passage()
        events=[]
        for i in range(510):
            b=-60
            if i%2:
                if 200<=i<280:b+=4
                elif second<=i<second+width:b+=amplitude
            if gap and 316<=i<328:continue
            p.observe(i/10,b,i)
            if p.resume_event:
                self.assertTrue(p.state(i/10)['resumed'])
                self.assertFalse(p.matched)
                events.append(p.resume_event)
        self.assertFalse(p.state(50.9)['resumed'])
        self.assertEqual(p.count,1)
        return events

    def test_single_provisional_signal(self):
        ev=self.run_stream()
        self.assertEqual(len(ev),1)
        self.assertEqual(ev[0]['method'],Passage.resumed_method)
        self.assertTrue(4<=ev[0]['after_seconds']<=25)

    def test_no_double_advisory(self):
        self.assertEqual(len(self.run_stream(width=140)),1)

    def test_reject_single_weak_or_interrupted_signal(self):
        self.assertEqual(self.run_stream(width=0),[])
        self.assertEqual(self.run_stream(width=12),[])
        self.assertEqual(self.run_stream(amplitude=1),[])
        self.assertEqual(self.run_stream(gap=True),[])
