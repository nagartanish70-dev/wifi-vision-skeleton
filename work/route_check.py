import sys,json,glob
sys.path.insert(0,'.')
from route_match import Route
from radio import Sample
from chair import key_for
r=json.load(open(glob.glob('../history/stairs-*.json')[0]))
r['link']=key_for('example')
def run(rows):
 m=Route(r)
 for t,x,a,b in rows:
    m.feed(t,Sample([a],a,'dBm','example','',2,instant_signal=x,average_signal=a,beacon_signal=b))
 return m.count, round(max([v for t,v in m.history] or [0]),2), list(m.events)
for shift in [0,.1,.2,.3,.4]:
 samples=[min(r['rows'],key=lambda v:abs(v[0]-t)) for i in range(96) if (t:=i/2+shift)<r['end']]
 print(shift,run(samples),run([[x[0],*y[1:]] for x,y in zip(samples,reversed(samples))]))
print('full',run(r['rows']))
print('still',run([[15*i+x[0],*x[1:]] for i in range(4) for x in r['rows'] if x[0]<15]))
