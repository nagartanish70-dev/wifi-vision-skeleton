"""Compare ordered driver and beacon traces. This is not a direction sensor."""
from collections import deque
from statistics import fmean, correlation, pstdev
from chair import key_for

BINS=12
LIMIT=75

def summarize(rows,start,duration):
    groups=[[] for _ in range(BINS)]
    for t,d,b in rows:
        f=(t-start)/duration
        if 0<=f<=1:
            groups[min(BINS-1,int(f*BINS))].append((d,b))
    if any(len(g)<3 for g in groups):
        return None
    return [[fmean(pair[i] for pair in group) for group in groups] for i in (0,1)]

def similarity(ref,window):
    if window is None:return 0
    scores=[]
    for target,values in zip(ref,window):
        # Ignore constant offsets but reject tiny fluctuations and large spikes.
        ratio=pstdev(values)/pstdev(target)
        if not .5<=ratio<=2:return 0
        forward=correlation(target,values)
        reverse=correlation(target[::-1],values)
        if forward<.5 or forward-reverse<.2:return 0
        scores.append(forward)
    return min(100,100*fmean(scores))

class Route:
    def __init__(self,record):
        self.link=record['link']
        start=record['baseline']
        self.duration=record['end']-start
        rows=[(t,d,b) for t,_,d,b in record['rows']]
        if (record['reason']!='Arrived' or not 20<=self.duration<=90 or
                any(not 0<y[0]-x[0]<1 for x,y in zip(rows,rows[1:]))):
            raise ValueError('Incomplete route')
        self.ref=summarize(rows,start,self.duration)
        if not self.ref or min(map(pstdev,self.ref))<.5:
            raise ValueError('Insufficient signal variation')
        self.rows=deque()
        self.events=deque(maxlen=8)
        self.history=deque(maxlen=150)
        self.count=0
        self.reset()

    def reset(self):
        self.rows.clear()
        self.history.clear()
        self.score=None
        self.pending=None
        self.matched=False

    def feed(self,t,sample):
        self.matched=False
        if (key_for(sample.key)!=self.link or sample.average_signal is None
                or sample.beacon_signal is None):
            self.reset()
            return
        if self.rows and not 0<t-self.rows[-1][0]<1.25:self.reset()
        self.rows.append((t,sample.average_signal,sample.beacon_signal))
        while t-self.rows[0][0]>self.duration*1.2+1:self.rows.popleft()
        if t-self.rows[0][0]<self.duration*.8-.5:return
        self.score=max(similarity(self.ref,summarize(self.rows,t-length,length))
                       for length in [self.duration*f for f in (.8,.9,1,1.1,1.2)]
                       if t-self.rows[0][0]>=length-.5)
        self.history.append((t,self.score))
        if self.score<LIMIT:
            self.pending=None
        elif self.pending is None:
            self.pending=t
        elif t-self.pending>=.4 and (not self.events or t-self.events[0][0]>self.duration*1.2):
            self.count+=1
            self.events.appendleft((t,round(self.score,1)))
            self.matched=True

    def state(self,t):
        ready=bool(self.rows and t-self.rows[-1][0]<1.25)
        age=t-self.events[0][0] if self.events else None
        active=ready and age is not None and age<6 and self.events[0][0]>=self.rows[0][0]
        return dict(ready=ready,active=active,confirmed=active,trained=True,
                    channel='Upstairs route',threshold=LIMIT,score=self.score if ready else None,
                    history=[(t-x,v) for x,v in self.history if t-x<60],
                    events=[(int(t-x),v) for x,v in self.events],count=self.count,
                    last=None if age is None else int(age),unit='pts',quiet=None,armed=True)


def adaptive_fraction(recovery,start,duration,base):
    """Only give a slow recovery credit if fresh late readings sustain the rise."""
    half=(duration-1)/2
    early,late=[],[]
    for at,value in recovery:
        elapsed=at-start-1
        (early if elapsed<half else late).append((elapsed,value-base))
    for window in (early,late):
        if len(window)<4*half or len({int(x) for x,_ in window})<3:
            return .65
    gain=fmean(v for _,v in late)
    if (gain>=1 and gain-fmean(v for _,v in early)>=.5 and
            sum(v>=1 for _,v in late)>=.75*len(late)):
        return .55
    return .65


class StairPattern(Route):
    """Experimental relative beacon pattern, independent of prompt times at runtime."""
    def __init__(self,records,*,require_counter=False,relative_driver=False,adaptive=False):
        if adaptive and not require_counter:
            raise ValueError('Adaptive recovery needs fresh beacon counters')
        self.adaptive=adaptive
        self.relative_driver=relative_driver
        # Historical walks lack counters. Only use that mode for legacy comparisons.
        self.require_counter=require_counter
        from statistics import median
        if len(records)<2:
            raise ValueError('Need multiple complete walks')
        templates=[Route(r) for r in records]
        if len({m.link for m in templates})!=1 or any(r['baseline']<8 for r in records):
            raise ValueError('Mismatched links or missing reference')
        self.link=templates[0].link
        self.duration=median(m.duration for m in templates)
        self.recovery=min(10,max(8,self.duration/3))
        self.reference=median(median(x[3] for x in rec['rows'] if x[0]<rec['baseline']) for rec in records)
        self.rows=deque()
        self.events=deque(maxlen=8)
        self.history=deque(maxlen=650)
        self.count=0
        self.reset()

    def reset(self):
        super().reset()
        self.dips=deque()
        self.decisions=[]
        self.hit_type=None
        self.gate="warming up"
        self.counter=None
        self.last_fresh=None
        self.baseline_ok=False

    def state(self,t):
        data=super().state(t)
        if self.require_counter:
            recent=self.last_fresh is not None and t-self.last_fresh<1
            data['coverage']='paused' if not recent else 'ready' if self.baseline_ok else 'gathering'
        return data

    def driver_supports(self,t,driver,base):
        from statistics import median
        if not self.relative_driver or (self.adaptive and driver<=base+1):
            return driver<=base+1
        return driver<=median(d for at,d,v in self.rows if 1<t-at<=8 and v is not None)

    def recovery_limits(self,recovery,start,base,relative_only):
        if not self.adaptive:
            return .75,.65
        # Require stronger corroboration when the original driver check failed.
        if relative_only:
            return 1.,.65
        return .75,adaptive_fraction(recovery,start,self.recovery,base)

    def observe(self,t,values,beacon_rx=None):
        from statistics import median
        if self.rows and not 0<t-self.rows[-1][0]<.65:
            self.reset()
        self.matched=False
        self.decisions=[]
        self.hit_type=None
        raw,driver,beacon=values
        if self.require_counter:
            if beacon_rx is None or (self.counter is not None and beacon_rx<self.counter):
                self.reset()
            fresh=self.counter is not None and beacon_rx>self.counter
            self.counter=beacon_rx
            if fresh:
                self.last_fresh=t
            else:
                # Keep time moving for expiry, but give cached averages no vote.
                beacon=None
        self.rows.append((t,driver,beacon))
        while self.rows and t-self.rows[0][0]>self.recovery+9:
            self.rows.popleft()
        if t-self.rows[0][0]<8:
            return
        prior=[(at,v) for at,_,v in self.rows if 1<t-at<=8 and v is not None]
        before=[v for _,v in prior]
        base=median(before) if before else None
        self.baseline_ok=len(before)>=28 and (not self.require_counter or
            len({int(t-at-1) for at,_ in prior})>=5)
        if beacon is None:
            self.gate='no new beacon'
        elif not self.baseline_ok:
            self.gate='sparse baseline'
        elif abs(base-self.reference)>2:
            self.gate='baseline outside reference'
        elif beacon>base-1:
            self.gate='no beacon dip'
        elif not self.driver_supports(t,driver,base):
            self.gate='driver did not support dip'
        elif pstdev(before)>.5:
            self.gate='unstable baseline'
        else:
            self.gate='dip queued'
            self.dips.append((t,base,driver>base+1))
        self.score=0
        # Consume each candidate once, even when the browser is disconnected.
        while self.dips and t-self.dips[0][0]>=self.recovery:
            start,base,relative_only=self.dips.popleft()
            recovery=[(at,v) for at,_,v in self.rows if 1<=at-start<self.recovery and v is not None]
            after=[v for _,v in recovery]
            covered=len({int(at-start-1) for at,_ in recovery})
            if len(after)<4*(self.recovery-1) or (self.require_counter and
                    (covered<6 or recovery[-1][0]<start+self.recovery-1.5)):
                self.decisions.append([t-start,base,len(after),None,None,"sparse recovery"])
                continue
            gain=fmean(after)-base
            fraction=sum(v>=base+1 for v in after)/len(after)
            gain_limit,fraction_limit=self.recovery_limits(recovery,start,base,relative_only)
            score=min(100,max(0,75*min(gain/gain_limit,fraction/fraction_limit)))
            allowed=not self.events or t-self.events[0][0]>self.duration
            reason=('weak recovery' if score<LIMIT else 'match' if allowed else 'cooldown')
            self.decisions.append([t-start,base,len(after),gain,fraction,reason])
            if score>=LIMIT and allowed:
                self.hit_type=('late' if fraction<.65 else 'relative' if relative_only else 'standard')
                self.count+=1
                self.events.appendleft((t,round(score,1)))
                self.matched=True
        # Pending checks, rejected candidates and cooldowns are not route events.
        if self.events and t-self.events[0][0]<6 and self.events[0][0]>=self.rows[0][0]:
            self.score=self.events[0][1]
        self.history.append((t,self.score))
