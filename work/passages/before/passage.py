"""Experimental activity indicator. No direction or occupancy inference."""
from collections import deque
from math import isfinite
from direction_trial import DirectionTrial


class Passage:
    method = 'beacon-burst-v2'

    def __init__(self):
        self.count = 0
        self.last_hit = None
        self.reset()

    def reset(self):
        # Keep historical totals, never carry evidence across an outage.
        self.trial = DirectionTrial()
        self.changes = deque()
        self.energy = deque()
        self.candidates = deque()
        self.counter = self.beacon = self.fresh = None
        self.matched = self.ready = self.rising = self.highlight = False
        self.rate = None

    @staticmethod
    def burst(a, b, c, d):
        quiet = (a+b)/2
        peak = (c+d)/2
        return quiet <= .12 and peak >= .35 and min(c,d) >= .25 and peak-quiet >= .20

    def observe(self, t, beacon, counter):
        self._sample(t,beacon,counter)
        self.trial.track(t,self)

    def _sample(self, t, beacon, counter):
        self.matched = False
        if counter is None or beacon is None or not isfinite(beacon):
            self.reset()
            return
        if self.fresh is not None and (t <= self.fresh or t-self.fresh >= .65 or counter < self.counter):
            self.reset()
        if self.counter is None:
            self.counter = counter
            return
        if counter == self.counter:
            return
        self.counter = counter
        self.fresh = t
        previous, self.beacon = self.beacon, beacon
        if previous is None:
            return
        # Each observed counter increase provides at most one comparison.
        q = self.changes
        q.append((t, int(beacon != previous)))
        self.energy.append((t, (beacon-previous)**2))
        while q and t-q[0][0] >= 20:
            q.popleft()
            self.energy.popleft()
        counts = [0]*5
        changes = [0]*5
        for at, changed in q:
            i = 4-int((t-at)//4)
            counts[i] += 1
            changes[i] += changed
        _,b,c,d,e = [n/max(k,1) for n,k in zip(changes,counts)]
        span = t-q[0][0]
        self.rate = (round(100*sum(changes[-2:])/sum(counts[-2:]))
                     if min(counts[-2:]) >= 24 and span >= 7.6 else None)
        self.ready = min(counts) >= 24 and span >= 19.6
        cooling = self.last_hit is not None and 0 <= t-self.last_hit <= 25
        while self.candidates and t-self.candidates[0][0] > 8:
            self.candidates.popleft()
        if not cooling and min(counts[1:]) >= 24 and span >= 15.6 and self.burst(b,c,d,e):
            self.candidates.append((t,(d+e)/2))
        self.rising = bool(self.candidates)
        if not self.ready or cooling:
            return
        # Look for a calmer four-second window within eight seconds of a peak.
        for at, peak in self.candidates:
            if t-at < 4 or e > .8*peak:
                continue
            self.burst_start = at-8
            self.peak = peak
            self.settled = e
            self.matched = self.highlight = True
            self.rising = False
            self.last_hit = t
            self.count += 1
            break
        if self.matched:
            self.candidates.clear()

    def rising_after(self, cue):
        # Qualify the start of the active interval, not its quiet baseline.
        return self.rising and self.candidates[-1][0]-8 >= cue

    def after(self, cue):
        return self.matched and self.burst_start >= cue

    def state(self, t):
        fresh = self.fresh is not None and 0 <= t-self.fresh < .65
        age = int(t-self.last_hit) if self.last_hit is not None else None
        return dict(trial=self.trial.state(t,fresh),method=self.method, count=self.count, age=age,
                    ready=fresh and self.ready, rate=self.rate if fresh else None,
                    rising=fresh and self.rising, active=bool(
                        fresh and self.highlight and age is not None and 0 <= age < 6))


def replay(rows, breaks=()):
    """Yield decision times without giving the detector any test labels."""
    model = Passage()
    gaps = iter(sorted(breaks))
    gap = next(gaps, None)
    for t, _, _, beacon, _, counter in rows:
        while gap is not None and gap <= t:
            model.reset()
            gap = next(gaps, None)
        model.observe(t, beacon, counter)
        if model.matched:
            yield t, model.burst_start


def recorded_hits(data):
    rows = ((*r,*c) for r,c in zip(data['rows'],data['counters'],strict=True))
    return [round(t-data['cue'],2) for t, start in replay(rows, (gap[0] for gap in data.get('gaps',[])))
            if start >= data['cue'] and t <= data.get('end',float('inf'))]


def recorded_rise(data):
    """Recover the first qualifying provisional cue in earlier recordings."""
    detector = Passage()
    gaps = iter(data.get('gaps', []))
    gap = next(gaps, None)
    for (t, _, _, beacon), (_, counter) in zip(data['rows'], data['counters'], strict=True):
        if t > data.get('end',float('inf')):
            break
        while gap and gap[0] <= t:
            detector.reset()
            gap = next(gaps, None)
        detector.observe(t, beacon, counter)
        if detector.rising_after(data['cue']):
            return round(t-data['cue'], 2)
    return None
