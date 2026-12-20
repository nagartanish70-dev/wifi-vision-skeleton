import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
from turn_walk import report
def metrics(r):
 x,y,z=zip(*[a[1:4] for a in r])
 def stats(col):
  return (max(col)-min(col),round(st.pstdev(col),2),round(st.mean(col),1),round(100*sum(a!=b for a,b in zip(col,col[1:]))/(len(col)-1)))
 return [stats(v) for v in (x,y,z)]
controls=[]
for k,d,lo,hi in datasets():
 if k.startswith('pc-control') or k.startswith('stair-debug-179775255') or k.startswith('stair-debug-179760428'):
  frames=[r for r in rows(d) if lo<=r[0]<hi]
  for i in range(0,len(frames)-40,10):
   controls.append(metrics(frames[i:i+40]))
  print(k[:16],round(frames[-1][0]-frames[0][0],1),metrics(frames))
 if k.startswith('turn-walk-'):
  r=report(d)
  a,b=r['point_times'][-2:] if r['direction']=='up' else r['point_times'][:2]
  print(k[:16],r['direction'],metrics([r for r in rows(d) if a<=r[0]-lo<b]),'baseline',metrics([r for r in rows(d) if -5<=r[0]-lo<0]))
print('Controls',len(controls))
for i in range(3):
 print(i,[(min(v),max(v)) for v in zip(*[sample[i] for sample in controls])])
