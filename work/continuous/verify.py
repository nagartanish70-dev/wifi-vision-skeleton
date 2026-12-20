import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
import importlib.util,collections
def before(name):
 spec=importlib.util.spec_from_file_location('old'+name,Path(__file__).parent/('before/'+name+'.py'))
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from trial import RouteCue
op=before('passage').Passage
oc=before('route_cue').RouteCue
def replay_pair(d,lo,hi):
 ps=[op(),Passage()];qs=[oc(),RouteCue()];events=[[],[]];warns=[[],[]];gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for t,i,drv,b,rx,c,*_ in rows(d):
  if t>hi:break
  while gap and gap[0]<=t:
   for model in ps+qs:model.reset()
   gap=next(gaps,None)
  for p,q,ev,wr in zip(ps,qs,events,warns):
   p.observe(t,b,c)
   q.observe(t,(i,drv,b),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None)
   if t<lo:continue
   if p.matched:ev.append(round(t-lo,2))
   if p.rising or p.gradual_at is not None or p.early_until is not None or q.state(t):
    if not wr or wr[-1][1]<t-lo-.65:wr.append([round(t-lo,2),0])
    wr[-1][1]=round(t-lo,2)
 return events,warns
if __name__=='__main__':
 stats=collections.Counter()
 for path in sorted([*h.glob('guided-*.json'),*h.glob('pc-control-*'),*h.glob('turn-walk-*'),*h.glob('stair-debug-*'),*h.glob('spot-check-*')]):
  d=load_record(path);lo=d.get('cue',0);hi=d.get('end',1e9)
  ev,wr=replay_pair(d,lo,hi)
  if path.name.startswith('guided-'):assert ev[0]==ev[1] and len(ev[1])==1,path
  if ev[0]!=ev[1] or wr[0]!=wr[1] or path.name.startswith(('turn-walk','pc-control','spot-check')):
   print(path.name[:27],ev,wr)
  for match,start in [('179775255',float((here.parent/'room-filter/start').read_text())-4),('179760428',1797604137.7403495)]:
   if match in path.name:
    a=start-d['start_unix'];values=replay_pair(d,a,a+60 if match=='179775255' else hi)
    print('control',match,values);assert values==([[],[]],[[],[]])
  stats[path.name.split('-')[0]]+=1
 print(stats)
