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
WalkSignal.observe=trial
audit()
