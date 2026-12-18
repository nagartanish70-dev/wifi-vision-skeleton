from statistics import median
import json
r=json.load(open('work/chair-test.json'))['samples']
def feat(rows):return [median(col) for col in list(zip(*rows))[1:]]
blocks=[feat([row for row in r if i*9+4<=row[0]<i*9+9]) for i in range(8)]
def fit(x):return [[median(col) for col in zip(*x[k::2])] for k in [0,1]]
def pred(model,x):
 a,b=model
 votes=[]
 for u,v,y in zip(a,b,x):
  if abs(u-v)<1:continue
  d=abs(u-y)-abs(v-y)
  if min(abs(u-y),abs(v-y))<=1 and abs(d)>=.5:votes.append(int(d>0))
 return 0 if votes.count(0)>=2 else 1 if votes.count(1)>=2 else None
print(fit(blocks))
for i in range(0,8,2):
 model=fit(blocks[:i]+blocks[i+2:])
 print(i,model,[pred(model,x) for x in blocks[i:i+2]])
print([pred(fit(blocks),x) for x in blocks])
