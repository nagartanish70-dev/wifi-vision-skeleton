import glob,json,statistics as s,sys
from pathlib import Path
sys.path.insert(0,'.')
w=[json.load(open(p)) for p in sorted(glob.glob('../history/stairs-*.json'))[:3]]
sets=[]
for f in sorted(glob.glob('../history/guided-stair-*.json'))[:3]:
 d=json.load(open(f));r=[x+list(y) for x,y in zip(d['rows'],d['counters'])];sets.append(r)
 for j in [2,3]:
  print(j,[round(s.mean(x[j] for x in r if i<=x[0]<i+2),1) for i in range(1,int(d['end']),2)])
for f in sorted(glob.glob('../history/stair-debug-*.json'))[:2]:
 d=json.load(open(f));sets.append(d['rows']);print(f,d['rows'][-1][0])
for f in sorted(glob.glob('../../work/stair-audit/counters*')):
 sets.append(json.load(open(f))['rows'])
src=Path('route_match.py').read_text()
for name,driver,sd in [('current','driver>base+1','.5'),('driver relative','driver>median(d for at,d,v in self.rows if 1<t-at<=8 and v is not None)','.5'),('without driver','False','.5'),('without stability','driver>base+1','100'),('without both','False','100'),('relative, looser','driver>median(d for at,d,v in self.rows if 1<t-at<=8 and v is not None)','1')]:
 ns={};exec(src.replace('driver>base+1',driver).replace('pstdev(before)>.5','pstdev(before)>'+sd),ns)
 result=[]
 for j,r in enumerate(sets):
  m=ns['StairPattern'](w,require_counter=True);n=0;h=[]
  for x in r:
   m.observe(x[0],x[1:4],x[5])
   if m.matched:h.append(round(x[0]-(15 if j<3 else 0),1))
  result.append(h)
 print(name,result)
live=json.load(open('../history/stair-debug-1797595406188752095.json'))
print('live begins',live['start_unix'])
sets.append(live['rows'])
for r in sets:
 z=[(b[0],b[3]) for a,b in zip(r,r[1:]) if b[5]>a[5]]
 events=[]
 for i,(t,b) in enumerate(z):
  before=z[max(i-260,0):i+1]
  if t<17:continue
  gs=[[v for at,v in before if l<=t-at<h] for l,h in [(11,17),(4,10),(0,3)]]
  if any(len(g)<n for g,n in zip(gs,[30,30,15])):continue
  a,b,c=map(s.mean,gs)
  if s.pstdev(gs[0])<=.55 and b-a>=.9 and b-c>=.75 and abs(c-a)<=.75 and (not events or t>events[-1][0]+29):
   events.append((round(t,1),round(a,2),round(b,2),round(c,2)))
 print('rise return',events)
