"""Local Wi-Fi variation monitor and guided, held-out crossing test."""
from collections import deque
import hashlib
import json
import math
from statistics import fmean

from radio import Sample, quantile


CHANNELS = ('instant_signal', 'average_signal', 'beacon_signal')
LABELS = ('Instant', 'Driver average', 'Beacon average', 'Repeated changes')
WINDOW = 3.0
PHASE_SECONDS = 9
PREPARE = 8
ROUNDS = 4
LEARN_ROUNDS = 2
TOTAL = PREPARE + ROUNDS * 2 * PHASE_SECONDS
MEAN_WINDOW = PHASE_SECONDS - 1


class DropDetector:
    """Recognize a sustained fall from a recently observed quiet level."""
    def __init__(self, quiet, gap):
        self.reference = quiet
        self.gap = gap
        self.quiet = quiet
        self.cutoff = quiet - gap / 2
        self.threshold = max(1, gap / 2)
        self.recent = deque()
        self.baseline = deque()
        self.armed = False
        self.since = None

    def update(self, now, level):
        # A changed resting position can shift the whole link. Only adjust
        # after 30 s below the original reference, and never for a large drift.
        if level >= self.reference:
            self.baseline.clear()
            self.quiet = self.reference
        else:
            self.baseline.append((now, level))
            while now - self.baseline[0][0] > 31:
                self.baseline.popleft()
            if now - self.baseline[0][0] >= 30:
                values = [v for _, v in self.baseline]
                upper = quantile(values, .75)
                if upper - quantile(values, .1) <= 2 and upper >= self.reference - 3:
                    self.quiet = upper
                else:
                    self.quiet = self.reference
        self.cutoff = self.quiet - self.gap / 2
        self.threshold = max(1.5 if self.quiet != self.reference else 1, self.gap / 2)
        self.recent.append((now, level))
        while now - self.recent[0][0] > 12:
            self.recent.popleft()
        peak = max(v for _, v in self.recent)
        drop = peak - level
        if level >= self.quiet:
            self.armed = True
        if peak < self.quiet:
            self.armed = False
        if not self.armed or level > self.cutoff or drop < self.threshold:
            self.since = None
        elif self.since is None:
            self.since = now
        elif now - self.since >= .45:
            self.since = None
            self.armed = False
            return drop, True
        return drop, False


def spread(values):
    """A trimmed signal range in dB. One extreme reading cannot set either end."""
    if len(values) < 4 or None in values:
        return None
    ordered = sorted(values)
    return ordered[-2] - ordered[1]


def repeated_changes(samples):
    """Average successive instant RSSI changes at roughly half-second spacing."""
    rows = []
    for t, values in reversed(samples):
        if not rows or rows[-1][0] - t >= .45:
            rows.append((t, values[0]))
    if len(rows) < 4 or rows[0][0] - rows[-1][0] < 1.95:
        return None
    return fmean(min(6, abs(a[1] - b[1])) for a, b in zip(rows, rows[1:]))


def corroborated(samples, scores):
    """Require both directions of change and agreement from available averages."""
    instant = [values[0] for _, values in samples]
    steps = [v-u for u,v in zip(instant, instant[1:])]
    if not steps or min(steps) > -2 or max(steps) < 2:
        return False
    for i in (1, 2):
        if any(values[i] is not None for _, values in samples):
            if scores[i] is None or scores[i] < 2:
                return False
    return True


def learn(peaks):
    """Choose the channel with the largest consistent separation in the first pairs."""
    candidates = []
    for index in range(len(LABELS)):
        scores = [phase[index] for phase in peaks]
        if None in scores:
            continue
        quiet = max(scores[::2])
        walking = min(scores[1::2])
        gap = walking - quiet
        # A mean step size is smaller than the full window range.
        required = .75 if index == 3 else 1
        if gap >= required and walking >= 2:
            candidates.append((gap / (quiet + 1), index, (quiet + walking) / 2))
    if not candidates:
        return None
    _, channel, threshold = max(candidates)
    return channel, threshold


class WalkTest:
    def __init__(self, now):
        self.start = now
        self.phase = -1
        self.peaks = []
        self.candidate = None
        self.rows = []
        self.result = None
        self.hits = None
        self.false_alerts = None
        self.means = []
        self.levels = []
        self.drop_profile = None
        self.replayed = False
        self.trace = []
        self.supported_peaks = []

    def finish_phase(self):
        # Only use full windows collected within a single prompt. Require a
        # second reading half a second later, exactly as in live monitoring.
        peaks = [None] * len(LABELS)
        if len(self.rows) >= 3 and self.rows[-1][0] - self.rows[0][0] >= 3:
            for i in range(len(LABELS)):
                values = [scores[i] for _, scores, _, _ in self.rows]
                if None not in values:
                    peaks[i] = max(values)
        self.peaks.append(peaks)
        supported = [scores[0] for _, scores, _, ok in self.rows if ok]
        self.supported_peaks.append(max(supported, default=0) if peaks[0] is not None else None)
        self.means.append(self.rows[-1][2] if self.rows and self.rows[-1][0] >=
                          self.start + PREPARE + (self.phase + 1)*PHASE_SECONDS - 1.1 else None)
        self.rows.clear()
        if len(self.peaks) == 2 * LEARN_ROUNDS:
            self.candidate = learn(self.peaks)
            if not self.candidate and None not in self.means:
                quiet = min(self.means[::2])
                gap = quiet - max(self.means[1::2])
                if gap >= 1:
                    self.drop_profile = (quiet, gap)

    def check_drop(self):
        if None in self.means:
            self.result = 'incomplete'
            return
        detector = DropDetector(*self.drop_profile)
        alerts = set()
        for now, phase, level in self.levels:
            _, fired = detector.update(now, level)
            if fired:
                alerts.add(phase)
        checks = range(2 * LEARN_ROUNDS, 2 * ROUNDS)
        self.hits = sum(i in alerts for i in checks if i % 2)
        self.false_alerts = sum(i in alerts for i in checks if not i % 2)
        separated = all((self.means[i] <= detector.cutoff) == bool(i % 2) for i in checks)
        self.result = 'passed' if separated and not self.false_alerts and self.hits == len(checks)//2 else 'failed'

    def finish(self):
        if self.drop_profile:
            self.check_drop()
            return
        checked = self.peaks[2 * LEARN_ROUNDS:]
        if not self.candidate:
            usable = any(None not in values for values in zip(*self.peaks[:2 * LEARN_ROUNDS]))
            self.result = 'overlap' if usable else 'incomplete'
            return
        channel, threshold = self.candidate
        values = [row[channel] for row in checked]
        if None in values:
            self.result = 'incomplete'
            return
        if channel == 0:
            # Lock the original threshold before applying the extra checks.
            values = self.supported_peaks[2 * LEARN_ROUNDS:]
        self.hits = sum(v >= threshold for v in values[1::2])
        self.false_alerts = sum(v >= threshold for v in values[::2])
        self.result = 'passed' if self.hits == len(checked) // 2 and not self.false_alerts else 'failed'

    def feed(self, now, scores, level=None, supported=False):
        if self.result:
            return
        elapsed = now - self.start - PREPARE
        phase = min(2 * ROUNDS, math.floor(elapsed / PHASE_SECONDS))
        if phase < 0:
            return
        while self.phase < phase:
            if self.phase >= 0:
                self.finish_phase()
            self.phase += 1
        if self.phase == 2 * ROUNDS:
            self.finish()
        else:
            if level is not None:
                self.levels.append((now, phase, level))
            if elapsed - phase * PHASE_SECONDS >= WINDOW + 1:
                self.rows.append((now, scores, level, supported))

    def state(self, now):
        phase = self.phase
        deadline = self.start + PREPARE + (phase + 1) * PHASE_SECONDS
        return {
            'stage': self.result or ('prepare' if phase < 0 else 'walk' if phase % 2 else 'still'),
            'running': not self.result,
            'remaining': max(0, math.ceil(deadline - now)) if not self.result else 0,
            'round': min(ROUNDS, max(0, phase) // 2 + 1),
            'rounds': ROUNDS,
            'learn_rounds': LEARN_ROUNDS,
            'hits': self.hits,
            'false_alerts': self.false_alerts,
            'checks': ROUNDS - LEARN_ROUNDS,
            'channels': LABELS,
            'means': self.means if self.result else [],
            'method': 'drop' if self.drop_profile else 'variation',
            'replayed': self.replayed,
            'supported_peaks': list(self.supported_peaks) if self.result else [],
            'peaks': list(self.peaks) if self.result else [],
            'selected': LABELS[self.candidate[0]] if self.candidate else None,
            'cutoff': self.candidate[1] if self.candidate else None,
            'progress': min(1, max(0, (now - self.start) / TOTAL)) if not self.result else 1,
        }


class RoomMonitor:
    def __init__(self):
        self.link = None
        self.last = None
        self.samples = deque()
        self.scores = deque()
        self.history = deque(maxlen=800)
        self.events = deque(maxlen=8)
        self.test = None
        self.model = None
        self.drop = None
        self.raw = deque()
        self.level = None
        self.count = 0
        self.active_until = 0
        self.resume_after = 0
        self.last_alert = None
        self.last_score = None
        self.confirmed = False
        self.baseline = []
        self.started = None
        self.auto_threshold = None
        self.auto_channel = 0

    def reset(self):
        interrupted = self.test if self.test and not self.test.result else None
        self.__init__()
        if interrupted:
            interrupted.result = 'incomplete'
            self.test = interrupted

    def start(self, now):
        if self.last is None or now - self.last >= 2:
            raise ValueError('Wait for a live Wi-Fi reading.')
        if self.test and not self.test.result:
            raise ValueError('A room test is already running.')
        if self.last_score is None:
            raise ValueError('Wait for enough fresh samples.')
        self.test = WalkTest(now)
        self.active_until = 0
        if self.drop:
            self.drop = DropDetector(self.drop.reference, self.drop.gap)

    def stop(self):
        if self.test and not self.test.result:
            self.test.result = 'stopped'
            self.resume_after = self.last + (MEAN_WINDOW if self.drop else WINDOW + 1)

    def track_link(self, sample, now):
        """Track adapter freshness without running a second movement detector."""
        if self.link is not None and (self.link != sample.key or (self.last is not None and now - self.last >= 2)):
            self.reset()
        if self.last is None:
            self.link = sample.key
            self.started = now
            self.auto_channel = 1 if sample.average_signal is not None else 0
        self.last = now

    def feed(self, sample, now):
        self.track_link(sample, now)
        instant = sample.instant_signal if sample.instant_signal is not None else sample.signal
        self.raw.append((now, instant))
        while now - self.raw[0][0] >= MEAN_WINDOW - .04:
            self.raw.popleft()
        self.level = (fmean(v for _, v in self.raw)
                      if now - self.raw[0][0] >= MEAN_WINDOW - 1.1 and len(self.raw) >= 8 else None)
        self.samples.append((now, (instant, sample.average_signal, sample.beacon_signal)))
        while self.samples[0][0] < now - WINDOW - .05:
            self.samples.popleft()
        if now - self.samples[0][0] < WINDOW - 1.05:
            self.last_score = None
            return
        spreads = [spread([row[i] for _, row in self.samples]) for i in range(len(CHANNELS))]
        spreads.append(repeated_changes(self.samples))
        self.scores.append((now, spreads))
        while len(self.scores) > 1 and self.scores[1][0] <= now - .45:
            self.scores.popleft()
        if now - self.scores[0][0] < .45:
            return
        sustained = [min(values) if None not in values else None
                     for values in zip(*(row for _, row in self.scores))]
        if self.auto_threshold is None:
            value = sustained[self.auto_channel]
            if value is not None:
                self.baseline.append(value)
            if len(self.baseline) >= 12 and now - self.started >= 20:
                self.auto_threshold = max(2, quantile(self.baseline, .9) + .5)
                self.baseline.clear()

        supported = corroborated(self.samples, sustained)
        testing = self.test and not self.test.result
        if testing:
            self.test.trace.append([round(now - self.test.start, 4), instant, sample.average_signal, sample.beacon_signal])
            self.test.feed(now, sustained, self.level if sample.unit == 'dBm' else None, supported)
            if self.test.result:
                # Exclude the last prompted walk from subsequent live alerts.
                self.resume_after = now + WINDOW + 1
            if self.test.result == 'passed':
                self.model = self.test.candidate
                self.drop = DropDetector(*self.test.drop_profile) if self.test.drop_profile else None
                self.history.clear()
                self.events.clear()
                self.count = 0
                self.last_alert = None
            if self.test.result and self.drop:
                self.resume_after = now + MEAN_WINDOW
        channel, threshold = self.model or (self.auto_channel, self.auto_threshold)
        if self.drop:
            self.last_score, fire = (None, False)
            if self.level is not None and not testing and now >= self.resume_after:
                self.last_score, fire = self.drop.update(now, self.level)
            elif self.level is not None:
                self.last_score = 0
        else:
            self.last_score = sustained[channel]
            fire = threshold is not None and self.last_score is not None and self.last_score >= threshold
            if self.model and channel == 0:
                fire = fire and supported
        self.confirmed = bool(fire and not testing and now >= self.resume_after)
        self.history.append((now, self.last_score))
        if testing or now < self.resume_after:
            return
        if fire:
            if now >= self.active_until:
                self.count += 1
                self.last_alert = now
                self.events.appendleft((now, self.last_score))
            self.active_until = now + 3

    def state(self, now):
        ready = self.last is not None and now - self.last < 2 and self.last_score is not None
        channel, threshold = self.model or (self.auto_channel, self.auto_threshold)
        return {
            'ready': ready,
            'active': ready and now < self.active_until,
            'confirmed': ready and self.confirmed and now < self.active_until,
            'trained': self.model is not None or self.drop is not None,
            'channel': '8-second mean' if self.drop else LABELS[channel],
            'level': self.level if ready else None,
            'armed': self.drop.armed if self.drop else None,
            'quiet': self.drop.quiet if self.drop else None,
            'adjusted': bool(self.drop and self.drop.quiet != self.drop.reference),
            'score': self.last_score if ready else None,
            'threshold': self.drop.threshold if self.drop else threshold,
            'count': self.count,
            'last': None if self.last_alert is None else int(now - self.last_alert),
            'history': [(round(now - t, 2), score) for t, score in self.history if now - t <= 60],
            'events': [(int(now - t), score) for t, score in self.events],
            'test': self.test.state(now) if self.test else None,
        }


def replay_trial(path, link):
    """Re-evaluate a local recording. Never import live counts or a supplied verdict."""
    trial = json.loads(path.read_text())
    if not isinstance(trial, dict) or trial.get('link') != hashlib.sha256(link.encode()).hexdigest():
        raise ValueError('Room recording is for a different link.')
    rows = trial.get('samples')
    if not isinstance(rows, list) or not 64 <= len(rows) <= 1200:
        raise ValueError('Expected an 80-second room recording.')
    replay = RoomMonitor()
    replay.test = WalkTest(0)
    previous = None
    for row in rows:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError('Expected elapsed time and three signal readings.')
        now, raw, average, beacon = row
        if (not isinstance(now, (int, float)) or not 0 <= now <= TOTAL + 1.5
                or (previous is None and now > PREPARE)
                or (previous is not None and not 0 < now - previous < 1.8)
                or raw is None or any(v is not None and (not isinstance(v, (int, float))
                            or not -120 <= v < 0) for v in row[1:])):
            raise ValueError('Invalid time or signal in room recording.')
        previous = now
        replay.feed(Sample([raw], raw, 'dBm', link, 'local replay', 2,
                           instant_signal=raw, average_signal=average, beacon_signal=beacon), now)
    if replay.test.result != 'passed':
        raise ValueError('Recording did not pass the room test.')
    live = RoomMonitor()
    live.link = link
    live.test = replay.test
    live.test.replayed = True
    live.model = replay.model
    if replay.drop:
        live.drop = DropDetector(*live.test.drop_profile)
    return live
