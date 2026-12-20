"""Short, uncounted route warnings from fresh samples on the staircase link."""
from collections import deque
from math import isfinite
from walk_signal import WalkSignal,load_weights
from statistics import fmean


def span(values):
    return max(values)-min(values)


class RouteCue:
    """Require several readings in agreement. This does not estimate position."""
    def __init__(self,link=None):
        self.learned=WalkSignal(load_weights(link))
        self.reset()

    def reset(self):
        self.learned.reset()
        self.window=deque()
        self.counter=self.fresh=self.since=self.kind=self.last_support=None
        self.blocked_until=self.pending=self.last_strong=self.last_flat=None


    @staticmethod
    def fast_onset(t, recent):
        """Two busy seconds with multiple large beacon changes and RSSI spread."""
        window=[row for row in recent if t-row[0]<2]
        if len(window)<14 or t-window[0][0]<1.8:
            return False
        _,instant,driver,beacon=zip(*window)
        if span(beacon)<4 or span(instant)<10 or span(driver)<3:
            return False
        deltas=[abs(b-a) for a,b in zip(beacon,beacon[1:])]
        if sum(v>=2 for v in deltas)<2 or sum(v>0 for v in deltas)<.40*len(deltas):
            return False
        halves=[[],[]]
        for (at,*_),change in zip(window[1:],deltas):
            halves[int(t-at)].append(change>0)
        return all(len(part)>=6 and sum(part)>=.2*len(part) for part in halves)

    def observe(self,t,values,counter,hit=False,warning=False,passage=None):
        self._observe(t,values,counter,hit,warning)
        if self.fresh==t:
            self.learned.observe(t,self.window,passage,warning or self.kind)

    def _observe(self,t,values,counter,hit,warning):
        if counter is None or any(v is None or not isfinite(v) for v in values):
            self.reset()
            return
        if self.fresh is not None and (t<=self.fresh or t-self.fresh>=.65 or counter<self.counter):
            self.reset()
        if counter==self.counter:
            return
        self.fresh=t
        self.counter=counter
        if hit:
            self.blocked_until=t+6
            self.last_strong=self.last_flat=None
            self.since=self.kind=self.last_support=self.pending=None
        q=self.window
        q.append((t,*values))
        while t-q[0][0]>=9:
            q.popleft()
        if t-q[0][0]<8.6 or (self.blocked_until is not None and t<self.blocked_until+3):
            return
        recent=[row for row in q if t-row[0]<3]
        earlier=list(q)[:len(q)-len(recent)]
        if len(recent)<18 or len(earlier)<36:
            self.since=self.kind=self.last_support=self.pending=None
            return
        _,instant,driver,beacon=zip(*recent)
        _,old_i,old_d,old_b=zip(*earlier)
        # When beacons are flat, look for a sustained shift in BOTH RSSI
        # channels relative to the preceding six seconds and the beacon.
        flat=(span(beacon)==0 and span(old_b)==0 and old_b[-1]==beacon[0]
              and fmean(driver)-max(fmean(old_d),beacon[0])>=2
              and fmean(instant)-fmean(old_i)>=.5 and span(instant)>=5)
        rate=sum(a!=b for a,b in zip((old_b[-1],*beacon),beacon))/len(beacon)
        prior_rate=sum(a!=b for a,b in zip(old_b,old_b[1:]))/(len(old_b)-1)
        quiet=prior_rate<=.12
        continuing=self.last_strong is not None and t-self.last_strong<5
        # Keep the faster path tied to an existing warning or a recent
        # flat-beacon shift. A noisy three-second sample alone is insufficient.
        after_flat=self.last_flat is not None and t-self.last_flat<12
        strong=((quiet and after_flat or continuing or warning)
                and rate>=.30 and span(beacon)>=3 and span(instant)>=7 and span(driver)>=3)
        # A drop across both receiver channels can precede a gradual rise.
        # Require a stable baseline and simultaneous beacon variation.
        approach=(quiet and span(old_b)<=1 and rate>=.25 and span(beacon)>=4
                  and span(instant)>=8 and span(driver)>=4
                  and fmean(old_i)-fmean(instant)>=.5 and fmean(old_d)-fmean(driver)>=1
                  and max(fmean(instant),fmean(driver))<fmean(beacon))
        # Large changes on all three readings after a stable baseline
        # can justify a provisional warning before the eight-second window.
        surge=(quiet and span(old_b)<=1 and rate>=.35 and span(beacon)>=4
               and span(instant)>=10 and span(driver)>=5
               and max(fmean(instant),fmean(driver))<fmean(beacon))
        # Ongoing activity may have no quiet lead-in. Require substantial
        # variation in both windows before giving an uncounted warning.
        sustained=(prior_rate>=.25 and span(old_b)>=3 and rate>=.35
                   and span(beacon)>=4 and span(instant)>=8 and span(driver)>=4)
        onset=quiet and self.fast_onset(t,recent)
        source='driver' if flat else 'beacon' if strong or approach or surge or sustained or onset else None
        if source!=self.pending:
            self.pending=source
            self.since=t
        if source and self.since is not None and t-self.since>=(1 if flat else .3 if onset else .6):
            if flat:self.last_flat=t
            self.kind=source
            self.last_support=self.last_strong=t
        elif self.kind and continuing and rate>=.20 and span(beacon)>=2 and span(instant)>=6 and span(driver)>=2:
            self.last_support=t
        if self.kind and t-self.last_support>1.5:
            self.kind=None

    def state(self,t):
        if self.fresh is None or not 0<=t-self.fresh<.65:
            return None
        return self.kind or ('beacon' if self.learned.active(t) else None)
