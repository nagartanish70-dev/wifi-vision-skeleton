"""Experimental shape comparison using only fresh beacon transitions."""
LEGACY_METHOD = 'burst-shape-v1'
METHOD = 'burst-shape-v2'
TIMING_METHOD = 'beacon-timing-v1'
MAP_METHOD = 'shape-timing-v2'
# Avoid drawing an arrow from a shift of less than one nominal sample.
TIMING_MARGIN = .10


def timing_estimate(energy, rise):
    '''Weighted center of fresh beacon changes relative to the first rise.'''
    samples = [(t-rise, weight) for t, weight in energy if -4 < t-rise <= 4]
    weight = sum(w for _, w in samples)
    counts = [0]*4
    for dt, _ in samples:
        counts[0 if dt <= -2 else 1 if dt <= 0 else 2 if dt <= 2 else 3] += 1
    if min(counts) < 12 or not weight:
        return dict(method=TIMING_METHOD, guess='unclear', score=None, weak=True)
    score = round(sum(dt*w for dt, w in samples)/weight, 4)
    guess = 'up' if score < 0 else 'down' if score > 0 else 'unclear'
    return dict(method=TIMING_METHOD, guess=guess, score=score, weak=abs(score)<TIMING_MARGIN)


def map_decision(shape, timing, rates):
    other = timing['guess']
    if shape != 'unclear' and other != 'unclear' and shape != other:
        return 'unclear', 'conflict'
    if shape != 'unclear':
        return shape, 'both' if other == shape and not timing['weak'] else 'shape'
    if other != 'unclear' and not timing['weak']:
        # A one-sided burst shifts the weighted center even when all that
        # happened is the link went quiet. Require activity on both sides
        # of the anchor, using the shape estimator's 20% activity floor.
        if rates is None or min(rates[:2]) < 20:
            return 'unclear', 'one_sided'
        return other, 'timing'
    return 'unclear', 'weak' if other != 'unclear' else 'unclear'



def baseline_estimate(changes, rise):
    """Compare three four-second bins, aligned to the radio's first rise."""
    bins = [[], [], []]
    for t, changed in changes:
        dt = t-rise
        if -4 < dt <= 8:
            bins[0 if dt <= 0 else 1 if dt <= 4 else 2].append(changed)
    if min(map(len,bins)) < 24:
        return dict(guess='unclear', rates=None)
    early, middle, late = rates = [sum(xs)/len(xs) for xs in bins]
    guess = 'unclear'
    # A sustained, tapering peak vs. a later peak followed by a sharp fall.
    if early-middle >= .10 and middle >= .20 and middle-late >= .05:
        guess = 'up'
    elif early-middle <= .05 and middle-late >= .20:
        guess = 'down'
    return dict(guess=guess, rates=[round(r*100,1) for r in rates])


def estimate(changes, rise):
    """Check that the peak and the final slowdown have enough local support."""
    changes = list(changes)
    result = baseline_estimate(changes, rise)
    halves = [[] for _ in range(6)]
    for t, changed in changes:
        dt = t-rise
        if -4 < dt <= 8:
            for half, limit in zip(halves, (-2, 0, 2, 4, 6, 8)):
                if dt <= limit:
                    half.append(changed)
                    break
    if min(map(len, halves)) < 12:
        return dict(guess='unclear', rates=None)
    def rate(xs):
        return sum(xs)/len(xs)
    early, middle, late = [rate(halves[i]+halves[i+1]) for i in (0, 2, 4)]
    if result['guess'] == 'down' and rate(halves[-1]) > .15:
        # The last two seconds are still active. The apparent fall may be brief.
        result['guess'] = 'unclear'
    elif (result['guess'] == 'unclear'
          and min(rate(halves[0]), rate(halves[1])) >= .40
          and early >= .50 and middle >= .20 and early-max(middle, late) >= .15):
        # Allow a small rebound after a strong, sustained early peak.
        result['guess'] = 'up'
    return result


class DirectionTrial:
    """Independent of guided test state. Reset alongside the passage detector."""
    def __init__(self):
        self.anchor = self.pending = self.result = self.at = None
        self.decided = False

    def track(self, t, burst):
        self.decided = False
        if burst.rising and self.anchor is None:
            self.anchor = t
        if burst.matched:
            # Sustained ramps can confirm directly from a gradual warning.
            self.pending = self.anchor if self.anchor is not None else burst.confirmed_rise
            self.result = self.at = None
        if not burst.rising:
            self.anchor = None
        if self.pending is None or burst.fresh != t or t-self.pending < 8:
            return
        self.result = estimate(burst.changes, self.pending)
        timing = timing_estimate(burst.energy, self.pending)
        arrow, source = map_decision(self.result['guess'], timing, self.result['rates'])
        self.result.update(timing=timing, map_guess=arrow, map_source=source, map_method=MAP_METHOD)
        self.at = t
        self.pending = None
        self.decided = True

    def state(self, t, fresh):
        live = fresh and self.at is not None and 0 <= t-self.at < 6
        return dict(checking=fresh and self.pending is not None,
                    current=self.result if live else None)


def recorded_trial(data):
    from passage import Passage
    m=Passage()
    gaps=iter(data.get('gaps',[]))
    gap=next(gaps,None)
    results=[]
    for (t,_,_,beacon),(_,counter) in zip(data['rows'],data['counters'],strict=True):
        if t>data.get('end',float('inf')):
            break
        while gap and gap[0]<=t:
            m.reset()
            gap=next(gaps,None)
        m.observe(t,beacon,counter)
        if m.trial.decided and m.burst_start>=data['cue']:
            results.append(dict(m.trial.result, seconds=round(t-data['cue'],2),
                                burst=round(m.last_hit-data['cue'],2)))
    return results
