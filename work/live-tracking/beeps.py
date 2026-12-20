import json,sys,datetime
sys.path.insert(0,'.')
from passage import Passage
from route_cue import RouteCue,span
from live_motion import LiveMotion
from walk_compare import SignalTimeline
d=json.load(open('../history/stair-debug-1797773980244766929.json'))
def ts(t):return datetime.datetime.fromtimestamp(d['start_unix']+t).strftime('%H:%M:%S.%f')[:-3]
print(ts(0),d['gaps'])
p=Passage();m=LiveMotion();r=RouteCue(d['link']);l=SignalTimeline()
last=None
for t,i,y,b,rx,c,*_ in d['rows']:
 p.observe(t,b,c)
 r.observe(t,(i,y,b),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None,p)
 m.observe(t,(i,y,b),c)
 l.observe(t,p,r.state(t),m.active)
 flags=(m.active,r.state(t),l.warning,p.matched)
 if flags!=last or any(flags):
  q=m.samples
  _,a,f,g=zip(*q)
  ch=sum(k!=j for k,j in zip(g,g[1:]))
  print(ts(t),flags,'3/8s',p.short.rate,p.rate,'short',ch,len(g)-1,m.rate,'spans',span(a),span(f),span(g),'last',i,y,b,'rx',rx,'bc',c)
  if flags!=last and any(flags):print([(ts(v)[3:],*z) for v,*z in q])
 last=flags
