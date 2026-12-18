import unittest
from chair import Chair, key_for, train, estimate
from radio import Sample


def trial(levels):
    return [[i*.5]+[levels[i//18]]*3 for i in range(144)]


class ChairTests(unittest.TestCase):
    def test_no_separation_or_missing_data(self):
        for rows in ([], trial([-50]*8), trial([-50,-55]*2+[-55,-50]*2)):
            self.assertIsNone(train(rows)[0])

    def test_agreement_and_abstention(self):
        model, _, checks = train(trial([-50,-55]*4))
        self.assertEqual(checks,[0,1]*4)
        self.assertEqual(estimate(model,[-50,-50,-55]),0)
        for x in ([-70]*3,[-52.5]*3,[-50,-55,None]):
            self.assertIsNone(estimate(model,x))

    def test_live_change_and_stale_or_wrong_link(self):
        c=Chair(dict(link=key_for('desk'),samples=trial([-50,-55]*4)))
        for i in range(36):
            v=-50 if i<18 else -55
            c.feed(Sample([v],v,'dBm','desk','',2,instant_signal=v,average_signal=v,beacon_signal=v),i*.5)
            if i==15:
                self.assertEqual(c.state(7.5)['posture'],'Sitting')
        self.assertEqual(c.state(17.5)['posture'],'Standing')
        self.assertEqual(c.state(20)['posture'],'Uncertain')
        c.feed(Sample([-55],-55,'dBm','other','',2),21)
        self.assertFalse(c.state(21)['ready'])

    def test_variation_ignores_shift_and_rejects_ambiguity(self):
        from chair import train_change, classify_change
        rows = trial([-50]*8)
        for i,row in enumerate(rows):
            row[2] += (1 if i%2 else -1)*(2 if i//18%2 else .5)
        cut, checks = train_change(rows)
        self.assertEqual(checks,[0,1]*4)
        self.assertEqual(classify_change(cut,.5),0)
        self.assertEqual(classify_change(cut,2),1)
        self.assertIsNone(classify_change(cut,cut))
        self.assertIsNone(classify_change(cut,4))
        for row in rows:
            row[2] -= 10
        self.assertEqual(train_change(rows)[0],cut)

    def test_report_uses_actual_estimates_and_expires(self):
        c=Chair(dict(link=key_for('desk'),samples=trial([-50,-55]*4)))
        stamps=[]
        for i in range(144):
            c.feed(Sample([-50],-50,'dBm','desk','',2,instant_signal=-50,average_signal=-50+i%2,beacon_signal=-50),i*.5)
            if i%18==17:
                stamps.append(c.state(i*.5)['sample'])
        result=c.report(stamps)
        self.assertEqual(result['answers'],['Sitting']*8)
        self.assertEqual(result['correct'],4)
        self.assertEqual(len(result['samples']),80)
        self.assertEqual(len(result['timeline_ms']),144)
        outcomes={r[0]:r[-1] for r in result['timeline_ms']}
        self.assertEqual([outcomes[t] for t in result['hold_ends_ms']],result['answers'])
        with self.assertRaises(ValueError):
            c.report([stamps[0]]*8)
        c.reset()
        with self.assertRaises(ValueError):
            c.report(stamps)

    def test_short_window_requires_agreement_and_resets(self):
        c=Chair(dict(link=key_for('desk'),samples=trial([-50,-55]*4)))
        c.cut=1.05
        for i in range(7):
            c.feed(Sample([-50],-50,'dBm','desk','',2,instant_signal=-50,average_signal=-50+i%2,beacon_signal=-50),i*.5)
            if i==5:
                self.assertEqual(c.state(2.5)['posture'],'Uncertain')
        self.assertEqual(c.state(3)['seconds'],3)
        self.assertEqual(c.state(3)['posture'],'Sitting')
        c.feed(Sample([-50],-50,'dBm','desk','',2,average_signal=-50),6)
        self.assertEqual(c.state(6)['posture'],'Uncertain')
        self.assertIsNone(c.fast_guess)

    def test_mixed_posture_examples(self):
        from chair import combined,examples
        sit=(1,.5,1,0,1,1,1)
        stand=(.4,.3,0,1,1,1,.1)
        data=[(sit,0),(stand,1),(stand,1)]
        self.assertEqual(combined(stand,data,0)[0],1)
        self.assertEqual(combined(sit,data,0)[0],0)
        self.assertIsNone(combined((0,)*7,data,0)[0])
        self.assertIsNone(combined(sit,[(sit,0),(sit,1)],0)[0])
        with self.assertRaises(ValueError):
            examples([{'link':'different'}],'desk')

    def test_one_poll_does_not_flip_posture(self):
        chair=Chair(dict(link='desk',samples=trial([-50,-55]*4)))
        chair.cut=1
        chair.update_guess(0,1)
        chair.update_guess(1,1.5)
        self.assertEqual(chair.guess,0)
        chair.update_guess(0,2)
        chair.update_guess(1,2.5)
        self.assertEqual(chair.guess,0)
        chair.update_guess(1,3)
        self.assertEqual(chair.guess,1)
        chair.update_guess(None,3.5)
        chair.update_guess(None,4)
        self.assertIsNone(chair.guess)
        chair.reset()
        self.assertIsNone(chair.pending_since)

    def test_flat_driver_average_clears_past_label(self):
        from chair import classify_change
        self.assertIsNone(classify_change(1.05,0))
        c=Chair(dict(link=key_for('desk'),samples=trial([-50,-55]*4)))
        c.cut=1.05
        for i in range(28):
            v=-50+i%2 if i<12 else -50
            c.feed(Sample([v],v,'dBm','desk','',2,instant_signal=v,average_signal=v,beacon_signal=v),i*.5)
            if i==11:
                self.assertEqual(c.state(5.5)['posture'],'Sitting')
        self.assertEqual(c.state(13.5)['posture'],'Uncertain')
        self.assertEqual(c.state(13.5)['reason'],'flat')

    def test_alternating_candidates_cannot_preserve_old_guess(self):
        c=Chair(dict(link='desk',samples=trial([-50,-55]*4)))
        c.cut=1.05
        c.update_guess(0,0)
        for i in range(1,15):
            c.update_guess(1 if i%2 else None,i*.5)
            if i>=2:
                self.assertIsNone(c.guess)
        c.update_guess(1,7.5)
        c.update_guess(1,8)
        self.assertEqual(c.guess,1)

