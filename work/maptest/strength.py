from features import *
def dist(rows,a):
 fresh=[]
 last=None
 for t,_,_,b,_,c in rows:
  if t>a+8:break
  if t<=a-9 or last is not None and last[1]==c:continue
  if last is not None and t>a-8:fresh.append((t,abs(b-last[0])))
  last=b,c
 return [[v for t,v in fresh if a+end-4<t<=a+end] for end in (-4,0,4,8)]
if __name__=='__main__':
 for k,rows,e in parts():
  groups=dist(rows,e[-1])
  print('%7s'%k,e[3]['guess'][:2],*[('%3.0f'%(mean(g)*100)) for g in groups], '|',*[('%3.0f'%(mean(v*v for v in g)*100)) for g in groups], '|',*[('%3d'%sum(v>=2 for v in g)) for g in groups])
