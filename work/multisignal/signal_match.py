from math import sqrt,exp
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
        if counter is not None and n==counter:continue
        if recent and (t-recent[-1][0]>=.65 or n<counter):recent.clear()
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
