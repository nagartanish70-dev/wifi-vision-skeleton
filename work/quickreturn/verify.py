from look import *
from passage import replay,recorded_hits
from collections import Counter
from datetime import datetime
def check(r,g):
 m=Passage()
 seen=[];hits=[];i=0
 for t,x,d,b,_,c in r:
  while i<len(g) and g[i]<=t:m.reset();i+=1
  m.observe(t,b,c)
  if m.resume_event:seen.append((t,m.resume_event))
  if m.matched:hits.append(t)
 return hits,seen
all_hits=[]; all_seen=[]
for r,g in streams:
 hits,seen=check(r,sorted(g))
 all_hits+=hits;all_seen+=seen
print(len(all_hits),'standard',len(all_seen),'provisional')
for t,event in all_seen:
 print(datetime.fromtimestamp(t).strftime('%H:%M:%S.%f')[:-4],event)
for kind in ('up','down','turn','pc'):
 ds={'turn':turns,'pc':[read(p) for p in HISTORY.glob('pc-control-*.json') if read(p)['link']==link]}.get(kind,list(guided(HISTORY,link,kind)))
 vals=[check(one(d),[t-d['cue'] for t,_ in d['gaps']]) for d in ds]
 print(kind,len(vals),sum(len(h) for h,s in vals),sum(len(s) for h,s in vals))
