from show import *
for k,d,lo,hi in datasets():
 if not k.startswith('turn-walk-179775'):continue
 for t,v in bins(d,lo,hi):
  if t%.5<.1:print(k[:17],round(t,1),*v)
