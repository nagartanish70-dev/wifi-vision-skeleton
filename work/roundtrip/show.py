import sys
sys.path.insert(0,'../../work/route-coverage')
from windows import *
def show(d,lo,hi):
 p=Passage()
 for t,i,y,v,rx,c,*_ in rows(d):
  if t>hi:break
  p.observe(t,v,c)
  if t<lo or t!=p.fresh:continue
  if not(p.gradual_event or p.matched or p.short.triggered or (t-lo)%1<.102):continue
  wins=[[int(d) for a,d in p.changes if j*4<=t-a<(j+1)*4] for j in range(5)]
  vals=[v for a,v in p.levels]
  print(stamp(d,t),round(t-lo,2),*[round(100*sum(z)/max(1,len(z))) for z in wins[::-1]],'rate',p.rate,'span',max(vals)-min(vals),'big',sum(a>=4 for u,a in p.energy if t-u<8),'grad' if p.gradual_event else 'short' if p.short.triggered else 'HIT' if p.matched else 'candidate' if p.rising else '')
if __name__=='__main__':
 d=load_record(sorted(h.glob('stair-debug*'))[-1])
 show(d,1797755030-d['start_unix'],1797755068-d['start_unix'])
