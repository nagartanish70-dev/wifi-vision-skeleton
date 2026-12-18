import json,glob,collections,statistics
def latest(k):return json.load(open(sorted(glob.glob('outputs/chair-'+k+'-*.json'))[-1]))
r=latest('live'); a=latest('accuracy')
def score(blocks):
 totals=collections.Counter()
 results=[]
 for i,block in enumerate(blocks):
    label=['Sitting','Standing'][i%2]
    results.append(block[-1][1])
    for (t,p),end in zip(block,[b[0] for b in block[1:]]+[9]):
        totals['correct' if p==label else 'unknown' if p=='Uncertain' else 'wrong']+=max(0,min(9,end)-max(4,t))
 print(results, [sum(x==['Sitting','Standing'][i%2] for i,x in enumerate(results) if i%2==k) for k in range(2)],{k:round(v,2) for k,v in totals.items()})
for key in [2,3]:score([[(z[0],z[key]) for z in b] for b in a['holds']])
print(len(r['rows']),max(y[0]-x[0] for x,y in zip(r['rows'],r['rows'][1:])))
for key in [2,4]:score([[(z[0]-start,z[key]) for z in r['rows'] if start<=z[0]<start+9] for start in r['bounds']])
for start in r['bounds']:
 b=[z for z in r['rows'] if start+4<=z[0]<start+9]
 print(statistics.median(x[5] for x in b),collections.Counter(x[3] for x in b))
