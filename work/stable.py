import json
for f in ['1797447093','1797447356']:
 d=json.load(open(f'outputs/chair-accuracy-{f}.json'))
 for wait in [0,.5,1,1.5]:
  totals=[0,0,0];count=[0,0,0];flips=0
  label=prev='Uncertain';start=0
  for i,h in enumerate(d['holds']):
   target=('Sitting','Standing')[i%2]
   def cls():return 0 if label==target else 1 if label=='Uncertain' else 2
   for x,b in zip(h,h[1:]+[[9]]):
    t=x[0]+9*i;v=x[-1]
    if v!=prev:prev=v;start=t
    if t-start>=wait and v!=label:flips+=1;label=v
    totals[cls()]+=max(0,b[0]-max(4,x[0]))
   count[cls()]+=1
  print(f,wait,count,totals,flips)
