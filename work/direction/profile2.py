from explore import *
ds=list(data())
for lab,t,b,rise,r in ds:
 print('%6s'%lab,end=' | ')
 for j in [0,1,2,6]:
  print(' '.join('%3d'%round(features(rise+a-4,rise+a,r)[j]*(100 if j<2 else 10)) for a in range(-12,9,4)),end=' | ')
 print()
