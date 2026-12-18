"""Paired rest and gesture comparisons for a seated user."""
from statistics import median,fmean,pstdev
import math
ACTIONS=('right','left','down','left','right','right','left','right','down','right')
STEPS=tuple(k for action in ACTIONS for k in ('down',action))

def signature(rows):
    if len(rows)<12 or rows[-1][0]-rows[0][0]<1.5 or any(
            not 0<b[0]-a[0]<.5 for a,b in zip(rows,rows[1:])):
        return None
    result=[]
    for col in zip(*(row[1:4] for row in rows)):
        result.extend([median(col),pstdev(col),fmean(abs(a-b) for a,b in zip(col,col[1:]))])
    return result

def difference(before,after):
    a,b=signature(before),signature(after)
    if a is None or b is None:return None
    return [y-x for x,y in zip(a,b)]

def match(examples,x):
    if x is None:return 'unknown'
    def distance(y):
        return math.sqrt(fmean(min(4,((a-b)/scale)**2)
                   for a,b,scale in zip(x,y,(2,1,1,2,.7,.35,2,.7,.35))))
    scores=[fmean(sorted(distance(v) for label,v in examples if (label=='right')==positive)[:2])
            for positive in (False,True)]
    if min(scores)>1.25 or abs(scores[0]-scores[1])<.1:return 'unknown'
    return 'right' if scores[1]<scores[0] else 'other'

def train_change(record):
    if tuple(record['labels'])!=STEPS or len(record['blocks'])!=20:
        raise ValueError('Incomplete paired test')
    blocks=[[r for r in b if 1<=r[0]<3] for b in record['blocks']]
    vectors=[difference(a,b) for a,b in zip(blocks[::2],blocks[1::2])]
    if None in vectors:raise ValueError('Missing readings')
    examples=list(zip(ACTIONS[:6],vectors[:6]))
    predictions=[match(examples,x) for x in vectors[6:]]
    hits=sum(a=='right' and g=='right' for a,g in zip(ACTIONS[6:],predictions))
    false=sum(a!='right' and g=='right' for a,g in zip(ACTIONS[6:],predictions))
    unknown=predictions.count('unknown')
    return dict(examples=examples,predictions=predictions,hits=hits,false=false,unknown=unknown,
                passed=hits==2 and false==0 and unknown==0)


def recent_change(rows):
    if not rows:
        return None
    end=rows[-1][0]
    return difference([r for r in rows if 3<=end-r[0]<5],
                      [r for r in rows if 0<=end-r[0]<2])
