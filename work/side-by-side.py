import json,glob
p=sorted(glob.glob('outputs/Chair-accuracy*.json'.lower()))[-1]
print(p)
rows=json.load(open(p))['holds']
for col in (3,2):
 print('old' if col==3 else 'new')
 for phase in [0,1]:
  target=['Sitting','Standing'][phase]
  count=[0]*3;seconds=[0]*3
  for hold in rows[phase::2]:
   def cls(v):return 0 if v==target else 1 if v=='Uncertain' else 2
   count[cls(hold[-1][col])]+=1
   for x,y in zip(hold,hold[1:]+[[9]]):
    seconds[cls(x[col])]+=max(0,min(9,y[0])-max(4,x[0]))
  print(target,count,[round(t,3) for t in seconds])
