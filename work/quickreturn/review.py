from look import *
from datetime import datetime
from collections import Counter
def clock(t):
 return datetime.fromtimestamp(t).strftime('%H:%M:%S.%f')[:-4]
def review(rows,gaps):
 m=Passage()
 i=0
 recent=None;seen=False
 for t,_,_,b,_,n in rows:
  while i<len(gaps) and gaps[i]<=t:m.reset();i+=1
  m.observe(t,b,n)
  if m.matched:
   seen=False;recent=None;yield ('hit',t)
  if m.last_hit is None or not m.ready or m.fresh!=t or t-m.last_hit>25:continue
  if m.short.triggered:recent=t
  if not 4<=t-m.last_hit<=25 or seen:continue
  bins=[[v for at,v in m.changes if j*2<=t-at<(j+1)*2] for j in (2,1,0)]
  if min(map(len,bins))<12:continue
  q,a,z=[sum(l)/len(l) for l in bins]
  if q<=.12 and min(a,z)>=.25 and (a+z)/2>=.4:
   yield ('echo',t,round(t-m.last_hit,2),[round(x*100) for x in [q,a,z]],round(t-recent,2) if recent else None)
   seen=True
if __name__=='__main__':
 tally=Counter()
 for r,g in streams:
  for k,t,*args in review(r,sorted(g)):
   tally[k]+=1
   if k!='hit':print(k,clock(t),args)
 print('counts',tally,'min',sum(r[-1][0]-r[0][0] for r,g in streams)/60)
 for kind in ('up','down'):
  tests=list(guided(HISTORY,link,kind))
  print(kind,Counter(k for test in tests for k,*rest in review(one(test),[t-test['cue'] for t,_ in test['gaps']])))
