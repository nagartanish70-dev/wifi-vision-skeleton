from evaluate_recovery import *
from passage import Passage
from statistics import mean,pstdev
import sys
folder=HISTORY
up=[read(p) for p in sorted(folder.glob('guided-stair-*.json'))]
down=[read(p) for p in sorted(folder.glob('guided-descent-*.json'))]
sources=sorted(folder.glob('stair-debug-*.json'))+sorted((folder.parent.parent/'work/stair-audit').glob('counters-*.json'))
def collect(rows,gaps):
 m=Passage()
 it=iter(gaps)
 gap=next(it,None)
 candidates=[]
 for t,x,d,b,r,n in rows:
  while gap is not None and gap<=t:
   m.reset();gap=next(it,None)
  m.observe(t,b,n)
  if m.rising and not candidates:candidates.append(t)
  if m.matched:yield t,m.burst_start,candidates[0] if candidates else None,rows
  if not m.rising:candidates=[]
def data():
 for label,gs in [('U',up),('D',down)]:
  for i,g in enumerate(gs,1):
   rows=[(*row,*c) for row,c in zip(g['rows'],g['counters'])]
   for t,burst,rise,r in collect(rows,[k[0] for k in g['gaps']]):
    if burst>=g['cue']:yield label+str(i),t,burst,rise,r
 for r,gaps in continuous(sources,up[0]['link']):
  for t,burst,rise,rows in collect(r,gaps):
   if any(g['start_unix']+g['cue']<=burst and t<=g['start_unix']+g['end'] for g in up+down):continue
   lab=next(('d'+str(i) for i,g in enumerate(up,1) if -15<=t-g['start_unix']<0),datetime.fromtimestamp(t).strftime('%H%M%S'))
   yield lab,t,burst,rise,rows
def features(start,end,rows):
 prev=None;vals=[]
 for row in rows:
  t,x,d,b,r,n=row
  if t>end:break
  if prev and n==prev[-1]:continue
  if prev and t>start:
   vals.append((int(prev[3]!=b),int(prev[2]!=d),abs(x-prev[1]),x,d,b,d-b))
  prev=row
 return [mean(z) for z in zip(*vals)] if vals else [0]*7
if __name__=='__main__':
 ds=list(data())
 for label,t,burst,rise,rows in ds:
  print('%6s'%label,round(t-rise,1),'|',end='')
  for j in [0,1,2,6]:
   print(' '.join('%3d'%round(features(t+a-3,t+a,rows)[j]*(100 if j<2 else 10)) for a in range(-15,1,3)),end=' | ')
  print()
