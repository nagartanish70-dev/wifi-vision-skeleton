from explore import *
for lab,t,b,rise,r in data():
 z=[round(features(rise+a-2,rise+a,r)[0]*100) for a in range(-8,9,2)]
 rr=lambda i,j:round(features(rise+i,rise+j,r)[0]*100)
 print('%6s'%lab, ' '.join('%3d'%v for v in z),'| %3d %3d %3d %3d %3d'%(rr(-8,-4),rr(-4,0),rr(0,4),rr(4,8),rr(-4,0)-rr(0,4)))
