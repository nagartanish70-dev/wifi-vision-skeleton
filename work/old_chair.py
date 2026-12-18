"""Seat-specific, local RSSI estimates from alternating nine-second holds."""
from collections import deque
from statistics import median
import hashlib

NAMES = ('Sitting', 'Standing')
SOURCES = ('Instant', 'Driver average', 'Beacon average')


def key_for(link):
    return hashlib.sha256(link.encode()).hexdigest()


def features(rows):
    if len(rows) < 5 or rows[-1][0]-rows[0][0] < 3.8:
        return [None]*3
    if any(not 0 < b[0]-a[0] < 1.25 for a,b in zip(rows,rows[1:])):
        return [None]*3
    result = []
    for col in range(1,4):
        vals = [row[col] for row in rows]
        if any(type(v) not in (int,float) or not -120 <= v < 0 for v in vals):
            result.append(None)
        else:
            result.append(median(vals))
    return result


def fit(blocks):
    def center(values):
        return median(values) if None not in values else None
    return tuple(tuple(center(v) for v in zip(*blocks[i::2])) for i in (0,1))


def estimate(model, values):
    votes = []
    for a,b,x in zip(*model,values):
        if None in (a,b,x) or abs(a-b) < 1:
            continue
        da,db = abs(a-x),abs(b-x)
        if min(da,db) <= 1 and abs(da-db) >= .5:
            votes.append(int(db < da))
    for label in (0,1):
        if votes.count(label) >= 2:
            return label
    return None


def train(rows):
    # Keep each sit/stand pair together so validation never shares its samples.
    blocks = [features([row for row in rows if i*9+4 <= row[0] < i*9+9]) for i in range(8)]
    checks = []
    for i in range(0,8,2):
        fold = fit(blocks[:i]+blocks[i+2:])
        checks.extend(estimate(fold,x) for x in blocks[i:i+2])
    model = fit(blocks)
    good = all(checks[i::2].count(i)>=2 and (1-i) not in checks[i::2] for i in (0,1))
    return (model if good else None), blocks, checks


class Chair:
    def __init__(self, record):
        self.link = record['link']
        self.model, self.blocks, self.checks = train(record['samples'])
        self.window = deque()
        self.reset()

    def reset(self):
        self.window.clear()
        self.guess = self.since = self.last = None
        self.value = None
        self.match = False

    def feed(self, sample, now):
        if self.last is not None and now-self.last >= 1.25:
            self.reset()
        if key_for(sample.key) != self.link:
            self.reset()
            return
        self.match = True
        self.last = now
        self.window.append([now,sample.instant_signal,sample.average_signal,sample.beacon_signal])
        while self.window[0][0] <= now-5:
            self.window.popleft()
        if self.model:
            values = features(list(self.window))
            self.value = values[0]
            guess = estimate(self.model,values)
            if self.guess != guess:
                self.guess, self.since = guess, now

    def state(self, now):
        valid = self.last is not None and now-self.last<1.25
        stable = valid and self.guess is not None and now-self.since>=.9
        return dict(trained=bool(self.model), ready=valid,
                    posture=NAMES[self.guess] if stable else 'Uncertain',
                    source='5-second medians' if self.model else None,
                    level=self.value if valid else None,
                    centers=self.model, uncertain=self.checks.count(None),
                    correct=sum(x==i%2 for i,x in enumerate(self.checks)),
                    checks=len(self.checks))
