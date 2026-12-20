from windows import *
from route_cue import RouteCue
def test(d,lo,hi):
 c=RouteCue();p=Passage();result=[]
 for t,i,drv,b,rx,n,*_ in rows(d):
  if t>hi:break
  p.observe(t,b,n);c.observe(t,(i,drv,b),n,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None)
  kind=c.state(t)
  if t<lo or not kind:continue
  if not result or t-lo-result[-1][-1]>.5 or result[-1][0]!=kind:result.append([kind,round(t-lo,2),0])
  result[-1][-1]=round(t-lo,2)
 return result
for k,d,lo,hi in datasets():
 if k.startswith('guided'):continue
 print(k,test(d,lo,hi))
