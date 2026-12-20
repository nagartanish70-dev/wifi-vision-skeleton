import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
from route_cue import RouteCue
d=load_record(max(h.glob('stair-debug-*')))
p=Passage();q=RouteCue();last=0
print(d['gaps'])
for t,i,y,v,rx,c,*_ in rows(d):
 p.observe(t,v,c)
 w=p.rising or p.gradual_at or p.early_until
 q.observe(t,(i,y,v),c,p.matched,w)
 if t!=p.fresh or t-last<.95 and not p.matched:continue
 last=t
 if (p.short.rate or 0)<15 and (p.rate or 0)<15 and not q.kind:continue
 print(stamp(d,t),p.rate,p.short.rate,'green' if p.state(t)['active'] else 'orange' if w or q.kind else '-', 'hit' if p.matched else '', *[max(x)-min(x) for x in list(zip(*[r for r in q.window if t-r[0]<2]))[1:]])
