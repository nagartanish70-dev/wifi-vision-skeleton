from candidates import *
from route_match import StairPattern
def check(tr,rows):
 m=StairPattern(tr)
 for t,*v in rows:m.observe(t,v)
 return [round(t,2) for t,s in m.events]
for i,r in enumerate(ds):
 tr=ds[:i]+ds[i+1:]
 print(i+1,'two',*[check(tr,control(r,k)) for k in ['forward','reverse','quiet']],'all',check(ds,r['rows']))
 print('decimated',[check(tr,sample(r['rows'],j/10)) for j in range(5)])
for p in Path('../history').glob('unlabelled-*.json'):
 amb=json.load(open(p))['rows'];print(p,len(amb),check(ds,amb))
