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
counts=[0,0]; intervals=set()
for path in sorted(h.glob('stair-debug*')):
 d=load_record(path); start=d['start_unix']
 control=None
 if '179775255' in path.name: control=float(Path('../../work/room-filter/start').read_text())-4
 if '179760428' in path.name: control=1797604137.7403495
 WalkSignal.observe=original
 old=list(replay(d))
 WalkSignal.observe=trial
 new=list(replay(d))
 diff=[t for (t,x,m,r),(_,y,n,_) in zip(old,new) if x!=y]
 if diff:print(path.name[:22],len(diff),flush=True)
 intervals.update(int(start+t) for t in diff)
 if control:
  print('control',control,[sum(a for t,a,_,_ in trace if control<=start+t<control+60) for trace in (old,new)],flush=True)
print('seconds affected',len(intervals))
