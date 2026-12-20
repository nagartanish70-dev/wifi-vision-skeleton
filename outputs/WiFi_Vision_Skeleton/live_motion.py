"""Short, independent Wi-Fi activity preview. Never emits passage events."""
from collections import deque
from math import isfinite


class LiveMotion:
    def __init__(self):
        self.samples = deque(maxlen=64)
        self.reset()

    def reset(self):
        self.samples.clear()
        self.counter = self.last = self.last_change = self.rate = None
        self.active = False

    def observe(self, t, values, counter):
        if counter is None or any(v is None or not isfinite(v) for v in values):
            self.reset()
            return
        if self.last is not None and (not 0 <= t-self.last < .65 or counter < self.counter):
            self.reset()
        if counter == self.counter or t == self.last:
            return
        self.counter, self.last = counter, t
        q = self.samples
        if q and values[2] != q[-1][3]:
            self.last_change = t
        q.append((t, *values[:3]))
        while t-q[0][0] > 1.6:
            q.popleft()
        if len(q) < 9 or t-q[0][0] < .8:
            self.active = False
            self.rate = None
            return
        _, instant, driver, beacon = zip(*q)
        changes = sum(a != b for a,b in zip(beacon, beacon[1:]))
        self.rate = round(100*changes/(len(q)-1))
        def span(seq):
            return max(seq)-min(seq)
        # Require repeated changes and independent support. Release quickly
        # when the beacon settles, even if the rolling span is still high.
        strong = (changes >= 4 and self.rate >= 25 and span(beacon) >= 3
                  and (span(driver) >= 2 or span(instant) >= 7)
                  and (span(beacon) >= 4 or (span(driver) >= 3 and span(instant) >= 6)))
        mixed = changes >= 3 and span(driver) >= 6 and span(instant) >= 7
        self.active = (self.last_change is not None and t-self.last_change < .6
                       and (strong or mixed or (self.active and changes >= 3 and span(beacon) >= 2)))

    def state(self, t):
        fresh = self.last is not None and 0 <= t-self.last < .65
        return dict(active=fresh and self.active, rate=self.rate if fresh else None)
