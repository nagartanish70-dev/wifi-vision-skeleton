from features import *
def timing(rows,a):
 vals=[]; prev=None
 for t,_,_,b,_,c in rows:
  if t>a+8:break
  if t<=a-9 or prev is not None and prev[0]==c:continue
  if prev and t>a-8:vals.append((t-a,b,abs(b-prev[1])))
  prev=(c,b)
 def center(pairs):
  return sum(t*w for t,w in pairs)/sum(w for t,w in pairs)
 return [center([(t,x**k) for t,b,x in vals if -4<t<=4]) for k in [1,2]]+[center([(t,x**k) for t,b,x in vals]) for k in [1,2]]+[center([(t,pstdev(b for dt,b,x in vals if t-1<dt<=t+1)**k) for t in range(-6,8)]) for k in [1,2]]
if __name__=='__main__':
 for k,rows,e in parts():
  print('%7s'%k,e[3]['guess'][:2],*['%5.2f'%v for v in timing(rows,e[-1])])
