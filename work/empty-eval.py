import json,glob,sys
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from chair_lab import *
pat=json.load(open('outputs/chair-pattern-1797447903.json'))
empty=json.load(open(sorted(glob.glob('outputs/chair-empty-*.json'))[-1]))
assert pat['link']==empty['link']
def show(v):return ' '.join(str(round(k,1)) for k in v)
occupied=[describe([r for r in b if 4<=r[0]<8]) for b in pat['blocks']]
away=[describe(b) for b in empty['blocks']]
scale=[2,3,.8,2,3,.5,2,3,.5,1,1]
def dist(x,y):return (sum(((i-j)/k)**2 for i,j,k in zip(x,y,scale))/len(x))**.5
for i,x in enumerate(occupied+away):
 e=sorted(dist(x,y) for y in away[:8] if y is not x)
 o=sorted(dist(x,y) for y in occupied[:6] if y is not x)
 print(i,pat['labels'][i] if i<12 else 'away',show(x),'|',*[round(z,2) for z in (e[0],e[1],o[0],o[1])])
