from windows import *
from route_cue import RouteCue
import importlib.util
spec=importlib.util.spec_from_file_location('old',here/'before/passage.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def compare(d,lo,hi):
 ps=[old.Passage(),Passage()];hits=[[],[]];q=RouteCue();new=[];gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for t,i,drv,b,rx,c,*_ in rows(d):
  if t>hi:break
  while gap and gap[0]<=t:
   for p in ps:p.reset()
   q.reset();gap=next(gaps,None)
  for p,hitsHere in zip(ps,hits):
   p.observe(t,b,c)
   if t>=lo and p.matched:hitsHere.append(stamp(d,t))
  q.observe(t,(i,drv,b),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None)
  if t>=lo and q.state(t)=='driver' and (not new or t-new[-1]>4):new.append(t)
 return hits,[stamp(d,t) for t in new]
n=0
for name,d,lo,hi in datasets():
 if name.startswith('stair-debug') and '179775255' not in name and '179760428' not in name:continue
 (a,b),z=compare(d,lo,hi)
 if name.startswith('guided-'):
  assert a==b and len(a)==1
  n+=1
 else:print(name,a,b,z)
print(n,'guided preserved')
for path in sorted(h.glob('stair-debug-*')):
 d=load_record(path)
 (a,b),z=compare(d,0,1e6)
 assert not set(a)-set(b),(a,b)
 if a!=b or z:print(path.stem,a,b,z)
