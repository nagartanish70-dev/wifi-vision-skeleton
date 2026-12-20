import unittest

from radio import Sample
from room import RoomMonitor, TOTAL, PREPARE, PHASE_SECONDS


def reading(level, link='router'):
    return Sample([level], level, 'dBm', link, 'test', 2, average_signal=level)


class RoomTests(unittest.TestCase):
    def test_stair_link_tracking_skips_room_detection(self):
        room=RoomMonitor()
        for i in range(180):
            room.track_link(reading(-60+8*(i%2)),i/2)
        self.assertEqual(room.link,'router')
        self.assertEqual(room.last,89.5)
        self.assertFalse(room.samples)
        self.assertIsNone(room.last_alert)
        self.assertEqual(room.count,0)
        room.track_link(reading(-60,'other'),90)
        self.assertEqual(room.link,'other')

    def trial(self, active_phases, step=.5):
        monitor = RoomMonitor()
        start = 24
        for tick in range(int((start + TOTAL) / step) + 1):
            now = tick * step
            if now == start:
                monitor.start(now)
            phase = (now - start - PREPARE) // PHASE_SECONDS
            value = -55 + (6 if phase in active_phases and tick % 2 else 0)
            monitor.feed(reading(value), now)
        return monitor

    def test_room_learns_then_checks_separate_walks(self):
        for step in (.25, .5, 1):
            with self.subTest(step=step):
                monitor = self.trial({1,3,5,7}, step)
                self.assertEqual(monitor.test.result, 'passed')
                self.assertEqual(monitor.test.hits, 2)
                self.assertEqual(monitor.test.false_alerts, 0)
                self.assertTrue(monitor.model)
                for tick in range(1, 12):
                    monitor.feed(reading(-55 + (tick % 2) * 6), 104 + tick * .5)
                self.assertEqual(monitor.count, 1)
                monitor.feed(reading(-50, 'different router'), 110)
                self.assertIsNone(monitor.model)

    def test_quiet_alert_blocks_activation(self):
        monitor = self.trial({1,3,4,5,7})
        self.assertEqual(monitor.test.false_alerts, 1)
        self.assertIsNone(monitor.model)

    def test_final_prompt_cannot_trigger_live_counter(self):
        monitor = self.trial({1,3,5,7})
        for tick in range(1, 14):
            monitor.feed(reading(-55), 104 + tick * .5)
        self.assertEqual(monitor.count, 0)
        result = monitor.state(111)['test']
        self.assertEqual(len(result['peaks']), 8)
        self.assertEqual(result['cutoff'], 3)
        self.assertEqual(result['selected'], monitor.state(111)['channel'])

    def test_missed_walk_blocks_activation(self):
        monitor = self.trial({1,3,5})
        self.assertEqual(monitor.test.hits, 1)
        self.assertIsNone(monitor.model)

    def test_no_separation_blocks_activation(self):
        monitor = self.trial(set())
        self.assertEqual(monitor.test.result, 'overlap')
        self.assertIsNone(monitor.model)

    def test_lost_signal_interrupts_a_test(self):
        monitor = RoomMonitor()
        for tick in range(12):
            monitor.feed(reading(-50), tick * .5)
        monitor.start(6)
        monitor.feed(reading(-55), 9)
        self.assertEqual(monitor.test.result, 'incomplete')
        self.assertFalse(monitor.state(9)['ready'])

    def level_trial(self, walking_phases):
        monitor = RoomMonitor()
        for tick in range(209):
            now = tick * .5
            if now == 24:
                monitor.start(now)
            phase = (now - 24 - PREPARE) // PHASE_SECONDS
            monitor.feed(reading(-53 if phase in walking_phases else -51), now)
        return monitor

    def test_sustained_level_changes_without_variation_peaks(self):
        monitor = self.level_trial({1, 3, 5, 7})
        self.assertEqual(monitor.test.result, 'passed')
        self.assertIsNotNone(monitor.drop)
        self.assertEqual(monitor.count, 0)
        for tick in range(1, 101):
            monitor.feed(reading(-51 if tick <= 25 else -53), 104 + tick * .5)
            if tick == 60:
                self.assertFalse(monitor.drop.armed)
        self.assertEqual(monitor.count, 1)
        self.assertTrue(monitor.drop.armed)  # Stable new baseline after 30 seconds.
        monitor.feed(reading(-51, 'new network'), 155)
        self.assertIsNone(monitor.drop)

    def test_drop_requires_both_check_walks(self):
        monitor = self.level_trial({1, 3, 5})
        self.assertEqual(monitor.test.result, 'failed')
        self.assertIsNone(monitor.drop)

    def test_small_changes_do_not_enable_drop_detection(self):
        monitor = self.level_trial(set())
        self.assertIsNone(monitor.drop)

    def test_small_drift_can_rearm_but_a_big_shift_cannot(self):
        from room import DropDetector
        detector = DropDetector(-22, 1)
        for tick in range(65):
            self.assertFalse(detector.update(tick * .5, -24)[1])
        self.assertTrue(detector.armed)
        self.assertEqual(detector.threshold, 1.5)
        for tick in range(65, 145):
            detector.update(tick * .5, -35)
        self.assertFalse(detector.armed)
        self.assertEqual(detector.quiet, -22)

    def test_replay_rechecks_link_and_starts_with_fresh_counter(self):
        import hashlib
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from room import replay_trial
        rows = []
        for tick in range(161):
            phase = (tick * .5 - PREPARE) // PHASE_SECONDS
            level = -53 if phase in (1,3,5,7) else -51
            rows.append([tick * .5, level, level, None])
        with TemporaryDirectory() as temp:
            path = Path(temp) / 'test.json'
            path.write_text(json.dumps(dict(samples=rows, link=hashlib.sha256(b'router').hexdigest())))
            with self.assertRaises(ValueError):
                replay_trial(path, 'other')
            monitor = replay_trial(path, 'router')
            self.assertTrue(monitor.test.replayed)
            self.assertFalse(monitor.state(100)['ready'])
            self.assertEqual(monitor.count, 0)
            monitor.feed(reading(-55, 'another'), 101)
            self.assertIsNone(monitor.drop)

    def test_change_rate_separates_equal_ranges(self):
        from room import repeated_changes, learn
        def step(levels):
            return repeated_changes([(i*.5, (v,)) for i,v in enumerate(levels)])
        slow = step([-45]*3+[-41]*4)
        fast = step([-45,-41,-45,-41,-45,-41,-45])
        self.assertLess(slow, 1)
        self.assertEqual(fast, 4)
        self.assertEqual(learn([[4,2,3,slow],[4,2,3,fast]]*2)[0], 3)
        self.assertIsNone(learn([[4,2,3,slow]]*4))

    def test_trial_keeps_only_prompted_recording(self):
        monitor = self.trial({1,3,5,7})
        self.assertEqual(len(monitor.test.trace),161)
        self.assertEqual(monitor.test.trace[-1][0],80)
        monitor.feed(reading(-55),104.5)
        self.assertEqual(len(monitor.test.trace),161)

    def test_instant_alerts_require_reversal_and_agreement(self):
        def run(series, frozen=None):
            m = RoomMonitor()
            m.model = (0, 5)
            for tick, level in enumerate(series):
                s = reading(level)
                s.instant_signal = level
                s.average_signal = -50 if frozen == 'driver' else level
                s.beacon_signal = -50 if frozen == 'beacon' else level
                m.feed(s, tick / 2)
            return m
        self.assertEqual(run([-50]*10 + [-58]*10).count, 0)
        for source in ('driver','beacon'):
            self.assertEqual(run([-50,-58]*10, source).count, 0)
        monitor = run([-50,-58]*10)
        self.assertEqual(monitor.count, 1)
        self.assertTrue(monitor.state(9.6)['confirmed'])
        self.assertFalse(monitor.state(12)['confirmed'])

    def test_no_approval_for_unsupported_check_walks(self):
        m = RoomMonitor()
        for tick in range(209):
            now = tick / 2
            if now == 24:
                m.start(now)
            phase = (now - 24 - PREPARE) // PHASE_SECONDS
            s = reading(-50)
            s.instant_signal = -58 if phase in (1,3,5,7) and tick % 2 else -50
            s.beacon_signal = -50
            m.feed(s, now)
        self.assertEqual(m.test.result, 'failed')
        self.assertEqual(m.test.hits, 0)
        self.assertIsNone(m.model)
