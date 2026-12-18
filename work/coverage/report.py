from probe import *
from short_motion import ShortMotion
from passage import replay
from statistics import median
def check(rows,cue,breaks=()):
 m=ShortMotion()
 gaps=iter(breaks)
 gap=next(gaps,None);times=[]
 for t,x,d,b,_,c in rows:
  if t<cue:continue
  while gap is not None and t>=gap:
   m.reset();gap=next(gaps,None)
  m.observe(t,b,c)
  if m.triggered:times.append(t)
 return times
print('Short activity replay   |   18 Dec 2026   |   3-second windows')
print('These recordings informed the rule. They cannot establish coverage at every location.')
print('Times start with the walk cue. The signal gives no exact position.')
print('Walk        First short activity    First logged passage')
leads=[];times=[]
for key,(rows,cue) in groups.items():
 h=check(rows,cue)
 bursts=[t for t,start in replay(rows) if start>=cue]
 if h and bursts:
  leads.append(bursts[0]-h[0]);times.append(h[0]-cue)
 print(f'{key:<12}',f'{h[0]-cue:5.1f} s' if h else 'none   ',' '*14,f'{bursts[0]-cue:5.1f} s' if bursts else 'none')
print('Paired walks',len(times),'Median first cue',round(median(times),1),'s. Median lead before passage',round(median(leads),1),'s.')
print('PC = seated check. Room = window containing the reported PC-to-door walk. No separate doorway or landing labels.')
a=b=0
for rows,gaps in streams:
 hits=check(rows,rows[0][0],gaps)
 bursts=list(replay(rows,gaps))
 a+=len(hits)
 b+=sum(not any(-4<=t-start<=24 for _,start in bursts) for t in hits)
print('In',round(sum((r[-1][0]-r[0][0])/60 for r,g in streams),1),'minutes of saved streams,',a,'short signals,',b,'outside a window from 4 seconds before to 24 seconds after a burst onset.')
print('Those extra signals have unknown causes. Short signals are separate from the passage count.')
