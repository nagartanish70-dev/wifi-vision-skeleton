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

    def test_second_burst_needs_fresh_evidence_and_cannot_chain(self):
        def run(width=46,gap=False,amplitude=6):
            p=Passage()
            hits=[]
            for i in range(600):
                if gap and 380<=i<390:
                    continue
                active=200<=i<280 or 350<=i<350+width or 465<=i<511
                p.observe(i/10,-60+amplitude*(i%2)*active,i)
                if p.matched:
                    hits.append((i,p.return_hit))
                    self.assertTrue(p.state(i/10)['active'])
                    self.assertFalse(p.state(i/10)['resumed'])
                    self.assertTrue(p.cooling(i/10))
                    if p.return_hit:
                        self.assertAlmostEqual(p.burst_start,33.5)
                        self.assertTrue(p.after(33))
                        self.assertFalse(p.after(34))
            return hits
        self.assertEqual(run(),[(298,False),(415,True)])
        for options in [dict(width=30),dict(width=70),dict(amplitude=4),dict(gap=True)]:
            with self.subTest(options=options):
                self.assertEqual(run(**options),[(298,False)])

    def test_sustained_second_burst(self):
        def replay(start=340,width=160,gap=False,amplitude=6):
            p=Passage()
            hits=[]
            for i in range(640):
                if gap and 440<=i<451:
                    continue
                level=6 if 200<=i<280 else amplitude if start<=i<start+width else 0
                p.observe(i/10,-60+level*(i%2),i)
                if p.matched:
                    hits.append(p.return_hit)
            return hits
        self.assertEqual(replay(),[False,True])
        for kwargs in (dict(start=300),dict(width=100),dict(width=240),
                       dict(gap=True),dict(amplitude=4)):
            with self.subTest(**kwargs):
                self.assertEqual(replay(**kwargs),[False])

    def test_shorter_return_with_late_surge(self):
        p=Passage()
        hits=[]
        for i in range(600):
            # Eight seconds of moderate changes, then a two-second surge.
            if 340<=i<420:
                change=(i//2)%2
            else:
                change=(i%2)*(200<=i<280 or 420<=i<440)
            p.observe(i/10,-60+6*change,i)
            if p.matched:
                hits.append((i,p.return_hit))
        self.assertEqual(hits,[(298,False),(457,True)])

    def test_full_quiet_baseline_rearms_ordinary_walk(self):
        p=Passage()
        hits=[]
        armed=[]
        for i in range(700):
            active=any(start<=i<start+80 for start in (200,390,580))
            p.observe(i/10,-60+4*(i%2)*active,i)
            if p.rearmed_at==i/10:
                armed.append(i/10-p.last_hit)
            if p.matched:
                hits.append(i)
                self.assertTrue(p.cooling(i/10))
                self.assertFalse(p.return_hit)
        self.assertEqual(hits,[298,488,678])
        self.assertEqual(len(armed),2)
        self.assertTrue(all(8<=age<9 for age in armed))

    def test_activity_or_missing_samples_cannot_rearm(self):
        for case in ('noise','drop','duplicate'):
            p=Passage()
            for i in range(435):
                if case=='drop' and 325<=i<346:continue
                active=200<=i<280 or (case=='noise' and i>=310)
                counter=319 if case=='duplicate' and i>=320 else i
                p.observe(i/10,-60+4*(i%2)*active,counter)
            self.assertIsNone(p.rearmed_at,case)
            self.assertEqual(p.count,1)
            self.assertTrue(p.cooling(43.4))
