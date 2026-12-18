"""Provisional activity anywhere on this link. No location inference."""
from collections import deque
from math import isfinite
import json

METHOD = 'short-motion-v1'
# Ordered from the room door to the router. Never reassign an ambiguous old label.
SPOTS = ('door', 'hall', 'entry', 'rail', 'plants', 'flat', 'base', 'router')
LEGACY_SPOTS = ('landing', 'stairs')
STILL, MOVE, FINISH = 8, 8, 4


class ShortMotion:
    def __init__(self):
        self.count=0
        self.last=None
        self.reset()

    def reset(self):
        self.window=deque()
        self.previous=self.counter=self.fresh=self.until=None
        self.triggered=self.detected=False
        self.rate=None

    def observe(self,t,b,c):
        self.triggered=self.detected=False
        if c is None or b is None or not isfinite(b):
            self.reset()
            return
        if self.fresh is not None and (t<=self.fresh or t-self.fresh>=.65 or c<self.counter):
            self.reset()
        if c==self.counter:
            return
        self.fresh=t
        self.counter=c
        prev,self.previous=self.previous,b
        if prev is None:
            return
        q=self.window
        q.append((t,b,int(b!=prev)))
        while q and t-q[0][0]>=3:
            q.popleft()
        self.rate=None
        if len(q)<18 or t-q[0][0]<2.65:
            return
        older=[z for at,_,z in q if t-at>=1.5]
        recent=[z for at,_,z in q if t-at<1.5]
        if min(len(older),len(recent))<9:
            return
        rate=(sum(older)+sum(recent))/len(q)
        self.rate=round(rate*100)
        if rate<.35 or min(sum(older)/len(older),sum(recent)/len(recent))<.20:
            return
        levels=[v for _,v,_ in q]
        if max(levels)-min(levels)<3:
            return
        self.detected=True
        if self.until is None or t>self.until:
            self.triggered=True
            self.count+=1
        self.last=t
        self.until=t+4

    def state(self,t):
        fresh=self.fresh is not None and 0<=t-self.fresh<.65
        return dict(method=METHOD,count=self.count,age=None if self.last is None else int(t-self.last),
                    rate=self.rate if fresh else None,active=bool(fresh and self.until is not None and t<=self.until))


def score_spot(data):
    """Evaluate the selected spot from the same fresh counter samples as the live alert."""
    m=ShortMotion()
    baseline=False
    hit=None
    cue=data['cue']
    last=data['rows'][0][0] if data['rows'] else 0
    limited=bool(data['gaps'] or last>.65)
    fresh=[0,0,0]
    for row,counter in zip(data['rows'],data['counters'],strict=True):
        t,_,_,b=row
        n=counter[1]
        old=m.counter
        if (n is None or b is None or not isfinite(b)
            or m.fresh is not None and (t-m.fresh>=.65 or n<old)):
            limited=True
        m.observe(t,b,n)
        if n is not None and old is not None and n>old:
            fresh[0 if t<cue else 1 if t<cue+MOVE else 2]+=1
        if m.detected:
            if 4<=t<cue:baseline=True
            if cue+3<=t<=cue+MOVE+2 and hit is None:hit=round(t-cue,2)
    limited=limited or m.fresh is None or data['end']-m.fresh>=.65 or any(
        count<6*seconds for count,seconds in zip(fresh,[STILL,MOVE,FINISH]))
    status=('stopped' if data['result']['reason']!='Completed' else
            'limited' if limited else 'noisy' if baseline else 'detected' if hit is not None else 'missed')
    return dict(method=METHOD,spot=data['spot'],status=status,hit=hit,baseline=baseline,limited=limited)


class Coverage:
    def __init__(self,folder,link):
        self.points={k:dict(attempts=0,hits=0,last=None) for k in SPOTS}
        self.legacy={k:dict(attempts=0,hits=0,last=None) for k in LEGACY_SPOTS}
        self.last=None
        for path in sorted(folder.glob('spot-check-*.json')):
            try:
                d=json.loads(path.read_text())
                if d['schema']=='spot-check-v1' and d['link']==link and d['check']['method']==METHOD:
                    self.add(d['check'])
            except (OSError,KeyError,TypeError,ValueError):
                continue

    def add(self,check):
        k,status=check['spot'],check['status']
        archive=k in LEGACY_SPOTS
        v=self.legacy[k] if archive else self.points[k]
        if status in ('detected','missed'):
            v['attempts']+=1
            v['hits']+=int(status=='detected')
        v['last']=status
        if archive:return
        self.last=dict(spot=k,status=status,hit=check.get('hit'))

    def state(self):
        return dict(points={k:dict(v) for k,v in self.points.items()},
                    legacy={k:dict(v) for k,v in self.legacy.items() if v['last']},
                    last=self.last)
