from study import *
from statistics import pstdev
def parts():
 for k,g in gs.items():
  rows=[(*r,*c) for r,c in zip(g['rows'],g['counters'])]
  for e in track(rows,[p[0] for p in g['gaps']]):
   if e[0]>=g['cue']:yield k,rows,e
 for rows,gaps in streams:
  for e in track(rows,gaps):
   start,t=e[:2]
   if any(g['start_unix']+g['cue']<=start and t<=g['start_unix']+g['end'] for g in gs.values()):continue
   label=next(('pre'+k[2:] for k,g in gs.items() if k.startswith('up') and 0<g['start_unix']-t<15),datetime.fromtimestamp(t).strftime('%H%M%S'))
   yield label,rows,e
if __name__=='__main__':
 print('event v2 | beacon std dev 4s each | max 2s variation at | driver std dev | avg beacon deviations from before')
 for k,rows,e in parts():
  a=e[-1]
  windows=[[r for r in rows if a+x-4<r[0]<=a+x] for x in (-8,-4,0,4,8)]
  def measure(index,func):return [func([r[index] for r in w]) for w in windows]
  def out(vals):return ' '.join('%3d'%round(10*v) for v in vals)
  def peak(i):
   return max((pstdev(r[i] for r in rows if a+x-2<r[0]<=a+x),x-1) for x in range(-6,9))
  print('%7s'%k,e[3]['guess'][:2],out(measure(3,pstdev)),'|',' '.join('%2d'%peak(i)[1] for i in [3,2]),'|',out(measure(2,pstdev)),'|',out([v-measure(3,mean)[0] for v in measure(3,mean)[1:]]))
