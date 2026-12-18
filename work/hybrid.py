import statistics as st,glob,json,sys
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from chair import *
records=[json.load(open(p))['samples'] for p in ('outputs/chair-test.json',*glob.glob('outputs/chair-retest*.json'))]
cut=train_change(records[0])[0]
for n in [10,8,7,6,5]:
 for r in records:
  g=[classify_change(cut,pstdev(x[2] for x in r[max(0,j-n+1):j+1])) if j>=n-1 else None for j in range(len(r))]
  old=[classify_change(cut,pstdev(x[2] for x in r[max(0,j-9):j+1])) if j>=9 else None for j in range(len(r))]
  g=[v if j and v is not None and g[j-1]==v else old[j] for j,v in enumerate(g)]
  delays=[];final=[];errors=0;flips=0
  for i in range(8):
   x=[(z[0]-9*i,y) for z,y in zip(r,g) if i*9<=z[0]<i*9+9]
   final.append(x[-1][1])
   if i:delays.append(round(next((t for j,(t,y) in enumerate(x[:-1]) if y==x[j+1][1]==i%2),9),2))
   errors+=sum(t>=5 and y==1-i%2 for t,y in x)
   flips+=sum(x[j][1]!=x[j-1][1] for j in range(1,len(x)))
  print(n,final,delays,st.median(delays),errors,flips)
