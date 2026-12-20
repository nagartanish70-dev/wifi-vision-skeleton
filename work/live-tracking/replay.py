import sys
sys.path.insert(0,'../../work/route-coverage')
from windows import *
from live_motion import LiveMotion
def check(d,lo,hi):
 m=LiveMotion()
 spans=[]
 for t,i,y,b,rx,c,*_ in rows(d):
  if t>hi:break
  m.observe(t,(i,y,b),c)
  if t<lo or not m.active:continue
  if not spans or t-spans[-1][-1]>.4:spans.append([t,t])
  spans[-1][-1]=t
 return [(round(a-lo,1),round(b-lo,1)) for a,b in spans]
guided=[]
for k,d,l,u in datasets():
 if k.startswith('guided-'):guided.append(bool(check(d,l,u)))
 if k.startswith('pc-') or '179775255' in k or '179760428' in k: print(k,check(d,l,u))
print('guided',sum(guided),len(guided))
for tag,start,end in [('1797761060',102.46,124.37),('1797761386',61.03,75.83)]:
 d=load_record(next(h.glob('stair-debug-'+tag+'*')))
 print(tag,check(d,start,end))
