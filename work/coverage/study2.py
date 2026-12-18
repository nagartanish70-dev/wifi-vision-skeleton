from probe import *
thresholds=[(.4,.25,2),(.35,.2,3),(.42,.25,2),(.45,.25,2)]
def test(rows,cue,n):
 z=[[] for _ in thresholds];lasts=[-100]*len(z)
 for t,r,h,v in calc(rows,cue,n):
  for i,(x,y,a) in enumerate(thresholds):
   if r>=x and h>=y and v>=a:
    if t-lasts[i]>4:z[i].append(t+cue)
    lasts[i]=t
 return z
for n in (2,3):
 for k,(rows,cue) in groups.items():
  z=test(rows,cue,n)
  print(n,k,*[round(x[0]-cue,1) if x else '-' for x in z])
 from evaluate_passage import replay
 total=Counter();isol=Counter()
 for rows,gaps in streams:
  hits=list(replay(rows,gaps))
  for i,alerts in enumerate(test(rows,rows[0][0],n)):
   total[i]+=len(alerts);isol[i]+=sum(not any(-4<=at-onset<=24 for t,onset in hits) for at in alerts)
 print('total',total,'isolated',isol)
