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
