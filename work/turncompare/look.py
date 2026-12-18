from evaluate_recovery import *
from passage import Passage
turns=[read(p) for p in sorted(HISTORY.glob('turn-walk-*.json'))]
link=turns[-1]['link']
sources=sorted(HISTORY.glob('stair-debug-*.json'))+sorted((HISTORY.parent.parent/'work/stair-audit').glob('counters-*.json'))
streams=continuous(sources,link)
def one(d):
 return [(r[0]-d['cue'],*r[1:4],*c) for r,c in zip(d['rows'],d['counters'])]
def analyze(rows):
 p=Passage()
 for t,_,_,v,_,n in rows:
  p.observe(t,v,n)
  if p.fresh!=t:continue
  bins=[[ch for at,ch in p.changes if i*4<=t-at<(i+1)*4] for i in (4,3,2,1,0)]
  a,b,c,d,e=[sum(q)/max(len(q),1) for q in bins]
  yield p,t,a,b,c,d,e,[len(q) for q in bins]
if __name__=='__main__':
 print(len(streams),sum(r[-1][0]-r[0][0] for r,g in streams)/60)
 for data in turns:
  w=[];last=0
  for p,t,a,b,c,d,e,counts in analyze(one(data)):
   if t<0:continue
   if p.short.triggered:print('short',round(t,2))
   if t-last>=1:
    print(round(t,1),*[round(x*100) for x in [a,b,c,d,e,(b+c)/2,(d+e)/2]])
    last+=1
   if min(counts[1:])>=24:w.append((t,(b+c)/2,(d+e)/2,min(d,e)))
  print('max w quiet',max((x[2],x[0]) for x in w if x[1]<=.12),'min w peak',min(((x[1],x[0]) for x in w if x[2]>=.35 and x[3]>=.25), default=None))
