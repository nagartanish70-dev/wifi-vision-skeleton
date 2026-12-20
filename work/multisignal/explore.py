import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
from signal_match import *
import json
from turn_walk import report
def fit():
 pos=[];neg=[]
 for path in sorted([*h.glob('guided-*'),*h.glob('pc-control-*')]):
  d=load_record(path)
  for t,v in list(windows(d))[::4]:
   if path.name.startswith('pc-') or t<d['cue']:neg.append(v)
   elif d['cue']+2.5<=t<d['end']-2:pos.append(v)
 m=train(pos,neg)
 print(len(pos),len(neg),[round(a,2) for a in m])
 return m
def signals(d):
 return dict(d,rows=[r[:4] for r in d['rows']],counters=[r[4:6] for r in d['rows']]) if 'counters' not in d else d
def stats(r):
 r=sorted(r)
 if not r:return []
 return [round(r[int(x*(len(r)-1))],1) for x in (0,.25,.5,.75,.95,1)]
if __name__=='__main__':
 model=fit()
 Path(__file__).with_name('weights.json').write_text(json.dumps(model))
 for name,d,lo,hi in datasets():
  if not name.startswith(('turn','pc-','stair-debug-179775255','stair-debug-179760428','spot')):continue
  pairs=[(t-lo,score(model,v)) for t,v in windows(signals(d)) if lo<=t<=hi]
  if name.startswith('turn'):
   r=report(d)
   print(name[:20],r['direction'])
   for a,b in zip(r['point_times'],r['point_times'][1:]):
    print(round(a,1),stats([v for t,v in pairs if a<=t<b]))
  else:print(name[:23],stats([v for t,v in pairs]))
