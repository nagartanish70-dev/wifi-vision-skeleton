from evaluate_direction import *
from direction_trial import estimate
from statistics import mean
link=read(HISTORY/f'stairs-{REFERENCES[0]}.json')['link']
gs={k+str(i):g for k in ('up','down') for i,g in enumerate(guided(HISTORY,link,k),1)}
streams=continuous(list(HISTORY.glob('stair-debug-*.json'))+list((HISTORY.parent.parent/'work/stair-audit').glob('counters-*.json')),link)
def track(rows,gaps):
 m=Passage()
 gaps=iter(gaps)
 gap=next(gaps,None)
 for t,_,_,b,_,n in rows:
  while gap is not None and gap<=t:m.reset();gap=next(gaps,None)
  if m.trial.pending is not None:anchor=m.trial.pending
  elif m.trial.anchor is not None:anchor=m.trial.anchor
  m.observe(t,b,n)
  if m.trial.decided:
   yield m.burst_start,m.last_hit,t,m.trial.result,list(m.changes),anchor
def observed():
 for k,g in gs.items():
  for e in track([(*r,*c) for r,c in zip(g['rows'],g['counters'])],[p[0] for p in g['gaps']]):
   if e[0]>=g['cue']:yield k,e
 for rows,gaps in streams:
  for e in track(rows,gaps):
   start,t=e[:2]
   if any(g['start_unix']+g['cue']<=start and t<=g['start_unix']+g['end'] for g in gs.values()):continue
   label=next(('pre'+k[2:] for k,g in gs.items() if k.startswith('up') and 0<g['start_unix']-t<15),datetime.fromtimestamp(t).strftime('%H%M%S'))
   yield label,e
if __name__=='__main__':
 print('minutes',sum((rows[-1][0]-rows[0][0])/60 for rows,g in streams))
 for k,(_,t,end,r,z,a) in observed():
  print('%7s'%k,r['guess'][:2],*[('%2d'%round(100*mean(v for tt,v in z if a+x-2<tt<=a+x))) for x in range(-6,9,2)],'|',r['rates'])
 print('outside')
 for p in sorted(HISTORY.glob('direction-trial-*.json')):
  d=read(p)
  if not d['during_test']:print(datetime.fromtimestamp(d['observed_unix']).strftime('%T'),d['rates'])
