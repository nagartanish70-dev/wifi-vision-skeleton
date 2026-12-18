from explore import *
from direction_trial import recorded_trial
from random import Random
for i,g in enumerate(up+down):
 print(i+1,recorded_trial(g),end=' ')
 for loss in [.05,.1]:
  results=[]
  for seed in range(25):
   rng=Random(seed)
   z=[(r,c) for r,c in zip(g['rows'],g['counters']) if rng.random()>=loss]
   rs=recorded_trial(dict(g,rows=[r for r,c in z],counters=[c for r,c in z]))
   results.append(rs[0]['guess'] if rs else 'none')
  print([results.count(x) for x in ('up','down','unclear','none')],end=' ')
 print()
