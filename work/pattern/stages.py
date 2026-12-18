from bursts import *
def profile(r):
 z=series(r)
 for rate,t in peaks(r):
  if rate<.27:continue
  target=next((str(i) for i,s,e in ranges if s<=t<=e),'-')
  summary=[]
  for a,b in [(-20,-10),(-8,0),(0,6),(6,12)]:
   q=[y for y in z if a<y[0]-t<=b]
   if len(q)<24: summary.append(' '*21);continue
   v=[S.mean(y[j] for y in q) for j in (3,2,1,9)]
   summary.append('%4.1f %4.1f %4.1f %2d'%(v[0],v[1],v[2],100*v[-1]))
  print(ts(t),target,' | '.join(summary))
for r,_ in streams:profile(r)
