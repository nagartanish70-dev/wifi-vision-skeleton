exec(open('../../work/verify_pairs.py').read().split('for omit')[0])
import hand_combined as hc,glob
rr=[json.load(open(f)) for f in sorted(glob.glob('../hand-*.json'))]
mod=hc.combine(rr)
print(mod['hits'],mod['false'],mod['passed'])
def replay(rows,model):
 m=monitor()
 c=collections.Counter()
 for row in rows:
    m.feed(row[0],row[1:4])
    g=m.guess(row[0])
    h=hc.estimate(model,m.rows)
    c['hand' if h=='right' and g[0]=='Sitting' else g[0]]+=1
 return c,g,h
for i,r in enumerate(rr):
 tr=hc.fit(hc.extract(rr[1-i]))
 m=monitor()
 for j,(l,b) in enumerate(zip(r['labels'],r['blocks'])):
    for row in b:m.feed(j*(6 if i==0 else 3)+row[0],row[1:4])
    h=hc.estimate(tr,m.rows)
    if l=='right' or h=='right':print(i,j,l,h,m.guess(m.rows[-1][0]))
for b in blocks: print(replay(b,mod)[0])
import itertools
def runs(rows,model):
 m=monitor()
 a=[]
 for row in rows:
    m.feed(row[0],row[1:4])
    a.append(hc.estimate(model,m.rows)=='right' and m.guess(row[0])[0]=='Sitting')
 return [len(list(g)) for k,g in itertools.groupby(a) if k]
print('chair', [runs(b,mod) for b in blocks])
for i,r in enumerate(rr):
 tr=hc.fit(hc.extract(rr[1-i]))
 for j,(l,b) in enumerate(zip(r['labels'],r['blocks'])):
    end=6 if not i else 3
    prefix=[[row[0]-end,*row[1:]] for row in r['blocks'][j-1]] if j else []
    print(i,j,l,runs(prefix+b,tr),runs(prefix+b,mod))
def timeline(r,tr):
 m=monitor()
 since=None
 result=[]
 for j,(l,b) in enumerate(zip(r['labels'],r['blocks'])):
    end=6 if len(r['labels'])==15 else 3
    calls=[]
    for row in b:
        t=j*end+row[0]
        m.feed(t,row[1:4])
        raw=hc.estimate(tr,m.rows)=='right' and m.guess(t)[0]=='Sitting'
        if raw and since is None:since=t
        if not raw:since=None
        if raw and t-since>=.6:calls.append(round(row[0],1))
    if calls:result.append((j,l,calls))
 return result
for i,r in enumerate(rr):
 print('cross',timeline(r,hc.fit(hc.extract(rr[1-i]))))
 print('all',timeline(r,mod))
