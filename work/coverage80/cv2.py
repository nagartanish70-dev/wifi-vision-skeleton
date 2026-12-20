from audit import *
from walk_signal import WalkSignal
from statistics import fmean
def trial(self,t,history,p,warning):
 original(self,t,history,p,warning)
 if (len(self.scores)<7 or t-self.scores[0][0]<.6 or not p.short.detected
     or p.cooling(t) or not p.short.triggered ):return
 if min(s for _,s in self.scores)>=1.0:
  self.support=t
original=WalkSignal.observe
import route_cue
from walk_signal import windows,train
debug=sorted([load_record(f) for f in h.glob('stair-debug*')],key=lambda d:d['start_unix'])
sets=[]
for path in sorted([*h.glob('guided-*'),*h.glob('pc-control-*')]):
 d=load_record(path);pc=path.name.startswith('pc-')
 pos=[];neg=[]
 for t,v in list(windows(d))[::4]:
  if pc or t<d['cue']:neg.append(v)
  elif d['cue']+2.5<=t<d['end']-2:pos.append(v)
 sets.append((path,d,pos,neg))
for path,d,_,_ in sets:
 if path.name.startswith('pc'):continue
 w=train(*[[v for ds in sets if ds[0]!=path for v in ds[k]] for k in (2,3)])
 route_cue.load_weights=lambda link:w
 raw=prefill(d,debug)
 stats=[]
 for fn in [original,trial]:
  WalkSignal.observe=fn
  r=[(t-d['cue'],a) for t,a,m,ready in replay(raw) if ready and 0<=t<=d['end']]
  stats.append([round(min(t for t,a in r if t>=0 and a),2),sum(a for t,a in r if t<0),sum(a for t,a in r if t>=0)])
 print(path.name[:23],*stats,flush=True)
