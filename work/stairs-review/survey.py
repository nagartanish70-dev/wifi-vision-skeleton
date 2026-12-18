from pathlib import Path
import json,statistics as st,sys,itertools,math
sys.path.insert(0,'.')
from route_match import Route,similarity,summarize
from chair import key_for
from types import SimpleNamespace
paths=sorted(Path('../history').glob('stairs-*.json'))
ds=[json.loads(p.read_text()) for p in paths]
assert len(ds)==3
def segments(r,channel):
 t=r['baseline']; w=r['end']-t
 return [[x[channel] for x in r['rows'] if a<=x[0]<b] for a,b in [(0,t),(t,t+w/3),(t+w/3,t+w*2/3),(t+w*2/3,t+w)]]
def rounded(vs):return [round(v,2) for v in vs]
def replay(r,rows):
 m=Route(dict(r,link=key_for('example')))
 for t,raw,d,b in rows:
    m.feed(t,SimpleNamespace(key='example',average_signal=d,beacon_signal=b))
 return [m.count,round(max([v for t,v in m.history] or [0]),2)]
def sample(rows,offset):
 return [min(rows,key=lambda v:abs(v[0]-t)) for i in range(math.ceil(rows[-1][0]*2)+1) if (t:=i/2+offset)<rows[-1][0]+.03]
if __name__=='__main__':
 for j,r in enumerate(ds):
    print(j+1,'gap',max(y[0]-x[0] for x,y in zip(r['rows'],r['rows'][1:])))
    for i in [1,2,3]:
        ss=segments(r,i)
        print(i,rounded(map(st.fmean,ss)),rounded(map(st.pstdev,ss)),[max(l)-min(l) for l in ss])
    print('beacon',rounded(Route(r).ref[1]))
    print('driver',rounded(Route(r).ref[0]))
    for i,tr in enumerate(ds):
        if i>=j:continue
        print(i+1,j+1,'r / rev / sd ratio',[[round(st.correlation(x,y),2),round(st.correlation(x[::-1],y),2),round(st.pstdev(y)/st.pstdev(x),2)] for x,y in zip(Route(tr).ref,Route(r).ref)])
    for i,tr in enumerate(ds):
        print(i+1,'as template',replay(tr,r['rows']),[replay(tr,sample(r['rows'],v/10)) for v in range(5)])
