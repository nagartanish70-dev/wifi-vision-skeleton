from look import *
from collections import Counter
from statistics import median
def get(rows,breaks):
 p=Passage();events=[];i=0
 for t,_,_,b,_,n in rows:
  while i<len(breaks) and breaks[i]<=t:p.reset();i+=1
  p.observe(t,b,n)
  if p.fresh!=t:continue
  def event(k):events.append((k,round(t,2)))
  if p.short.triggered:event("short")
  if p.early_at==t:event("early")
  if p.rise_at==t:event("rise")
  if p.gradual_at==t:event("gradual")
  if p.matched:event('burst')
 return events
if __name__=='__main__':
 for k in ('up','down','turns','pc'):
  ds=turns if k=='turns' else [read(f) for f in HISTORY.glob('pc-control*.json')] if k=='pc' else list(guided(HISTORY,link,k))
  for d in ds:print(k,get(one(d),[t-d['cue'] for t,_ in d['gaps']]))
 hits=[]
 for r,g in streams:hits.extend(get(r,sorted(g)))
 print('all',Counter(k for k,t in hits))
 for k in ['short','early','gradual','rise']:
  print(k,'no following burst within 20s',[datetime.fromtimestamp(t).strftime('%H:%M:%S') for typ,t in hits if typ==k and not any(t<=x<=t+20 and ev=='burst' for ev,x in hits)][:32])
