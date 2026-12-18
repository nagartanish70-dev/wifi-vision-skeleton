from look import *
from turn_walk import report
from passage import recorded_hits
def observed(rows,gaps):
 p=Passage()
 alternate=[];full=[];i=0
 for t,_,_,b,_,n in rows:
  while i<len(gaps) and gaps[i]<=t:p.reset();i+=1
  p.observe(t,b,n)
  if p.gradual_at==t:alternate.append(t)
  if p.matched:full.append(t)
 return alternate,full
for d in turns:
 r=report(d)
 print('turn walk',r['gradual'],r['gradual_replay'],r['burst'])
 assert r['gradual_replay'] and r['marks'][3]<r['gradual']<r['marks'][4] and not r['burst']
for k in ('down','up','control'):
 ds=list(guided(HISTORY,link,k)) if k!='control' else [read(p) for p in HISTORY.glob('pc-control*.json') if read(p)['link']==link]
 print(k, len(ds),sum(bool(recorded_hits(d)) for d in ds),'standard',sum(bool(observed(one(d),[t-d['cue'] for t,_ in d['gaps']])[0]) for d in ds),'gradual')
for r,g in streams:
 alt,full=observed(r,sorted(g))
 for t in alt:
  print('gradual at',datetime.fromtimestamp(t).strftime('%H:%M:%S'), 'followed by burst',any(0<=h-t<=12 for h in full))
