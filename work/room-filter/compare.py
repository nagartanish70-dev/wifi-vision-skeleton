from analyze import *
def measure(d,start=0,stop=1e6):
 p=Passage()
 levels=[];first=seen=None;peaks=[0]*7;out=[]
 for r in rows(d):
  t,i,drv,b,rx,c,*_=r
  if t>stop:break
  if c!=p.counter:levels.append([t,i,drv,b])
  p.observe(t,b,c)
  if t<start or p.rate is None:continue
  x,y,z=zip(*[s[1:] for s in levels[-100:] if t-s[0]<8])
  v=[p.rate,max(x)-min(x),max(y)-min(y),max(z)-min(z),round(st.pstdev(x),2),round(st.pstdev(y),2),round(st.pstdev(z),2)]
  peaks=list(map(max,peaks,v))
  if (p.early_until or p.rising or p.gradual_at) and not first:first=v
  if p.rising and not seen:seen=v
  if p.matched:
   out.append((first,seen,v));first=seen=None
 return peaks,out
if __name__=='__main__':
 for path in sorted([*h.glob('guided-*.json'),*h.glob('pc-control-*'),*h.glob('turn-walk-*'),*h.glob('stair-debug-17976330*'),*h.glob('stair-debug-179763257*'),*h.glob('stair-debug-179775243*'),*h.glob('stair-debug-179775255*'),*h.glob('stair-debug-179760428*')]):
  d=load_record(path);t0=d.get('cue',0);end=1e6
  if '179775255' in path.name:t0=float((here/'start').read_text())-4-d['start_unix'];end=t0+60
  if '179760428' in path.name:t0=1797604137.7403495-d['start_unix']
  peak,hit=measure(d,t0,end);print(path.name[:22],hit or peak)
