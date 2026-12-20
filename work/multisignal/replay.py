from explore import *
from route_cue import RouteCue
from walk_compare import SignalTimeline
from collections import Counter
import importlib.util
spec=importlib.util.spec_from_file_location('prior',Path(__file__).parent/'before/route_cue.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def run(d):
 model=Passage()
 cues=[old.RouteCue(),RouteCue(d['link'])]
 lines=[SignalTimeline(),SignalTimeline()]
 gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 result=[]
 for t,i,y,b,rx,n,*_ in rows(d):
  while gap and gap[0]<=t:
   model.reset()
   for q in cues:q.reset()
   gap=next(gaps,None)
  model.observe(t,b,n)
  w=model.rising or model.gradual_at is not None or model.early_until is not None
  for j,(q,line) in enumerate(zip(cues,lines)):
   args=(t,(i,y,b),n,model.matched,w)
   if j:q.observe(*args,model)
   else:q.observe(*args)
   line.observe(t,model,q.state(t))
  if model.fresh!=t:continue
  green=model.state(t)['active']
  result.append((t,*[bool(x.warning or green) for x in lines],model.matched))
 return result
def events(r,j):
 s=[]
 for row in r:
  t=row[0]
  if not row[j]:continue
  if not s or t-s[-1][1]>.65:s.append([t,t])
  s[-1][1]=t
 return s
def show_metrics(r,a,b):
 src=[row for row in r if a<=row[0]<b]
 return [round(100*sum(row[j] for row in src)/len(src)) for j in (1,2)] if src else []
counts=Counter()
for path in sorted([*h.glob('guided-*'),*h.glob('turn-walk-*'),*h.glob('pc-control-*'),*h.glob('spot-check-*'),*h.glob('stair-debug-*')]):
 d=load_record(path)
 r=run(d)
 k=path.name.split('-')[0]
 counts[k]+=1
 base=d.get('cue',0)
 if k=='guided':assert sum(row[3] for row in r)==1
 if k in ('pc','spot'):print(k,show_metrics(r,0,1e6))
 for match,start in [('179775255',float((here.parent/'room-filter/start').read_text())-4),('179760428',1797604137.7403495)]:
  if match in path.name:
   lo=start-d['start_unix']
   print('control',match,show_metrics(r,lo,lo+60 if match=='179775255' else 1e6))
   assert not any(y for t,x,y,z in r if lo<=t<lo+60)
 if k=='stair' and path.name.startswith(('stair-debug-179760738','stair-debug-179760754','stair-debug-179775515','stair-debug-179775710','stair-debug-179776019')):
  for f in sorted(h.glob('turn-walk-*')):
   tr=load_record(f)
   a=tr['start_unix']+tr['cue']-d['start_unix']
   if a<20 or a+tr['end']-tr['cue']>r[-1][0]+.1:continue
   times=report(tr)['point_times']
   print('FULL',tr['direction'],[show_metrics(r,a+x,a+y) for x,y in zip(times,times[1:])], [round(next((row[0]-a for row in r if a<=row[0] and row[j]),-1),2) for j in [1,2]])
 if k=='turn':
  rep=report(d)
  print('walk',rep['stamp'],rep['direction'],[show_metrics(r,base+a,base+b) for a,b in zip(rep['point_times'],rep['point_times'][1:])])
 if k in ('guided','turn'):
  assert not any(y and not x for t,x,y,z in r if t<base)
  counts[k+' extra samples']+=sum(int(y)-int(x) for t,x,y,z in r)
 a,b=[events(r,j) for j in (1,2)]
 if len(b)>len(a): print('extra episode',path.name,[(stamp(d,t),round(e-t,1)) for t,e in b if not any(t-.65<=end and e+.65>=start for start,end in a)])
 if len(b)<len(a):counts[k+' joined']+=len(a)-len(b)
print(counts)
