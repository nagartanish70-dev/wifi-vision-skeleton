import json,sys,statistics as S
from pathlib import Path
sys.path.insert(0,'.')
from route_match import StairPattern
h=Path('../history')
read=lambda p:json.loads(p.read_text())
walks=[read(p) for p in sorted(h.glob('stairs-*.json'))[:3]]
guides=[read(p) for p in sorted(h.glob('guided-stair-*.json'))[:5]]
def sources():
 for j,g in enumerate(guides):
  yield 'walk'+str(j+1),g['start_unix'],[r+c for r,c in zip(g['rows'],g['counters'])],g.get('gaps',[])
 for p in sorted(h.glob('stair-debug-*.json')):
  d=read(p)
  yield p.stem[-9:],d['start_unix'],d['rows'],d.get('gaps',[])
 for p in sorted(Path('../../work/stair-audit').glob("counters*.json")):
  d=read(p)
  yield p.stem[9:19],d['wall'],d['rows'],[]
def label(t,delay):
 for i,g in enumerate(guides):
  if g['start_unix']+g['cue']<=t-delay and t<=g['start_unix']+g['end']:return i+1
 return '-'
if __name__=='__main__':
 for name,start,r,breaks in sources():
  print(name,round(start,2),round(r[-1][0],2))
  for alt in (False,True):
   m=StairPattern(walks,require_counter=True,relative_driver=alt)
   last=-100
   for t,x,d,b,p,c,*_ in r:
    m.observe(t,(x,d,b),c)
    for delay,base,n,g,f,reason in m.decisions:
     if not g or g<.7 or f<.45 or t-last<1:continue
     v=t-delay
     before=[z for a,_,z in m.rows if 1<v-a<=8 and z is not None]
     after=[(a-v,z-base) for a,_,z in m.rows if 1<=a-v<m.recovery and z is not None]
     print('R' if alt else 'M',label(start+t,delay),round(t,2),base, 'sd',round(S.pstdev(before),2),'gain',round(g,2),'frac',round(f,3),'2+',round(S.mean(z>=2 for a,z in after),2),'bins',[round(S.mean([z for a,z in after if i<=a<i+1] or [-99]),1) for i in range(1,10)])
     last=t
