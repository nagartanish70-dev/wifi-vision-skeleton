from study import *
from statistics import median
def scan(rows,gaps,cue=0):
 m=Passage()
 out=[]; notices=[]
 gaps=iter(gaps);gap=next(gaps,None)
 prev=False
 for t,_,_,b,_,n in rows:
  while gap is not None and gap<=t:
   m.reset(); gap=next(gaps,None)
  m.observe(t,b,n)
  early=m.early_at is not None and m.early_at-4>=cue
  if early and not prev:notices.append(t)
  prev=early
  if m.matched and m.burst_start>=cue:
   out.append((t,m.early_lead,m.rise_lead))
 return notices,out
leads=[]
print('Passage replay | local PC time | direction independent')
print('Times in seconds from the start cue. Alerts describe Wi-Fi changes only.')
print('Walk      Early cue   Sustained    Burst logged')
for k,g in [*gs.items(),*[('PC',read(p)) for p in HISTORY.glob('pc-control-*.json')]]:
 cue=g['cue']
 warn,hits=scan([(*r,*c) for r,c in zip(g['rows'],g['counters']) if r[0]<=g['end']],[t for t,_ in g['gaps']],cue)
 if hits:
  t,lead,rise=hits[0]
  if lead is not None:leads.append(lead)
  print(f"{k:8} {str(round(t-lead-cue,1)) if lead else '—':>9} {t-rise-cue:>10.1f} {t-cue:>12.1f}")
 else: print(k,'alerts',len(warn),'bursts',len(hits))
print('Early warning before burst on',len(leads),'walks. Median lead',median(leads),'seconds.')
print('These recordings were used during development.')
print('Continuous signal snapshots, including overlap with walks above')
N=H=F=0
for rows,gaps in streams:
 warn,hits=scan(rows,gaps)
 N+=len(warn);H+=len(hits);F+=sum(not any(0<=t-w<=16 for t,_,_ in hits) for w in warn)
 for t,lead,rise in hits:
  if t>1797602000: print(datetime.fromtimestamp(t).strftime('%T'),'early lead',lead,'sustained lead',rise)
print('Across',round(sum((r[-1][0]-r[0][0])/60 for r,g in streams),1),'minutes:',N,'early cues,',F,'without a burst within 16 seconds,',H,'bursts.')
print('Only the 90-second seated control is labelled as still. False alarm rate in ordinary use is unknown.')
