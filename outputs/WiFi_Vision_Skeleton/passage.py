"""Experimental activity indicator. No direction or occupancy inference."""
from collections import deque
from math import isfinite
from direction_trial import DirectionTrial
from short_motion import ShortMotion


class Passage:
    method = 'beacon-burst-v11'
    logged_methods = (method, 'beacon-burst-v10', 'beacon-burst-v9', 'beacon-burst-v8', 'beacon-burst-v7', 'beacon-burst-v6', 'beacon-burst-v5', 'beacon-burst-v4', 'beacon-burst-v3', 'beacon-burst-v2')
    # The seated PC and door checks reached 20% and 14% on this link.
    # Require an excursion as well, since adjacent dBm levels can flicker.
    room_ceiling = 20
    min_span_db = 3
    normal_window = 8
    extended_window = 16
    normal_cooldown = 25
    return_cooldown = 16
    gradual_method = 'gradual-rise-v1'
    resumed_method = 'resumed-activity-v1'

    def __init__(self):
        self.short = ShortMotion()
        self.count = 0
        self.last_hit = None
        self.events = deque(maxlen=5)
        self.reset()

    def reset(self):
        # Keep historical totals, never carry evidence across an outage.
        self.short.reset()
        self.trial = DirectionTrial()
        self.early_at = self.early_until = self.rise_at = None
        self.gradual_at = self.gradual_event = self.ramp_at = None
        self.resume_hit=self.resume_short=self.resumed_at=self.resume_event=None
        self.return_pending=False
        self.return_hit=False
        self.return_lull=self.long_rise=None
        self.rearmed_at = None
        self.quiet_at = None
        self.late_hit = False
        self.history = deque(maxlen=125)
        self.changes = deque()
        self.levels = deque()
        self.energy = deque()
        self.candidates = deque()
        self.counter = self.beacon = self.fresh = None
        self.matched = self.ready = self.rising = self.highlight = False
        self.supported = False
        self.rate = None

    @staticmethod
    def burst(a, b, c, d):
        quiet = (a+b)/2
        peak = (c+d)/2
        return quiet <= .12 and peak >= .35 and min(c,d) >= .25 and peak-quiet >= .20

    def observe(self, t, beacon, counter):
        self.gradual_event=None
        self._sample(t,beacon,counter)
        self.short.observe(t,beacon,counter)
        self.trial.track(t,self)
        self._check_resumed(t)

    def cooling(self, t):
        if self.last_hit is None:
            return False
        if self.rearmed_at is not None and t>=self.rearmed_at:
            return False
        age = t - self.last_hit
        # Delayed confirmation consumes part of the interval between two
        # walks. Rearm earlier only after seeing a quiet four-second window.
        if self.late_hit and self.quiet_at is not None and age >= self.return_cooldown:
            return False
        return 0 <= age <= self.normal_cooldown

    def _check_resumed(self,t):
        """One advisory per burst during cooldown. No direction or count change."""
        self.resume_event=None
        if self.matched:
            self.resume_hit=t
            self.resume_short=self.resumed_at=None
            return
        if (self.resume_hit is None or self.resumed_at is not None or
                self.fresh!=t or not self.ready or not self.cooling(t)):
            return
        if self.short.triggered:
            self.resume_short=t
        if (t-self.resume_hit<4 or self.resume_short is None or t-self.resume_short>4):
            return
        # Require a lull, then two consecutive active two-second intervals.
        counts=[0]*3
        changes=[0]*3
        for at,changed in reversed(self.changes):
            if t-at>=6:break
            i=int((t-at)//2)
            counts[i]+=1
            changes[i]+=changed
        if min(counts)<12:return
        now,prior,lull=[n/k for n,k in zip(changes,counts)]
        if self.supported and lull<=.12 and min(now,prior)>=.25 and (prior+now)/2>=.40:
            self.resumed_at=t
            # Only consider a separate burst if the entire lull and both
            # active intervals occurred after the previous confirmation.
            levels=[v for at,v in self.levels if t-at<4]
            self.return_pending=(not self.return_hit and t-self.resume_hit>=6
                                 and max(levels)-min(levels)>=5)
            self.resume_event=dict(method=self.resumed_method,after_seconds=round(t-self.resume_hit,2),
                                   rates=[round(100*x) for x in (lull,prior,now)])

    def _long_return(self,t):
        """Require a post-hit lull, sustained activity, then a distinct fall."""
        if self.return_hit or self.resume_hit is None or t-self.resume_hit<2:
            return
        bins=[[] for _ in range(7)]
        for when,changed in reversed(self.changes):
            if t-when>=14 or when<=self.resume_hit:
                break
            bins[int((t-when)//2)].append(changed)
        if len(bins[0])<12:
            return
        recent=sum(bins[0])/len(bins[0])
        if self.long_rise is not None:
            at,peak=self.long_rise
            if not (2<=t-at<=12 and recent<=.15 and self.supported):
                return
            if min(map(len,bins[1:6]))<12:
                return
            # A shorter return needs a distinct late surge above the
            # preceding eight seconds. Steady flicker must wait for 12s.
            last,*prior=[sum(b)/len(b) for b in bins[1:6]]
            sustained=(t-at>=6 and len(bins[6])>=12 and sum(bins[6])/len(bins[6])>=.25)
            surge=(last>=.50 and last-sum(prior)/4>=.20)
            if min(last,*prior)>=.25 and (sustained or surge):
                self.rise_at=at
                self._confirm(t,at-8,peak,recent,False)
                self.return_hit=True
            return
        if recent<=.10:
            self.return_lull=t
        if (self.return_lull is None or not 8<=t-self.return_lull<=12
                or self.resume_short is None or self.resume_short<=self.return_lull
                or min(map(len,bins[:4]))<12):
            return
        rates=[sum(b)/len(b) for b in bins[:4]]
        levels=[v for _,v in self.levels]
        if min(rates)>=.25 and sum(rates)/4>=.40 and max(levels)-min(levels)>=5:
            self.long_rise=(t,sum(rates)/4)

    def _check_return(self,t):
        # Score once, after four additional seconds of independent samples.
        at=self.resumed_at
        if not self.return_pending or at is None or t-at<4:
            return
        self.return_pending=False
        if t-at>=4.65 or not self.supported:
            return
        bins=[[],[]]
        for when,changed in reversed(self.changes):
            if when<=at:
                break
            if when-at<=4:
                bins[int(when-at>2)].append(changed)
        if min(map(len,bins))<12:
            return
        peak,settled=[sum(b)/len(b) for b in bins]
        if peak>=.35 and settled<=.25 and peak-settled>=.15:
            self.rise_at=at
            self._confirm(t,at-4,peak,settled,False)
            self.return_hit=True

    def _sustained_ramp(self, t):
        # At a gradual rise, require activity throughout the preceding
        # twelve seconds. Reject clustered changes with quiet gaps.
        samples = [0]*6
        changes = [0]*6
        for at, changed in reversed(self.changes):
            if t-at >= 12:
                break
            slot = int((t-at)//2)
            samples[slot] += 1
            changes[slot] += changed
        return all(n >= 12 and k/n >= .15 for n,k in zip(samples,changes))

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
        self.levels.append((t, beacon))
        while t-self.levels[0][0] >= 8:
            self.levels.popleft()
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
        recent_n = recent_changes = 0
        for at, changed in q:
            if t-at < 2:
                recent_n += 1
                recent_changes += changed
            i = 4-int((t-at)//4)
            counts[i] += 1
            changes[i] += changed
        a,b,c,d,e = [n/max(k,1) for n,k in zip(changes,counts)]
        span = t-q[0][0]
        self.rate = (round(100*sum(changes[-2:])/sum(counts[-2:]))
                     if min(counts[-2:]) >= 24 and span >= 7.6 else None)
        self.ready = min(counts) >= 24 and span >= 19.6
        levels = [value for _, value in self.levels]
        self.supported = (self.rate is not None and self.rate > self.room_ceiling
                          and max(levels)-min(levels) >= self.min_span_db)
        # Two full quiet bins after the last alert establish an independent
        # baseline. Never reuse samples from the previous burst or an outage.
        if (self.ready and self.resume_hit is not None and self.cooling(t)
                and self.resumed_at is None and self.resume_short is None
                and t-self.resume_hit>=8 and max(d,e)<=.12):
            self.rearmed_at=t
            self.return_pending=False
            self.return_lull=self.long_rise=None
        cooling = self.cooling(t)
        if not self.history or t-self.history[-1][0] >= .5:
            self.history.append((t,self.rate))
        # A provisional cue only. Never increment the passage count here.
        older_n = counts[4]-recent_n
        if (self.supported and not cooling and not self.rising and span>=11.6 and min(counts[2:4])>=24
                and min(older_n,recent_n)>=12 and (c+d)/2<=.12 and e>=.40
                and recent_changes/recent_n>=.25 and (changes[4]-recent_changes)/older_n>=.25):
            if self.early_until is None or t>self.early_until:
                self.early_at = t
            self.early_until = t+3
        if self.early_until is not None and t>self.early_until and not self.rising:
            self.early_at = self.early_until = None
        if cooling and t-self.last_hit>=6 and self.highlight and self.quiet_at is None and counts[4]>=24 and e<=.12:
            self.quiet_at = t
        while self.candidates and t-self.candidates[0][0] > self.extended_window:
            self.candidates.popleft()
        if self.supported and not cooling and min(counts[1:]) >= 24 and span >= 15.6 and self.burst(b,c,d,e):
            self.candidates.append((t,(d+e)/2))
        # If the transition was gradual, require another four seconds of
        # elevated readings before starting a separate slowdown check.
        if (not cooling and self.ready and self.supported and not self.candidates
                and self.gradual_at is not None and 4 <= t-self.gradual_at <= 8
                and min(d,e)>=.25 and (d+e)/2>=.35):
            self.candidates.append((t,(d+e)/2))
        # A later crest may strengthen the original candidate. Keep its
        # timestamp fixed so continuous movement cannot extend it forever.
        if self.supported and self.candidates and self.ready:
            at, peak = self.candidates[-1]
            if t-at > self.normal_window and min(d,e) >= .25 and (d+e)/2 > peak:
                self.candidates[-1] = (at, (d+e)/2)
        self.rising = bool(self.candidates)
        if self.rising and self.rise_at is None:
            self.rise_at = t
        if not self.rising:
            self.rise_at = None
        # Provisional only. Allow a four-second transition between the earlier
        # quiet period and the elevated readings. A rise alone cannot count.
        if self.gradual_at is not None and t-self.gradual_at>8:
            self.gradual_at=None
        if self.rising or cooling or not self.ready:
            self.gradual_at=None
        elif self.supported and self.gradual_at is None and .10<=c<=.35 and self.burst(a,b,d,e):
            self.gradual_at=t
            self.gradual_event=dict(method=self.gradual_method,quiet_rate=round((a+b)/2,4),
                                    transition_rate=round(c,4),peak_rate=round((d+e)/2,4))
            if c >= .20 and max(levels)-min(levels) >= 4 and self._sustained_ramp(t):
                self.ramp_at = t
        # Keep the original ramp time when a prolonged rise becomes a
        # normal candidate. A gap, cooldown or expiry still disarms it.
        if self.ramp_at is not None and (cooling or not self.ready or t-self.ramp_at > 8):
            self.ramp_at = None
        if cooling and self.ready:
            self._check_return(t)
            if not self.matched:self._long_return(t)
        if not self.ready or cooling:
            return
        # A sustained ramp already includes twelve seconds of evidence.
        # Compare adjacent two-second bins only after a full new bin arrives.
        if (self.ramp_at is not None and self.gradual_at is not None and 2 <= t-self.ramp_at < 4
                and min(older_n,recent_n) >= 12):
            prior = (changes[4]-recent_changes)/older_n
            now = recent_changes/recent_n
            if prior >= .40 and now <= .30:
                self.rise_at = self.ramp_at
                self._confirm(t, self.ramp_at-12, prior, now, False)
                return
        # A long ramp can build to a second, much stronger peak. Require
        # two full high-activity seconds and a sharp drop in the next one.
        if (self.ramp_at is not None and self.rising and t-self.ramp_at >= 4
                and self.rate >= 45 and max(levels)-min(levels) >= 5):
            bins=[[],[],[]]
            for at, changed in reversed(self.changes):
                if t-at >= 3:
                    break
                bins[int(t-at)].append(changed)
            if min(map(len,bins)) >= 8:
                now,prior,older=[sum(x)/len(x) for x in bins]
                if min(prior,older) >= .60 and now <= .30:
                    self._confirm(t, self.ramp_at-12, (prior+older)/2, now, False)
                    return
        # Keep the original slowdown test. Late confirmations additionally
        # need a strong peak and a clear drop in the latest four seconds.
        for at, peak in self.candidates:
            if t-at < 4 or e > .8*peak:
                continue
            late = t-at > self.normal_window
            if late and (peak < .45 or e > .20):
                continue
            self._confirm(t, at-8, peak, e, late)
            break

    def _confirm(self, t, start, peak, settled, late):
        self.late_hit = late
        self.burst_start = start
        self.peak = peak
        self.settled = settled
        self.matched = self.highlight = True
        self.rising = False
        self.last_hit = t
        self.count += 1
        self.return_pending=False
        self.return_hit=False
        self.return_lull=self.long_rise=None
        self.rearmed_at = None
        self.quiet_at = None
        self.events.appendleft((t,round(peak*100)))
        self.early_lead = round(t-self.early_at,1) if self.early_at is not None else None
        self.confirmed_rise = self.rise_at
        self.rise_lead = round(t-self.rise_at,1)
        self.early_at = self.early_until = self.rise_at = None
        self.gradual_at = self.ramp_at = None
        self.candidates.clear()

    def gradual_after(self, cue):
        return self.gradual_at is not None and self.gradual_at-12>=cue

    def rising_after(self, cue):
        # Qualify the start of the active interval, not its quiet baseline.
        return self.rising and self.candidates[-1][0]-8 >= cue

    def after(self, cue):
        return self.matched and self.burst_start >= cue

    def state(self, t):
        fresh = self.fresh is not None and 0 <= t-self.fresh < .65
        age = int(t-self.last_hit) if self.last_hit is not None else None
        return dict(short=self.short.state(t),trial=self.trial.state(t,fresh),method=self.method, count=self.count, age=age,
                    cooling=self.cooling(t),room_ceiling=self.room_ceiling,min_span_db=self.min_span_db,
                    supported=fresh and self.supported,
                    resumed=bool(fresh and self.resumed_at is not None and 0<=t-self.resumed_at<6),
                    gradual=bool(fresh and self.gradual_at is not None and 0<=t-self.gradual_at<=8),
                    early=bool(fresh and self.early_until is not None and t<=self.early_until),
                    quiet=bool(fresh and self.quiet_at is not None and t-self.quiet_at<6),
                    events=[[int(t-at),peak] for at,peak in self.events],
                    history=[[round(t-at,1),rate] for at,rate in self.history if 0<=t-at<=60],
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
