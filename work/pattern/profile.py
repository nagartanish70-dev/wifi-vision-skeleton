from moderate_run import *
def prof(r,t):
 vals=series(r)
 def rates(x):
  q=[s[-1] for s in vals if x<=s[0]<x+2]
  return round(100*S.mean(q)) if q else -1
 print(' '.join('%3d'%rates(t+k) for k in range(-26,10,2)))
for j,g in enumerate(guides,1):
 s=g['start_unix']; print(j)
 for r,br in streams:
  if r[0][0]<s<=r[-1][0]:prof(r,s)
 prof(rows(g),g['cue']+20)
