from show import *
def metrics(p,t):
 bins=[[d for at,d in p.changes if 2*k<=t-at<2*k+2] for k in range(6)]
 return [sum(a)/len(a) if len(a)>=12 else 0 for a in bins[::-1]]
for path in sorted([*h.glob('turn-walk*'),*h.glob('stair-debug-*'),*h.glob('guided-*'),*h.glob('pc-control*'),*h.glob('spot-check*')]):
 d=load_record(path)
 p=Passage();gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for t,i,drv,v,rx,c,*_ in rows(d):
  while gap and gap[0]<=t:p.reset();gap=next(gaps,None)
  p.observe(t,v,c)
  if p.gradual_event:
   print(path.name[:23],stamp(d,t),[round(x*100) for x in metrics(p,t)],max(x[1] for x in p.levels)-min(x[1] for x in p.levels))
  if p.gradual_at and path.stem.startswith('turn-walk-179775') and t==p.fresh:
   print(round(t-d['cue'],2),[round(x*100) for x in metrics(p,t)])
