"""Run from this directory with python3 -B study.py. No radio or network access."""
from pathlib import Path
import json,statistics as S,sys,glob,datetime,zipfile,random,itertools,hashlib
root=Path(__file__).resolve().parent
out=root.parent.parent/'outputs'
app=out/'WiFi_Vision_Skeleton'
sys.path.insert(0,str(app))
from route_match import StairPattern,Route
read=lambda p:json.loads(Path(p).read_text())
paths=sorted((out/'history').glob('stairs-*.json'))[:3]
with zipfile.ZipFile(out/'Stair-walks-3.zip') as z:
 assert len(paths)==3 and all(p.read_bytes()==z.read(p.name) for p in paths)
walks=[read(p) for p in paths]
def run(rows,train=walks):
 m=StairPattern(train);ev=[]
 for row in rows:
  t,*v=row
  prev=list(m.dips)
  m.observe(t,v)
  if m.matched:
   for start,b in prev:
    if t-start<m.recovery:break
    after=[y for x,_,y in m.rows if 1<=x-start<m.recovery]
    if not after:continue
    delta=S.mean(after)-b
    frac=sum(y>=b+1 for y in after)/len(after)
    if delta>=.75 and frac>=.65:
     ev.append([start,t,b,len(after),round(delta,3),round(frac,3),sum(a!=b for a,b in zip(after,after[1:])),m.score])
     break
 assert len(ev)==m.count
 return ev
def driver(rows,drop=4,rise=3):
 # Separate hypothesis only. A sharp loss followed by a new, higher level.
 hits=[]
 for i,(t,d) in enumerate(rows):
  if t-rows[0][0]<6 or rows[-1][0]-t<6:continue
  pre=[v for x,v in rows[:i] if 1<=t-x<=6]
  if len(pre)<8 or d>S.median(pre)-drop:continue
  post=[v for x,v in rows[i:] if 1<=x-t<=6]
  if len(post)>=8 and S.median(post)>=S.median(pre)+rise and (not hits or t-hits[-1]>29):hits.append(round(t,2))
 return hits
def join(prefix):
 ds=[read(f) for f in sorted(root.glob(prefix+'-*.json'))]
 assert all(d['link']==walks[0]['link'] for d in ds)
 return [[round(t+(d['wall']-ds[0]['wall']),4),*r] for d in ds for t,*r in d['rows']]
def held(rows):
 return max(round(g[-1][0]-g[0][0],2) for _,it in itertools.groupby(rows,key=lambda x:x[3]) if (g:=list(it)))
def changes(rows):
 return sum(a[3]!=b[3] for a,b in zip(rows,rows[1:]))
def evidence(rows):
 return [(t,d) for t,_,d,*_ in rows]
def latest():
 a=read(root/'first.json')
 state=a['state']; hist=state['history']
 return [(a['t']-state['age']+(h['t']-hist[-1]['t']),h['signal']) for h in hist]
def clock(t):
 return datetime.datetime.fromtimestamp(t,datetime.timezone(datetime.timedelta(hours=5.5))).strftime('%H:%M:%S.%f')[:-3]
def windows(c):
 return [(x[0],y[0],y[4]-x[4],y[5]-x[5]) for x,y in zip([c[0]]+[b for a,b in zip(c,c[1:]) if b[5]!=a[5]],[b for a,b in zip(c,c[1:]) if b[5]!=a[5]]+[c[-1]]) if y[0]-x[0]>1]
def trials(rows):
 above=[x for x in rows if x[0]>=15]
 return {'original':rows, 'reverse':[x for x in rows if x[0]<15]+[[x[0],*y[1:]] for x,y in zip(above,reversed(above))],
 'half rate':rows[::2], 'half rate alt':rows[1::2],
 '2 Hz':[min(rows,key=lambda x:abs(x[0]-i/2)) for i in range(int(rows[-1][0]*2))],
 **{f'driver {shift:+}':[[t,r,d+shift,b] for t,r,d,b in rows] for shift in [-2,1,2,3]},
 **{f'offset {shift:+}':[[t,r+shift,d+shift,b+shift] for t,r,d,b in rows] for shift in [-3,3]},
 'gap 1s at 24s':[x for x in rows if not 23.7<=x[0]<24.7]}
if __name__=='__main__':
 for i,w in enumerate(walks):
  r=w['rows'];print('walk',i+1,'longest hold',held(r),'changes',changes(r),'driver experiment',driver(evidence(r)))
  print('events',run(r),'2 train',run(r,walks[:i]+walks[i+1:]))
  print({k:len(run(v)) for k,v in trials(r).items()})
  print('live first/last',w['monitor'][0],w['monitor'][-1])
 for f in sorted((out/'history').glob('unlabelled-*.json')):
  r=read(f)['rows'];print(f.name,len(r),r[-1][0],run(r),driver(evidence(r)))
 if list(root.glob('ambient*')):
  r=join('ambient');print('ambient',len(r),r[-1][0],run(r),driver(evidence(r)),held(r))
 c=join('counters'); gaps=windows(c)
 print('counter samples',len(c),c[-1][0],'gaps',[(round(x,2),round(y-x,2),a,b) for x,y,a,b in gaps])
 print('counter advance',sum(b[5]!=a[5] for a,b in zip(c,c[1:])),'total stale seconds',sum(y-x for x,y,_,_ in gaps))
 print('counter test',run([b[:4] for a,b in zip(c,c[1:]) if a[4:6]!=b[4:6]]),driver(evidence(c)))
 x=latest();print('latest',clock(x[0][0]),clock(x[-1][0]),'driver experiment',[clock(t) for t in driver(x)])
 for t,v in x:
  if v<=-69:
   print(clock(t),v,*[S.median([b for a,b in x if 1<=f*(a-t)<=6]) for f in [-1,1]])
 for f in sorted((out/'history').glob('walk-followup*'))+[root.parent/'stairs-review'/'current.json']:
  d=read(f);r=d.get('driver_history',d.get('history'));print(f.name,driver([(a['t'],a['signal']) for a in r]))

def replay_holds(rows,phase):
 # Stress test, not a reconstruction. In each 15 s cycle, update for 5 s then hold the last value for 10 s.
 out=[]; last=None
 for t,x,d,b in rows:
  if last is None or (t+phase)%15<5:last=b
  out.append([t,x,d,last])
 return out
def compare():
 from collections import Counter
 c=join('counters')
 m=StairPattern(walks)
 gates=Counter();results=Counter();repeats=0;queued=0
 for a,b in zip(c,c[1:]):
  if a[4:6]==b[4:6]: continue
  m.observe(b[0],b[1:4])
  gates[m.gate]+=1
  if m.gate=='dip queued':
   queued+=1
   if b[5]==a[5]:repeats+=1
  for check in m.decisions:results[check[-1]]+=1
 return gates, results, repeats, queued
if __name__=='__main__':
 print('counter gates',compare())
 for w in walks:
  print('sensitivity to hypothetical holds', [int(bool(run(replay_holds(w['rows'],phase)))) for phase in range(15)])

def alt(drop,rise):
 full=[driver(evidence(w['rows']),drop,rise) for w in walks]
 guided=sum(any(t>=15 and t+6<=w['end'] for t in hits) for w,hits in zip(walks,full))
 earlier=[read(f)['rows'] for f in sorted((out/'history').glob('unlabelled-*.json'))]
 other=sum(len(driver(evidence(r),drop,rise)) for r in earlier+[join('ambient')])
 return [drop,rise,guided,len(driver(latest(),drop,rise)),other]
if __name__=='__main__':
 for d,g in [(4,3),(3,1),(2,1),(1,1)]:print('driver rule',alt(d,g))
