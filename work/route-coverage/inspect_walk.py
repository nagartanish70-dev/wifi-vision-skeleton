from analyze import *
from turn_walk import report
def inspect(path,a=0,b=100000,seconds=2):
 d=load_record(path)
 q=rows(d);prev=None;l=[];p=Passage();cue=d.get('cue',0)
 for r in q:
  t,i,drv,v,rx,c,*_=r
  p.observe(t,v,c);s=p.state(t)
  if c!=prev:l.append((t-cue,i,drv,v,rx,c,p.rate,''.join(k[0] for k in ['early','gradual','rising','active','resumed'] if s[k])+('s' if s['short']['active'] else '')))
  prev=c
 print(path.name,'cue',stamp(d,cue))
 if 'turn_times' in d:print(report(d)['marks'],report(d)['legs'])
 print('t','time','n rate spanB jump jumps stdB spanI spanD stdI stdD meanB','meanI meanD flags')
 for t in range(a,min(int(l[-1][0])+1,b),seconds):
  win=[r for r in l if t<=r[0]<t+seconds];f=stat(win)
  if f:print(t,stamp(d,t+cue),*f,*[round(st.mean(r[j] for r in win),1) for j in [1,2]],''.join(sorted(set(''.join(r[-1] for r in win)))))
for p in sorted(h.glob('turn-walk*')):inspect(p,-6)
inspect(next(h.glob('stair-debug-179775394*')),20,89)
inspect(next(h.glob('stair-debug-179775394*')),118,182)
