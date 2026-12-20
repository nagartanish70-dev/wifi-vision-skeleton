import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
d=load_record(max(h.glob('stair-debug*')))
p=Passage()
for t,i,y,b,rx,c,*_ in rows(d):
 p.observe(t,b,c)
 if p.last_hit is None or p.fresh!=t or t-p.last_hit>26:continue
 bins=[[v for a,v in p.changes if j*2<=t-a<(j+1)*2] for j in range(3)]
 rates=[round(sum(x)*100/len(x)) for x in bins[::-1]]
 if p.short.triggered or p.resume_event or (t-p.last_hit)%1<.10 or rates[0]<=12 and min(rates[1:])>=25:
  print(round(t-p.last_hit,2),rates,p.rate,'short' if p.short.triggered else '',p.resume_event or '',max(v for _,v in p.levels)-min(v for _,v in p.levels))
