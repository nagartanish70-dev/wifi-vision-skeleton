import unittest
from types import SimpleNamespace
from hand import PLAN,train,live_hand


def block(label):
    level={'down':-50,'left':-57,'right':-42}[label]
    return [[i/10,level+i%2,level,level] for i in range(60)]


class HandTests(unittest.TestCase):
    def test_separate_checks(self):
        record=dict(labels=PLAN,blocks=list(map(block,PLAN)))
        model=train(record)
        self.assertTrue(model['passed'])
        record['blocks'][9]=block('right')
        failed=train(record)
        self.assertEqual(failed['examples'],model['examples'])
        self.assertFalse(failed['passed'])
        self.assertEqual(failed['false'],1)
        self.assertEqual(live_hand(failed,None,None,6),'inconclusive')

    def test_flat_and_incomplete(self):
        flat=[[i/10,-50,-50,-50] for i in range(60)]
        record=dict(labels=PLAN,blocks=[flat]*15)
        self.assertFalse(train(record)['passed'])
        record['blocks'][0]=[]
        with self.assertRaises(ValueError):
            train(record)

    def test_seated_only(self):
        model=train(dict(labels=PLAN,blocks=list(map(block,PLAN))))
        monitor=SimpleNamespace(rows=block('right')[20:])
        chair=dict(ready=True,posture='Sitting')
        self.assertEqual(live_hand(model,monitor,chair,6),'right')
        self.assertEqual(live_hand(model,monitor,chair,7),'paused')
        chair['posture']='Standing'
        self.assertEqual(live_hand(model,monitor,chair,6),'paused')

    def test_paired_samples(self):
        from hand_change import STEPS
        data=dict(labels=STEPS,blocks=[block(label)[:30] for label in STEPS])
        model=train(data)
        self.assertTrue(model['passed'])
        rows=block('down')[:30]+[[r[0]+3,*r[1:]] for r in block('right')[:30]]
        monitor=SimpleNamespace(rows=rows[-40:],hand_rows=rows)
        self.assertEqual(live_hand(model,monitor,dict(ready=True,posture='Sitting'),6),'right')
        monitor.hand_rows=rows[-30:]
        self.assertEqual(live_hand(model,monitor,dict(ready=True,posture='Sitting'),6),'unknown')

    def test_combined_requires_matching_sessions(self):
        from hand_change import STEPS
        from hand_combined import combine
        a=dict(link='desk',labels=PLAN,blocks=list(map(block,PLAN)))
        b=dict(link='desk',labels=STEPS,blocks=[block(k)[:30] for k in STEPS])
        with self.assertRaises(ValueError):
            combine([a,a])
        with self.assertRaises(ValueError):
            combine([a,dict(b,link='elsewhere')])
        # Identical variation with only an absolute signal offset is ambiguous.
        self.assertFalse(combine([a,b])['passed'])

    def test_combined_confirm_and_clear(self):
        from unittest.mock import patch
        from hand_combined import HandTracker
        tracker=HandTracker(dict(passed=True))
        chair=dict(ready=True,posture='Sitting')
        monitor=SimpleNamespace(rows=[],guess=lambda t:(chair['posture'],'pairs'))
        with patch('hand_combined.estimate',return_value='right'):
            for i in range(8):
                monitor.rows.append([i/10])
                tracker.update(monitor)
                if i<6:self.assertEqual(tracker.state(i/10,chair),'checking')
            self.assertEqual(tracker.state(.7,chair),'right')
            self.assertEqual(tracker.state(1,chair),'paused')
            monitor.rows.append([1.1])
            tracker.update(monitor)
            self.assertEqual(tracker.state(1.1,chair),'checking')
            chair['posture']='Standing'
            monitor.rows.append([1.2])
            tracker.update(monitor)
            self.assertEqual(tracker.state(1.2,chair),'paused')
