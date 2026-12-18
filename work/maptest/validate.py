from features import *
from pathlib import Path
def score(rows,a):
 prev=None
 weights=[]
 for t,_,_,b,_,c in rows:
  if t>a+4:break
  if t<=a-5 or prev and prev[0]==c:continue
  if prev and t>a-4:weights.append((t-a,(b-prev[1])**2))
  prev=(c,b)
 if len(weights)<48 or not sum(x for t,x in weights):return 0
 return sum(t*x for t,x in weights)/sum(x for t,x in weights)
def direct(v):return 'up' if v<0 else 'down' if v>0 else 'unclear'
print('Automatic stair check   |   18 Dec 2026   |   PC local time')
print('Burst confirmation    Estimate time    Expected by order    Live v2    Replay v2')
source=read(HISTORY/'context-stair-debug-1797602932589429207.json')
for ev in source['events']:
 print(f"{datetime.fromtimestamp(ev['burst_unix']):%H:%M:%S}              {datetime.fromtimestamp(ev['estimate_unix']):%H:%M:%S}         {ev['expected_from_order']:<20} {ev['guess']:<10} {ev['guess']}")
print('Two bursts 52.7 seconds apart. No signal gaps in 2,968 samples. Zero main route matches.')
print('The order comes from the walk instructions. Neither actual direction nor time spent downstairs is independently verified.')
print('\nOffline timing experiment only. The estimates below never appeared on the live dashboard.')
print('Score = mean time of beacon changes weighted by squared change in dBm, within 4 s either side of the first rise.')
print('Negative means earlier changes (possible up), positive means later changes (possible down).')
print('The sign rule was explored using these recordings. Its performance on new walks is unknown.')
print('For each recording, 40 stress replays independently omit 10% of rows and rerun burst detection.')
print('These counts test sensitivity to sampling, not accuracy. The final four rows are unguided bursts.')
print('\nWalk        v2 replay     Score (s)   Timing guess    Stress replays (up / down / no decision)')
for k,rows,e in parts():
 if k not in gs and k not in ['192521','192610','193732','193825']:continue
 a=e[-1];v=score(rows,a)
 totals=Counter()
 for seed in range(40):
  rng=Random(seed)
  subset=[r for r in rows if a-30<r[0]<=a+12 and rng.random()>=.1]
  f=next((r for r in track(subset,[]) if abs(r[-1]-a)<=4),None)
  totals[direct(score(subset,f[-1])) if f else 'unclear']+=1
 name=k if k in gs else datetime.fromtimestamp(e[1]).strftime('%T')
 print(f"{name:<11} {e[3]['guess']:<13} {v:+.3f}       {direct(v):<13}   {totals['up']:>2} / {totals['down']:>2} / {totals['unclear']:>2}")
