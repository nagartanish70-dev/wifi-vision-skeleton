from compare import *
def candidates(train,rows,mode):
 refs=[Route(r) for r in train]
 duration=st.mean(r.duration for r in refs)
 def qualifies(w):
    d,b=w
    rise,fall,peak,span,sd=feature(w)
    if mode=='simple':return rise>=.75 and fall>=.5
    if mode=='crest':return rise>=.75 and fall>=.5 and span>=2 and max(b[:3])-min(b[:3])<=1 and b[-1]<max(b[3:9])-.5
    if mode=='relaxed':
        return max((st.correlation(ref.ref[1],b)+st.correlation(ref.ref[0],d))/2 for ref in refs)>=.55 if min(st.pstdev(b),st.pstdev(d))>.35 else False
    if mode=='beacon':
        return st.pstdev(b)>.4 and max(st.correlation(ref.ref[1],b) for ref in refs)>=.6
    if mode=='ensemble':return max(similarity(ref.ref,w) for ref in refs)>=75
 pending=None;alerts=[]
 for t,_,_,_ in rows:
    ok=False
    for factor in [.8,.9,1,1.1,1.2]:
        length=duration*factor
        if t-length<rows[0][0]-.5:continue
        w=summarize([(x,a,b) for x,_,a,b in rows if t-length<=x<=t],t-length,length)
        if w and qualifies(w):ok=True;break
    if not ok:pending=None
    elif pending is None:pending=t
    elif t-pending>=.4 and (not alerts or t-alerts[-1]>1.2*duration):alerts.append(round(t,1))
 return alerts
def control(r,kind):
 rows=r['rows'];quiet=[x for x in rows if x[0]<15];walk=rows[len(quiet):]
 if kind=='forward':return rows
 if kind=='reverse':return quiet+[[t,*y[1:]] for (t,*_),y in zip(walk,reversed(walk))]
 if kind=='quiet':return [[t+15*i,*v] for i in range(4) for t,*v in quiet]
def run(mode):
 print(mode)
 for j,r in enumerate(ds):
    train=ds[:j]+ds[j+1:]
    print(j+1,*[[candidates(train,sample(control(r,k),v/10),mode) for v in range(5)] for k in ['forward','reverse','quiet']])
 for p in Path('../history').glob('unlabelled-*.json'):
    amb=json.load(open(p))['rows']
    print('ambient',candidates(ds,amb,mode))
if __name__=='__main__':
 for mode in ['ensemble','relaxed','beacon','simple','crest']:run(mode)
