import sys, json, itertools,statistics
from pathlib import Path
sys.path.insert(0,'.')
from walk_labels import load_record
from walk_compare import SignalTimeline
from route_cue import RouteCue
from passage import Passage
h=Path('../history')
def replay(d):
 p=Passage(); q=RouteCue(d['link']); timeline=SignalTimeline()
 gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for j,row in enumerate(d['rows']):
  t,i,y,b,_,c,*_=row+d['counters'][j] if 'counters' in d else row
  while gap and gap[0]<=t:
   p.reset();q.reset();timeline=SignalTimeline();gap=next(gaps,None)
  p.observe(t,b,c)
  q.observe(t,(i,y,b),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None,p)
  timeline.observe(t,p,q.state(t))
  active=p.ready and (timeline.warning or p.highlight and p.last_hit is not None and t-p.last_hit<6)
  yield t,int(bool(active)),int(p.matched),p.ready
def prefill(d,debug):
 if 'counters' not in d:return d
 original=[r+c for r,c in zip(d['rows'],d['counters'],strict=True)]
 for raw in debug:
  offset=d['start_unix']-raw['start_unix']
  if raw['link']!=d['link'] or offset<6 or offset>raw['rows'][-1][0]:continue
  aligned=[[r[0]-offset,*r[1:6]] for r in raw['rows'] if r[0]-offset>=-45]
  start=next((j for j,r in enumerate(aligned) if abs(r[0]-original[0][0])<.005),None)
  if start is None or len(aligned)<start+10:continue
  if any(abs(a[0]-b[0])>.005 or a[1:]!=b[1:] for a,b in zip(aligned[start:start+10],original)):continue
  if any(-45<=g[0]-offset<=0 for g in raw['gaps']):continue
  data=dict(d,rows=aligned[:start]+original)
  del data['counters']
  return data
 return d

def audit():
 debug=sorted([load_record(f) for f in h.glob('stair-debug*')],key=lambda d:d['start_unix'])
 spans=[]; results=[]
 for path in sorted(p for pat in ['pc-control','turn-walk','guided','stair-debug','spot-check'] for p in h.glob(pat+'-*.json')):
  d=load_record(path);lo=d.get('cue',0);hi=d.get('end',d['rows'][-1][0]);base=d['start_unix']
  spans.append((base+d['rows'][0][0],base+d['rows'][-1][0]))
  if path.name.startswith('stair'): continue
  trace=list(replay(prefill(d,debug)))
  secs=[]
  for n in range(int(hi-lo)):
   group=[a for t,a,_,r in trace if lo+n<=t<lo+n+1 and r]
   secs.append('?' if not group else '+' if sum(group)>=len(group)/2 else '.')
  marks=[(round(x,1),any(a for t,a,_,r in trace if abs(t-lo-x)<=1)) for x in d.get('turn_times',[]) if x!=None]
  print(path.name[:23],sum(m for t,a,m,r in trace if t>=lo),d.get('direction',''),''.join(secs),marks)
  results.append((path.name,''.join(secs),marks))
 end=-1;overlap=total=duplicates=0
 for a,b in sorted(spans):
  total+=b-a;overlap+=max(0,min(end,b)-a);duplicates+=int(a<end);end=max(end,b)
 print('files, overlapping, seconds, overlap, union',len(spans),duplicates,round(total),round(overlap),round(total-overlap))
 for prefix in ['guided','turn','pc','spot']:
  sel=[v for v in results if v[0].startswith(prefix)];s=''.join(x[1] for x in sel);m=[hit for _,_,marks in sel for _,hit in marks]
  print(prefix,len(sel),s.count('+'),s.count('.'),s.count('?'),sum(m),len(m))
if __name__=='__main__':audit()
