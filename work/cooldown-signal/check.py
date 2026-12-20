import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
from walk_compare import SignalTimeline
from route_cue import RouteCue
from collections import Counter
stats=Counter()
for path in sorted([*h.glob('guided-*.json'),*h.glob('pc-control-*'),*h.glob('turn-walk-*'),*h.glob('stair-debug-*'),*h.glob('spot-check-*')]):
 d=load_record(path)
 p=Passage();q=RouteCue();line=SignalTimeline()
 gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 hits=[];signals=[];warnings=[]
 for t,i,driver,v,rx,c,*_ in rows(d):
  while gap and gap[0]<=t:
   p.reset();q.reset();gap=next(gaps,None)
  p.observe(t,v,c)
  q.observe(t,(i,driver,v),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None)
  line.observe(t,p,q.state(t))
  if p.matched:hits.append(t)
  if line.warning:warnings.append(t)
  if line.elevated and p.cooling(t) and p.rate<35:
   if not signals or t-signals[-1][1]>.65:signals.append([t,t])
   else:signals[-1][1]=t
 if path.name.startswith(('pc-control','spot-check')):assert not warnings and not hits
 if path.name.startswith('guided-'):assert len(hits)==1
 for match,start in [('179775255',float((here.parent/'room-filter/start').read_text())-4),('179760428',1797604137.7403495)]:
  if match in path.name:
   lo=start-d['start_unix'];assert not [t for t in hits+warnings if lo<=t<lo+60]
 if signals:print(path.name[:23],[(stamp(d,a),round(b-a,2)) for a,b in signals])
 stats[path.name.split('-')[0]]+=1
print(stats)
