"""Seated right-hand experiment using held poses and independent prompts."""
from chair_lab import describe,SCALES
from hand_change import STEPS,train_change,recent_change,match
from statistics import mean
import math

PLAN=('down','right','left','right','down','left','down','left','right',
      'down','right','left','right','down','left')

def classify(training,vector):
    if vector is None or all(vector[i]<.1 for i in (1,2,4,5,7,8)):
        return 'unknown'
    def distance(ref):
        return math.sqrt(mean(min(4,((a-b)/s)**2) for a,b,s in zip(ref,vector,SCALES)))
    def score(label):
        return mean(sorted(distance(x) for k,x in training if k==label)[:2])
    right=score('right')
    other=min(score('down'),score('left'))
    if min(right,other)>1.2 or abs(right-other)<.1:
        return 'unknown'
    return 'right' if right<other else 'other'

def train(record):
    if tuple(record['labels'])==STEPS:
        return dict(train_change(record),paired=True)
    if tuple(record['labels'])!=PLAN or len(record['blocks'])!=len(PLAN):
        raise ValueError('Incomplete test')
    vectors=[describe([row for row in block if 2<=row[0]<6]) for block in record['blocks']]
    if None in vectors:
        raise ValueError('Missing Wi-Fi samples')
    examples=list(zip(PLAN[:9],vectors[:9]))
    predictions=[classify(examples,v) for v in vectors[9:]]
    hits=sum(k=='right' and g=='right' for k,g in zip(PLAN[9:],predictions))
    false=sum(k!='right' and g=='right' for k,g in zip(PLAN[9:],predictions))
    unknown=predictions.count('unknown')
    return dict(examples=examples,predictions=predictions,hits=hits,false=false,unknown=unknown,
                passed=hits==2 and false==0 and unknown==0)


def live_hand(model,monitor,chair,now):
    if not model['passed']:
        return 'inconclusive'
    if (not chair['ready'] or chair['posture']!='Sitting' or not monitor.rows
            or now-monitor.rows[-1][0]>=.65):
        return 'paused'
    if model.get('paired'):
        return match(model['examples'],recent_change(monitor.hand_rows))
    return classify(model['examples'],describe(list(monitor.rows)))
