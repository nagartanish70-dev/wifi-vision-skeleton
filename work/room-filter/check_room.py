from analyze import *
import urllib.request as u
root='http://127.0.0.1:8765'
if len(sys.argv)==1:
 r=json.load(u.urlopen(u.Request(root+'/api/stairs/save',data=b'{}',headers={'Content-Type':'application/json','Origin':root})))
 print(r)
 file=r['file']
else:file=sys.argv[1]
d=json.loads((h/file).read_text())
t0=float((here/'start').read_text())-4
print('begin',stamp(d,t0-d['start_unix']),'end',stamp(d,d['rows'][-1][0]),'gaps',d['gaps'])
analyze(d,lo=t0-d['start_unix']-3,step=4)
p=Passage()
rates=[]
for t,i,drv,b,rx,c,*_ in d['rows']:
 p.observe(t,b,c)
 if t0<=t+d['start_unix']<t0+60:rates.append(p.rate or 0)
print(len(rates),'peak',max(rates))
print('room log',sum(t0<=json.loads(x)['time_ns']/1e9<t0+60 for x in (h/'room-alerts.jsonl').read_text().splitlines()))
