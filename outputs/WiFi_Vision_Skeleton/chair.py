"""Seat-specific, local RSSI estimates from alternating nine-second holds."""
from collections import deque
from statistics import median, pstdev, fmean
from math import dist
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


def variability(rows):
    if features(rows)[1] is None:
        return None
    return pstdev(row[2] for row in rows)


def boundary(levels):
    if None in levels:
        return None
    low, high = median(levels[::2]), median(levels[1::2])
    if high-low < .35:
        return None
    return (low + high)/2


def classify_change(cut, value):
    # A constant driver average occurred in both labelled classes.
    if cut is None or value is None or not 0 < value <= 3 or abs(value-cut)<.10:
        return None
    return int(value>cut)


def train_change(rows):
    levels=[variability([r for r in rows if 9*i+4 <= r[0] < 9*i+9]) for i in range(8)]
    checks=[]
    for i in range(0,8,2):
        cut=boundary(levels[:i]+levels[i+2:])
        checks.extend(classify_change(cut,v) for v in levels[i:i+2])
    if any(checks[i::2].count(i)<2 or (1-i) in checks[i::2] for i in (0,1)):
        return None,checks
    return boundary(levels),checks


def signature(rows):
    if None in features(rows):
        return None
    raw,avg,beacon=zip(*(r[1:] for r in rows))
    def difference(x,y):
        return fmean(abs(a-b) for a,b in zip(x,y))
    return (pstdev(raw),pstdev(avg),pstdev(beacon),fmean(avg)-fmean(beacon),
            difference(avg,beacon),difference(raw,avg),difference(raw,beacon))


def examples(records,link):
    out=[]
    for record in records:
        if record.get('link')!=link:
            raise ValueError('Chair examples must use the same link.')
        for phase in range(8):
            x=signature([r for r in record['samples'] if phase*9+4<=r[0]<phase*9+9])
            if x is None:
                raise ValueError('Incomplete chair example.')
            out.append((x,phase%2))
    return out


def combined(x, training, baseline):
    """Use a local vote for low-variation holds, excluding flat readings."""
    if x is None:
        return baseline, 'warming up'
    if max(x[:3]) < .1:
        return None, 'flat signal'
    if x[1] > 3:
        return None, 'large change'
    if baseline==1:
        return 1, 'variation'
    near=sorted((dist(x,v),label) for v,label in training)
    if near[0][0]>.9:
        return baseline, 'variation'
    # Include ties, avoiding any preference for the lower label.
    radius=near[min(2,len(near)-1)][0]
    weights=[0.,0.]
    for distance,label in near:
        if distance>radius:
            break
        weights[label]+=1/(.25+distance)
    fraction=weights[1]/sum(weights)
    if abs(fraction-.5)<.07:
        return None, 'mixed evidence'
    return int(fraction>.5), 'matched examples'


class Chair:
    def __init__(self, record, extra=()):
        self.link = record['link']
        self.model, self.blocks, self.checks = train(record['samples'])
        self.cut, checks = train_change(record['samples'])
        if self.cut is not None:
            self.checks = checks
        self.training = examples([record,*extra],self.link) if extra and self.cut is not None else []
        self.window = deque()
        self.snapshots = deque(maxlen=1600)
        self.reset()

    def reset(self):
        self.window.clear()
        self.snapshots.clear()
        self.change = None
        self.fast_guess = self.fast_time = None
        self.seconds = 5
        self.guess = self.since = self.last = None
        self.baseline = None
        self.shadow = None
        self.pattern = None
        self.pending = self.pending_since = None
        self.last_support = None
        self.value = None
        self.match = False

    def feed(self, sample, now, pattern=None):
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
        if self.model or self.cut is not None:
            values = features(list(self.window))
            self.value = values[0]
            self.change = variability(list(self.window))
            guess = (classify_change(self.cut,self.change) if self.cut is not None
                     else estimate(self.model,values))
            self.seconds = 5
            # Retain the five-second history and threshold. Prefer a shorter
            # view only when two estimates half a second apart agree.
            if self.cut is not None:
                recent = [row for row in self.window if row[0] > now-3]
                avg = [row[2] for row in recent]
                valid = (len(avg)>=6 and recent[-1][0]-recent[0][0]>=2.35
                         and all(type(v) in (int,float) and -120<=v<0 for v in avg)
                         and all(b[0]-a[0]<.8 for a,b in zip(recent,recent[1:])))
                short = pstdev(avg) if valid else None
                quick = classify_change(self.cut,short)
                if quick is None or quick != self.fast_guess:
                    self.fast_time = now
                elif now-self.fast_time >= .45 and (self.change is None or self.change <= 3):
                    guess, self.change, self.seconds = quick, short, 3
                self.fast_guess = quick
            self.baseline = guess
            if self.training:
                # The combined classifier lost the comparison on fresh data.
                # Keep it for evaluation without driving the pose or test score.
                self.shadow,_ = combined(signature(list(self.window)),self.training,guess)
            if self.cut is not None and (self.change is None or not 0 < self.change <= 3):
                # No usable evidence. Never keep a previous confident label.
                self.pending = self.pending_since = self.last_support = None
                self.guess = self.since = None
            else:
                self.update_guess(guess, now)

        self.pattern = pattern
        current = self.state(now)
        self.snapshots.append((current['sample'], current['posture'], list(self.window)))

    def update_guess(self, guess, now):
        # Suppress a one-poll change, but bound the lifetime of a stale label
        # even when the pending candidate keeps changing.
        if self.cut is not None and self.since is not None and guess != self.guess:
            if self.pending_since is None or self.pending != guess:
                self.pending, self.pending_since = guess, now
            if now-self.pending_since < .45:
                if self.last_support is not None and now-self.last_support >= .9:
                    self.guess, self.since = None, now
                    self.last_support = None
                return
        self.pending = self.pending_since = None
        self.last_support = now
        if self.guess != guess:
            self.guess, self.since = guess, now

    def report(self, stamps):
        if not isinstance(stamps,list) or len(stamps)!=8 or any(type(t)!=int for t in stamps):
            raise ValueError('Expected eight completed holds.')
        if any(b-a < 7500 for a,b in zip(stamps,stamps[1:])):
            raise ValueError('Incomplete holds. Repeat the silent test.')
        snapshots = {t:(label,window) for t,label,window in self.snapshots}
        if any(t not in snapshots for t in stamps):
            raise ValueError('Test expired or link changed. Please repeat.')
        answers=[snapshots[t][0] for t in stamps]
        # Preserve the full sequence and actual times as well as the legacy
        # five-second feature blocks. Smoothing depends on earlier decisions.
        history=[]
        for moment,label,rows in self.snapshots:
            if stamps[0]-14000 < moment <= stamps[-1] and rows:
                history.append([moment-stamps[0],*rows[-1][1:],label])
        samples=[]
        for i,t in enumerate(stamps):
            window=snapshots[t][1]
            for row in window:
                samples.append([round(9*i+8.99+(row[0]-window[-1][0]),4),*row[1:]])
        return dict(link=self.link, answers=answers, samples=samples,
                    timeline_ms=history, hold_ends_ms=[t-stamps[0] for t in stamps],
                    method='pattern' if self.pattern else 'variation',threshold=self.cut, correct=sum(v==NAMES[i%2] for i,v in enumerate(answers)),
                    uncertain=answers.count('Uncertain'))

    def display_state(self, now, monitor):
        """Refresh the avatar independently of the scored half-second snapshots."""
        data=self.state(now)
        if monitor is not None and data['ready'] and self.match:
            data['posture'],data['pattern']=monitor.guess(now)
            data['pattern_age_ms']=round(1000*(now-monitor.rows[-1][0])) if monitor.rows else None
        return data

    def state(self, now):
        valid = self.last is not None and now-self.last<1.25
        stable = valid and self.guess is not None and (self.cut is not None or now-self.since>=.9)
        legacy = NAMES[self.guess] if stable else 'Uncertain'
        current = self.pattern[0] if self.pattern and valid else legacy
        return dict(trained=bool(self.model) or self.cut is not None, ready=valid,
                    baseline=NAMES[self.baseline] if valid and self.baseline is not None else 'Uncertain',
                    reason=('flat' if valid and self.cut is not None and self.change==0 else
                            'checking' if valid and self.pending_since is not None else None),
                    experimental=NAMES[self.shadow] if valid and self.shadow is not None else 'Uncertain',
                    examples=len(self.training),
                    sample=round(self.last*1000) if valid else None,
                    change=self.change if valid else None, cutoff=self.cut,
                    posture=current, previous=legacy,
                    pattern=self.pattern[1] if valid and self.pattern else None,
                    seconds=4 if self.pattern else self.seconds, source='4-second pattern' if self.pattern else f'{self.seconds}-second variation' if self.cut is not None else '5-second medians' if self.model else None,
                    level=self.value if valid else None,
                    centers=self.model, evaluation="training-fold checks only", uncertain=self.checks.count(None),
                    correct=sum(x==i%2 for i,x in enumerate(self.checks)),
                    checks=len(self.checks))
