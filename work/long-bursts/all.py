from compare import h,models,json
from collections import Counter
changes=Counter()
for path in sorted(h.glob('stair-debug-*.json')):
 d=json.loads(path.read_text())
 if len(d['rows'][0])<6:continue
 models_here=[m() for m in models];hits=[[] for _ in models_here]
 gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for t,i,drv,v,r,c,*_ in d['rows']:
  while gap and gap[0]<=t:
   for p in models_here:p.reset()
   gap=next(gaps,None)
  for p,log in zip(models_here,hits):
   p.observe(t,v,c)
   if p.matched:log.append(round(t,2))
 assert hits[1]==hits[2],(path,hits)
 if hits[0]!=hits[2]:print('changed',path.name,hits[0],hits[2])
 changes[len(hits[2])-len(hits[0])]+=1
print('Compared debug recordings (overlapping)',changes)
