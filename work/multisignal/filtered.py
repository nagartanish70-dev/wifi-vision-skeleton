from explore import *
from route_cue import RouteCue
from walk_compare import SignalTimeline
from collections import Counter
model=json.loads(Path(__file__).with_name('weights.json').read_text())
def assess(name,d,lo,hi):
 p=Passage();q=RouteCue()
 trace=SignalTimeline()
 z=deque();last=None;lastStrong=None;new=0
 results=[];start=None;groups=0;oldcount=0;lastold=None
 feats=dict(windows(signals(d)))
 for t,i,drv,b,rx,n,*_ in rows(d):
  if t>hi:break
  p.observe(t,b,n)
  q.observe(t,(i,drv,b),n,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None)
  trace.observe(t,p,q.state(t))
  if t not in feats:continue
  v=feats[t];val=score(model,v)
  if z and t-z[-1][0]>=.65:z.clear();last=lastStrong=None
  z.append((t,val))
  while t-z[0][0]>=1:z.popleft()
  avg=fmean(x for _,x in z)
  green=p.last_hit is not None and t-p.last_hit<6
  old=trace.warning or green
  if p.matched:last=None
  if old and not green:lastStrong=t
  if green or not p.ready:continue_match=False
  else:continue_match=lastStrong is not None and t-lastStrong<1
  if len(z)>=7 and not green and p.ready and v[0]>=.2 and v[2]>=.55 and v[4]>=1.25 and v[5]>=.65:
   if avg>=2.1 and (continue_match or p.rate<=20 and not p.cooling(t) and v[0]>=.30 and v[2]>=1 and v[5]>=1.1):last=lastStrong=t
   elif continue_match and avg>=.75:last=t
  match=last!=None and t-last<1
  if t<lo:continue
  results.append((t-lo,old,old or match))
  if old and (lastold is None or t-lastold>1):oldcount+=1
  if old:lastold=t
  if old or match:
   if start==None or t-start>1:groups+=1
   start=t
 if not results:return (0,0)
 def stats(a,b):
  r=[(u,v) for t,u,v in results if a<=t<b]
  if not r:return '-'
  return '/'.join(str(round(100*sum(v)/len(v))) for v in zip(*r))
 if name.startswith('turn'):
  rep=report(d)
  print(name[:20],rep['direction'],[stats(a,b) for a,b in zip(rep['point_times'],rep['point_times'][1:])],next((round(t,2) for t,u,v in results if u),None),next((round(t,2) for t,u,v in results if v),None))
 elif name.startswith(('pc-','spot-', 'stair-debug-179775255','stair-debug-179760428')):print(name[:21],stats(0,1e6))
 return groups-oldcount,sum(v-u for _,u,v in results)
if __name__=='__main__':
 stats=Counter()
 for k,d,lo,hi in datasets():
  a,b=assess(k,d,lo,hi)
  stats[k.split('-')[0]+' new alerts']+=a
  stats[k.split('-')[0]+' added samples']+=b
 print(stats)
