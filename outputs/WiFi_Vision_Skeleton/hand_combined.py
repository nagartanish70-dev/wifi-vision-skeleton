"""Compare relative Wi-Fi variation across seated hand recordings."""
from statistics import fmean,pstdev
from math import sqrt,isfinite
from hand_change import signature,STEPS

# Noise floors for instantaneous, driver and beacon variation and level offsets.
SCALE=(1,1,.35,.25,.35,.25,1,1)

def features(rows):
    v=signature(rows)
    if v is None or not all(isfinite(x) for x in v):
        return None
    return tuple(v[i] for i in (1,2,4,5,7,8))+(v[3]-v[6],v[0]-v[6])

def extract(record):
    from hand import PLAN
    labels=tuple(record['labels'])
    if labels not in (PLAN,STEPS) or len(labels)!=len(record['blocks']):
        raise ValueError('Incomplete hand recording')
    end=6 if labels==PLAN else 3
    examples=[]
    for label,b in zip(labels,record['blocks']):
        x=features([row for row in b if end-2<=row[0]<end])
        if x is None:
            raise ValueError('Missing hand samples')
        examples.append((label,x))
    return examples

def projection(weights,x):
    return sum((v-mid)*w for (mid,w),v in zip(weights,x))

def fit(examples):
    weights=[]
    for i,col in enumerate(zip(*(x for _,x in examples))):
        a,b=[fmean(x[i] for k,x in examples if (k=='right')==positive)
             for positive in (False,True)]
        weights.append(((a+b)/2,(b-a)/max(pstdev(col),SCALE[i])**2))
    spread=pstdev(projection(weights,x) for _,x in examples)
    return dict(weights=weights,spread=spread,examples=examples)

def classify(model,x):
    if x is None or model['spread']<1e-6 or max(x[:6])<.1:
        return 'unknown'
    score=projection(model['weights'],x)/model['spread']
    if score<-.25:
        return 'other'
    if score<=.25:
        return 'unknown'
    def distance(y):
        return sqrt(fmean(((a-b)/s)**2 for a,b,s in zip(x,y,SCALE)))
    right,other=[min(distance(y) for k,y in model['examples'] if (k=='right')==positive)
                 for positive in (True,False)]
    return 'right' if right<=1.25 and right+.1<other else 'unknown'

def combine(records):
    if (len(records)!=2 or records[0]['link']!=records[1]['link']
            or len(records[0]['labels'])==len(records[1]['labels'])):
        raise ValueError('Expected two different hand sessions on the same Wi-Fi link')
    sets=list(map(extract,records))
    checks=[]
    for i,session in enumerate(sets):
        model=fit(sets[1-i])
        checks.extend((k,classify(model,x)) for k,x in session)
    hits=sum(k=='right' and g=='right' for k,g in checks)
    false=sum(k!='right' and g=='right' for k,g in checks)
    return dict(fit(sets[0]+sets[1]),combined=True,hits=hits,false=false,
                passed=hits>=5 and false==0 and all(any(g=='right' for k,g in group)
                for group in (checks[:len(sets[0])],checks[len(sets[0]):])))

def estimate(model,rows):
    end=rows[-1][0]
    return classify(model,features([row for row in rows if end-row[0]<2]))


class HandTracker:
    """Update once per station sample, independently of browser refreshes."""
    def __init__(self,model):
        self.model=model
        self.reset()

    def reset(self):
        self.last=self.since=None
        self.status='paused'

    def update(self,monitor):
        t=monitor.rows[-1][0]
        if self.last is not None and not 0<t-self.last<.25:
            self.reset()
        self.last=t
        if monitor.guess(t)[0]!='Sitting':
            self.reset()
            return
        answer=estimate(self.model,monitor.rows)
        if answer!='right':
            self.since=None
            self.status=answer
            return
        if self.since is None:
            self.since=t
        self.status='right' if t-self.since>=.6 else 'checking'

    def state(self,now,chair):
        if not self.model['passed']:
            return 'inconclusive'
        if (self.last is None or now-self.last>=.25 or not chair['ready']
                or chair['posture']!='Sitting'):
            return 'paused'
        return self.status
