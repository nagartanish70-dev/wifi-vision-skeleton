from datetime import datetime
from pathlib import Path
from passage import Passage
import json
p=Path('../history/stair-debug-1797608067459862283.json')
s=json.loads(p.read_text())
origin=s['start_unix']
def stamp(t):return datetime.fromtimestamp(t+origin).strftime('%H:%M:%S.%f')[:-4]
if __name__=='__main__':
 print('trace',stamp(0),stamp(s['rows'][-1][0]),s['gaps'])
 for sim in [False,True]:
  m=Passage();last=None;lastprint=0;hits=[]
  for t,x,d,b,r,n,*_ in s['rows']:
   if sim:m.last_hit=None
   m.observe(t,b,n)
   if t!=m.fresh:continue
   if m.matched:hits.append(stamp(t))
   bins=[[ch for at,ch in m.changes if i*4<=t-at<(i+1)*4] for i in (4,3,2,1,0)]
   a,f,g,h,j=[sum(z)/max(len(z),1) for z in bins]
   st=(m.rising,m.gradual_at is not None,m.early_at is not None,m.short.triggered)
   if st!=last or m.matched:print(stamp(t),'rise,gradual,early,short',*[int(v) for v in st], 'hit' if m.matched else '')
   last=st
   if not sim and 110<t<165 and t-lastprint>=2:
    print(stamp(t),*[round(100*z) for z in (a,f,g,h,j)],'quiet and active',*[round(100*z) for z in ((f+g)/2,(h+j)/2)],'strength',b)
    lastprint=t
  print('no cooldown' if sim else 'live replay',hits)
