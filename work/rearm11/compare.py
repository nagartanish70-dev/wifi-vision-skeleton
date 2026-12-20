from check import *
from datetime import datetime
for name in ['1797597394','1797602087','1797602201','1797632176','1797761060','1797761386']:
 d=load_record(next(h.glob('stair-debug-'+name+'*')))
 ps=[op(),Passage()]
 print(name)
 for t,i,drv,b,rx,c,*_ in rows(d):
  for n,p in enumerate(ps):
   prior=p.last_hit
   p.observe(t,b,c)
   if p.matched:
    print(n,stamp(d,t),round(t,1),'after',round(t-prior,1) if prior else None,'peak',round(100*p.peak),'start',round(p.burst_start,1),p.return_hit)
