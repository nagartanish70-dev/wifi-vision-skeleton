exec(open('../../work/hand_eval.py').read().split('def replay')[0])
def run(seq,model):
 tracker=hc.HandTracker(model)
 m=monitor()
 calls=[]
 for label,rows in seq:
    matches=[]
    for t,*values in rows:
        m.feed(t,values[:3])
        tracker.update(m)
        if tracker.state(t,dict(posture=m.guess(t)[0],ready=True))=='right':
            matches.append(t-rows[0][0])
    if matches:calls.append((label,round(matches[0],1),round(matches[-1],1)))
 return calls
for i,r in enumerate(rr):
 d=6 if i==0 else 3
 seq=[(l,[[t+j*d,*v] for t,*v in b]) for j,(l,b) in enumerate(zip(r['labels'],r['blocks']))]
 print('cross',run(seq,dict(hc.fit(hc.extract(rr[1-i])),passed=True)))
 print('combined',run(seq,mod))
for b in blocks:
 assert not run([('pose',b)],mod)
print('Empty',run([('away',sum(empty['blocks'],[]))],mod))
