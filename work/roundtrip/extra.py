from show import *
for prefix,at in [('stair-debug-1797601487',236.05),('stair-debug-1797602087',112.17),('turn-walk-179775505',11.86)]:
 d=load_record(next(h.glob(prefix+'*')))
 print(prefix,stamp(d,d.get('cue',0)+at))
 for t,v in bins(d,d.get('cue',0),1e6):
  if at-1.1<=t<=at+.8 and t%.2<.1:print(round(t,1),*v)
