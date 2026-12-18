from study import *
def candidate(q,a,v):
 bins=[[] for _ in range(6)]
 for at,x in q:
  dt=at-a
  if -4<dt<=8:
   for i in range(6):
    if dt<=-2+2*i:bins[i].append(x);break
 if min(map(len,bins))<12:return 'unclear'
 early,mid,late=[mean(bins[i]+bins[i+1]) for i in (0,2,4)]
 if v=='down' and mean(bins[5])>.15:return 'unclear'
 if v=='unclear' and min(mean(bins[i]) for i in [0,1])>=.40 and early>=.5 and mid>=.2 and early-max(mid,late)>=.15:return 'up'
 return v
def ev(rows,gaps,cue):
 for onset,_,t,r,z,a in track(rows,gaps):
  if onset>=cue:return (r['guess'],candidate(z,a,r['guess']))
 return ('none','none')
if __name__=='__main__':
 for k,(_,_,_,r,z,a) in observed():
  new=candidate(z,a,r['guess'])
  if new!=r['guess']:print(k,r,new)
 d=read(HISTORY/'stair-debug-1797602201181793395.json')
 for t,expected in [(1797602121.6,'down'),(1797602170.71,'up')]:
  gs['return-'+expected]=dict(rows=[row[:4] for row in d['rows'] if -35<=d['start_unix']+row[0]-t<=10],counters=[row[4:6] for row in d['rows'] if -35<=d['start_unix']+row[0]-t<=10],gaps=[],cue=0)
 for k,g in gs.items():
  rows=[(*r,*c) for r,c in zip(g['rows'],g['counters'])]
  truth='up' if 'up' in k else 'down'
  total=[Counter(),Counter()]
  for seed in range(40):
   rng=Random(seed)
   for ctr,pred in zip(total,ev([r for r in rows if rng.random()>=.1],[],g['cue'])):
    ctr['ok' if pred==truth else 'bad' if pred in ('up','down') else '?']+=1
  print(k,[[c[s] for s in ['ok','bad','?']] for c in total])
