from features import *
from collections import Counter
def check(r):
 if r['map_source']=='timing' and (not r['rates'] or min(r['rates'][:2])<20):
  return 'unclear'
 return r['map_guess']
if __name__=='__main__':
 totals=Counter()
 for k,rows,e in parts():
  r=e[3]
  new=check(r)
  if new!=r['map_guess']:print('changed',k,r['rates'],r['map_guess'],new)
  if k in gs:
   totals['correct' if k.startswith(new) else 'unclear' if new=='unclear' else 'wrong']+=1
 print(totals)
 for k,g in gs.items():
  c=Counter()
  for seed in range(40):
   rng=Random(seed)
   samples=[(r,z) for r,z in zip(g['rows'],g['counters']) if rng.random()>=.1]
   res=recorded_trial(dict(g,rows=[r for r,z in samples],counters=[z for r,z in samples]))
   if res and check(res[0])!=res[0]['map_guess']:
    c['removed correct' if k.startswith(res[0]['map_guess']) else 'removed incorrect']+=1
  if c:print(k,c)
