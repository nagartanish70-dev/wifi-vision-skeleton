from explore import *
for lab,t,b,rise,r in data():
 x,y,z=[features(rise+i,rise+j,r)[0] for i,j in ((-4,0),(0,4),(4,8))]
 print('%6s'%lab,*[round(v,2) for v in (x,y,z,x-y,y-z)],'up' if x-y>=.1 and y>=.2 else 'down' if y-x>=-.05 and y-z>=.2 else 'unknown')
