from windows import *
def segments(d,lo,hi):
 marks={}
 for t,v in bins(d,lo,hi):
  r,zb,xi,yd,dy,yz,wb,ui,vd,r0,di,xz,dz=v
  tests={'flat':r==0 and wb==0 and zb==0 and dz==0 and dy>=2 and yz>=2 and xi>=5 and di>=.5,
         'burst':r>=30 and zb>=3 and xi>=7 and yd>=3,
         'cont':r>=20 and zb>=2 and xi>=6 and yd>=2}
  for key,ok in tests.items():
   if not ok: continue
   lst=marks.setdefault(key,[])
   if not lst or t-lst[-1][-1]>.35:lst.append([round(t,1)]*2)
   lst[-1][-1]=round(t,1)
 return {k:[z for z in v if z[1]-z[0]>=.3] for k,v in marks.items()}
if __name__=='__main__':
 for k,d,lo,hi in datasets():
  if k.startswith('guided'):continue
  print(k,segments(d,lo,hi))
