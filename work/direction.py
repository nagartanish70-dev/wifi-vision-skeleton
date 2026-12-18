import json,statistics as st
for f in ['outputs/chair-test.json','outputs/chair-retest-1797446398.json']:
 r=json.load(open(f))['samples']
 changes=[]
 for step in range(1,8):
  t=9*step
  before=[x[2] for x in r if t-4<=x[0]<t]
  after=[x[2] for x in r if t+4<=x[0]<t+9]
  changes.append(round(st.mean(after)-st.mean(before),2))
 print(f,changes)
