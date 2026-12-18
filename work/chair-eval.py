import json,sys,statistics as st,glob
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from chair import *
def metrics(x):
 a,b,c=zip(*(r[1:] for r in x))
 return [*map(st.mean,(a,b,c)),*map(st.pstdev,(a,b,c)),st.mean(j-k for j,k in zip(b,c)),st.mean(abs(j-k) for j,k in zip(b,c)),st.mean(abs(j-k) for j,k in zip(a,b)),st.mean(abs(j-k) for j,k in zip(a,c))]
for f in ['outputs/chair-test.json',*glob.glob('outputs/chair-retest*.json')]:
 r=json.load(open(f))['samples']
 for i in range(8):
  x=[row for row in r if i*9+4<=row[0]<i*9+9]
  print(i,'s' if i%2==0 else 't',*[round(v,2) for v in metrics(x)])
 print()
for f in ['outputs/chair-test.json',*glob.glob('outputs/chair-retest*.json')]:
 r=json.load(open(f))['samples']
 for i in range(8):
  x=[row for row in r if i*9<=row[0]<i*9+9]
  print(i,[round(metrics(x[k-10:k])[4],2) for k in range(14,len(x)+1)])
