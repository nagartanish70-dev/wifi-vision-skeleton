from analyze import *
def datasets():
 for p in sorted([*h.glob('pc-control*'),*h.glob('turn-walk*'),*h.glob('guided-*.json'),*h.glob('stair-debug-179775*'),*h.glob('stair-debug-179760428*'),*h.glob('stair-debug-179763*'),*h.glob('spot-check-*')]):
  d=load_record(p)
  lo=d.get('cue',0);hi=d.get('end',1e9)
  if '179775255' in p.name:lo=float((here.parent/'room-filter/start').read_text())-4-d['start_unix'];hi=lo+60
  if '179760428' in p.name:lo=1797604137.7403495-d['start_unix']
  yield p.stem,d,lo,hi
def bins(d,lo,hi):
 q=[];prev=None
 for t,i,drv,b,rx,c,*_ in rows(d):
  if t>hi:break
  if c is None or drv is None or b is None or i is None or q and (t-q[-1][0]>=.65 or c<prev):q=[];prev=c;continue
  if c==prev:continue
  diff=int(bool(q) and b!=q[-1][3])
  prev=c
  q.append((t,i,drv,b,diff))
  while t-q[0][0]>=9:q.pop(0)
  if t<lo or t-q[0][0]<8.6:continue
  f=[r for r in q if t-r[0]<3]
  a=q[:-len(f)]
  if len(f)<18 or len(a)<36:continue
  _,x,y,z,ch=zip(*f)
  _,u,v,w,c0=zip(*a)
  span=lambda a:max(a)-min(a)
  mean=lambda v:sum(v)/len(v)
  yield (t-lo,[round(mean(ch)*100),span(z),span(x),span(y),round(mean(y)-mean(v),1),round(mean(y)-mean(z),1),span(w),span(u),span(v),round(mean(c0)*100),round(mean(x)-mean(u),1),round(mean(x)-mean(z),1),round(mean(z)-mean(w),1)])
if __name__=='__main__':
 for k,d,lo,hi in datasets():
  if k.startswith('guided-'):continue
  ls=list(bins(d,lo,hi))
  if not ls:continue
  print(k, 'max driver shift with flat beacon:',max([r for r in ls if r[1][1]==r[1][6]==0],key=lambda r:r[1][4],default=0))
  if k.startswith('turn-'):
   for t,v in ls:
    if t<16 and t%1<.1:print(round(t,1),*v)
