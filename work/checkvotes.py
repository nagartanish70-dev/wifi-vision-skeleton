exec(open('../../work/replay-empty.py').read().split('for reference')[0])
from chair_lab import *
m=PatternMonitor(pat,empty)
def score(x):
 votes=weight=0
 for (a,b,scale),v in zip(m.model,x):
    w=min(2,abs(a-b)/scale)
    if w<.5:continue
    votes+=w*max(-1,min(1,(abs(v-a)-abs(v-b))/scale))
    weight+=w
 return round(100*votes/weight)
for i,b in enumerate(pat['blocks']):
 print(i,pat['labels'][i],*[score(describe([r for r in b if t-4<=r[0]<t])) for t in [4,4.5,5,5.5,6,6.5,7,7.5,8]])
print(m.model)
def short(b,t):
 return describe([[r[0]*2.5,*r[1:4]] for r in b if t-1.6<=r[0]<t for _ in []]) if False else [median(r[k] for r in b if t-1.6<=r[0]<t) for k in (1,2,3)]
for i,b in enumerate(pat['blocks']):
 print(i,pat['labels'][i],*[int(median(short(b,t))) for t in [2,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8]])
