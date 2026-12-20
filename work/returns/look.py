import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
for path in sorted(h.glob('stair-debug*')):
 d=load_record(path)
 p=Passage();x=None
 for t,i,drv,v,rx,c,*_ in rows(d):
  p.observe(t,v,c)
  if p.resume_event:
   print(path.name[:22],stamp(d,t),p.resume_event['rates'],round(t-p.last_hit,1));x=t
  if x and t-x<8 and p.fresh==t and (t-x)%1<.1:
   levels=[y for a,y in p.levels if a>x-4]
   bins=[[z for a,z in p.changes if x-4+j*2<a<=min(t,x-2+j*2)] for j in range(6)]
   print(round(t-x,1),max(levels)-min(levels),*[round(100*sum(b)/len(b)) for b in bins if len(b)>10])
