import json,statistics as st,glob
files=['outputs/chair-test.json',*glob.glob('outputs/chair-retest*.json'),'outputs/chair-latest.json']
def vec(x):
 a,b,c=zip(*(r[1:] for r in x))
 return [*map(st.mean,(a,b,c)),*map(st.pstdev,(a,b,c)),st.mean(i-j for i,j in zip(b,c)),st.mean(abs(i-j) for i,j in zip(b,c)),st.mean(abs(i-j) for i,j in zip(a,b)),st.mean(abs(i-j) for i,j in zip(a,c))]
D=[]
for f in files:
 rows=json.load(open(f))['samples']
 for i in range(8):
  x=[r for r in rows if 9*i+4<=r[0]<9*i+9]
  D.append(vec(x))
  print(i,'sit' if i%2==0 else 'up ',*[round(z,1) for z in D[-1]])
 print()
def knn(x, data,k):
 def dist(y):
  return sum((x[i]-y[i])**2 for i in col)**.5
 near=sorted((dist(y),label) for y,label in data)
 if near[0][0]<.01:near=[(d,l) for d,l in near if d<.01]
 else:near=near[:k]
 weights=[sum(1/(.25+d) for d,l in near if l==j) for j in [0,1]]
 p=weights[1]/sum(weights)
 return ('?' if abs(p-.5)<.07 else str(int(p>.5)))
for col in [[0,1,2,3,4,5],[3,4,5,6,7,8,9],[3,4,5],[0,3,4,5,7,8,9],list(range(10))]:
 for k in [3,5,7]:
  print(col,k,end=' ')
  for group in [2,8]:
   a=''.join(knn(x,[(y,j%2) for j,y in enumerate(D) if j//group!=i//group],k) for i,x in enumerate(D))
   print(a, sum(int(t==str(i%2)) for i,t in enumerate(a)),a.count('?'),end=' ')
  print()
