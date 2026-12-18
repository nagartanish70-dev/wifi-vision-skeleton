"""Experimental shape comparison using only fresh beacon transitions."""
METHOD = 'burst-shape-v1'


def estimate(changes, rise):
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
            self.pending = self.anchor
            self.result = self.at = None
        if not burst.rising:
            self.anchor = None
        if self.pending is None or burst.fresh != t or t-self.pending < 8:
            return
        self.result = estimate(burst.changes, self.pending)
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
