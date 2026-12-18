from survey import *
def feature(w):
 d,b=w
 return [st.fmean(b[4:8])-st.fmean(b[:4]),st.fmean(b[4:8])-st.fmean(b[-2:]),max(b[3:9])-min(b[:3]),max(d)-min(d),st.pstdev(b)]
def frames(rows,length):
 for i in range(len(rows)):
    t=rows[i][0]; start=t-length
    if start<rows[0][0]-.5: continue
    v=summarize([(x,a,b) for x,_,a,b in rows[:i+1]],start,length)
    if v:yield round(t,1),feature(v)
if __name__=='__main__':
 for r in ds:
    print('walk',rounded(feature(Route(r).ref)))
    print('last',[(t,rounded(v)) for t,v in list(frames(sample(r['rows'],0),30))[-6:]])
 for p in Path('../history').glob('unlabelled-*.json'):
    amb=json.load(open(p))['rows'];print('ambient',len(amb))
    print('beacon avg every 5s',rounded([st.fmean(x[3] for x in amb[i:i+10]) for i in range(0,len(amb),10)]))
    print('ambient peaks',[(t,rounded(v)) for t,v in frames(amb,30) if v[0]>.7 and v[1]>.4][:10])
