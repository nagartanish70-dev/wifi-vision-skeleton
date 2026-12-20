from analyze import *
from collections import Counter
import importlib.util
spec=importlib.util.spec_from_file_location('prior',here/'before/passage.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
def run(d,lo=0,hi=1e9):
 ps=[prior.Passage(),Passage()]; reports=[dict(hits=[],orange=[],number=0,below=0,peak=0) for p in ps]
 gaps=iter(d.get('gaps',[]));gap=next(gaps,None)
 for t,i,drv,v,r,c,*_ in rows(d):
  if t>hi:break
  while gap and gap[0]<=t:
   for p in ps:p.reset()
   gap=next(gaps,None)
  for p,log in zip(ps,reports):
   p.observe(t,v,c)
   if t<lo:continue
   if p.matched:log['hits'].append(round(t-lo,2))
   if p.rising or p.gradual_at or p.early_until or p.resumed_at:
    if not log['orange'] or log['orange'][-1][1]<t-lo-.65:log['orange'].append([round(t-lo,2),0])
    log['orange'][-1][1]=round(t-lo,2)
   log['peak']=max(log['peak'],p.rate or 0)
 return reports
if __name__=='__main__':
 stats=Counter()
 delays=[]
 for path in sorted([*h.glob('guided-*.json'),*h.glob('pc-control-*.json'),*h.glob('turn-walk-*.json'),*h.glob('stair-debug-*.json')]):
  d=load_record(path)
  if len(d['rows'][0])<6 and 'counters' not in d:continue
  before,after=run(d,d.get('cue',0))
  if path.name.startswith('guided-'):
   delays.append(round(after['orange'][0][0]-before['orange'][0][0],2))
   assert len(after['hits'])==1,path
  if before['hits']!=after['hits'] or not path.name.startswith(('guided-','stair-debug')) or '179775' in path.name or '17976330' in path.name:
   print(path.name,'old',before['hits'],'new',after['hits'],'peak',after['peak'],'orange',after['orange'])
  stats[(len(after['hits'])-len(before['hits']))]+=1
  if '179775255' in path.name:
   lo=float((here/'start').read_text())-4-d['start_unix']
   print('room only',run(d,lo,lo+60))
  if '179760428' in path.name:
   print('door only',run(d,1797604137.7403495-d['start_unix']))
 print(stats,delays)
