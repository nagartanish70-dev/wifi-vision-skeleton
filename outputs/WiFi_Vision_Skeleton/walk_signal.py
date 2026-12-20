"""Fit from labelled walks only. Live output is an advisory, never a count."""
from pathlib import Path
import json
from math import sqrt,exp,isfinite
from statistics import fmean
from collections import deque

def features(q):
    # Translation-independent features from fresh observations in the last 2.5s.
    _,x,y,b=zip(*q)
    def sd(a):
        avg=fmean(a)
        return sqrt(fmean((v-avg)**2 for v in a))
    def diff(a):
        return [abs(u-v) for u,v in zip(a,a[1:])]
    def trend(a):
        k=len(a)//2
        return abs(fmean(a[:k])-fmean(a[-k:]))
    db=diff(b)
    return (fmean(v!=0 for v in db),fmean(db),sd(b),trend(b),
            sd(x),sd(y),trend(x),trend(y),fmean(diff(x)),fmean(diff(y)),
            sd([u-v for u,v in zip(x,y)]),sd([u-v for u,v in zip(y,b)]))

def windows(data):
    recent=deque()
    counter=None
    for (t,*values),(_,n) in zip(data['rows'],data['counters'],strict=True):
        if n is None or any(v is None or not isfinite(v) for v in values):
            recent.clear()
            counter=None
            continue
        if counter is not None and n==counter:continue
        if recent and (not 0<t-recent[-1][0]<.65 or n<counter):recent.clear()
        counter=n
        recent.append((t,*values))
        while t-recent[0][0]>=2.5:recent.popleft()
        if len(recent)>=16 and t-recent[0][0]>=2.2:
            yield t,features(recent)

def train(pos,neg):
    # Fit a regularized linear classifier with balanced classes.
    x=pos+neg
    avg=[fmean(a) for a in zip(*x)]
    scales=[max(.05,sqrt(fmean((v-m)**2 for v in a))) for a,m in zip(zip(*x),avg)]
    cases=[([1]+[(a-m)/s for a,m,s in zip(v,avg,scales)],label,.5/len(group))
           for group,label in ((pos,1),(neg,0)) for v in group]
    weights=[0.]*(1+len(avg))
    for epoch in range(120):
        delta=[0.]+[-.025*w for w in weights[1:]]
        for values,label,factor in cases:
            error=(label-1/(1+exp(-sum(a*b for a,b in zip(weights,values)))))*factor
            for j,v in enumerate(values):delta[j]+=error*v
        weights=[w+.6*g for w,g in zip(weights,delta)]
    coef=[w/s for w,s in zip(weights[1:],scales)]
    return [weights[0]-sum(w*m for w,m in zip(coef,avg))]+coef

def score(model,v):
    return model[0]+sum(w*x for w,x in zip(model[1:],v,strict=True))

MODEL=Path(__file__).with_name('walk_signal_model.json')


def fit(folder,link):
    from walk_labels import load_record
    pos,neg=[],[]
    walks=controls=0
    for path in sorted([*folder.glob('guided-*.json'),*folder.glob('pc-control-*.json')]):
        d=load_record(path)
        if d['schema']!='guided-stair-v1' or d['link']!=link or d['result']['limited'] or d.get('gaps'):
            continue
        pc=path.name.startswith('pc-control-')
        if d['result']['reason']!=('Completed' if pc else 'Stopped'):
            continue
        if pc:controls+=1
        else:walks+=1
        for t,v in list(windows(d))[::4]:
            if pc or t<d['cue']:
                neg.append(v)
            elif d['cue']+2.5<=t<d['end']-2:
                pos.append(v)
    if not pos or not neg or not controls:
        raise ValueError('Need complete walks, baselines and a PC control')
    return dict(version=1,link=link,walks=walks,controls=controls,
                walking_windows=len(pos),quiet_windows=len(neg),weights=train(pos,neg))


def load_weights(link):
    if not link:return None
    try:
        d=json.loads(MODEL.read_text())
        if d['version']==1 and d['link']==link and len(d['weights'])==13 and all(
                isfinite(v) for v in d['weights']):
            return d['weights']
    except (OSError,ValueError,TypeError,KeyError,OverflowError):
        pass
    return None


class WalkSignal:
    """Evaluate overlapping windows without using test state or route timestamps."""
    def __init__(self,weights):
        self.weights=weights
        self.reset()

    def reset(self):
        self.scores=deque(maxlen=32)
        self.anchor=self.support=self.last_warning=None

    def observe(self,t,history,p,warning):
        if not self.weights or p is None or not p.ready or p.fresh!=t or (
                p.last_hit is not None and t-p.last_hit<6):
            self.reset()
            return
        sample=[r for r in history if t-r[0]<2.5]
        if len(sample)<16 or t-sample[0][0]<2.2:
            self.reset()
            return
        v=features(sample)
        self.scores.append((t,score(self.weights,v)))
        while t-self.scores[0][0]>=1:
            self.scores.popleft()
        if warning:self.anchor=self.last_warning=t
        if len(self.scores)<7 or t-self.scores[0][0]<.6:
            return
        # A fresh three-second beacon burst can start an advisory only
        # when every recent model score agrees. Never seed the weak
        # continuation path or override the passage cooldown.
        if (p.short.detected and not p.cooling(t)
                and min(value for _,value in self.scores)>=1.0):
            self.support=t
        # Reject narrow jitter and changes in only one channel.
        if v[0]<.20 or v[2]<.55 or v[4]<1.25 or v[5]<.65:
            return
        strength=fmean(s for _,s in self.scores)
        # Match weak activity only close to an independently triggered
        # warning. Learned evidence alone must never maintain an alert forever.
        if self.last_warning is None or t-self.last_warning>=4:
            return
        if strength>=2.1 and t-self.anchor<1.5:
            self.support=self.anchor=t
        elif t-self.anchor<1 and strength>=.75:
            self.support=t

    def active(self,t):
        return self.support is not None and 0<=t-self.support<1


if __name__=='__main__':
    import sys
    result=fit(MODEL.parent.parent/'history',sys.argv[1])
    MODEL.write_text(json.dumps(result,indent=2)+'\n')
