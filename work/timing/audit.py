from features import *
from direction_trial import recorded_trial
from collections import Counter
totals=Counter()
for k,rows,e in parts():
 r=e[3]
 if k in gs:
  assert r=={key:v for key,v in recorded_trial(gs[k])[0].items() if key not in ['seconds','burst']}
  for name,guess in [('v2',r['guess']),('timing',r['timing']['guess']),('map',r['map_guess'])]:
   totals[name,'ok' if k.startswith(guess) else 'unclear' if guess=='unclear' else 'wrong']+=1
 print(k,r['guess'],r['timing']['guess'],r['timing']['score'],r['map_guess'],r['map_source'])
print(totals)
