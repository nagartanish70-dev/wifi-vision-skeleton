from pathlib import Path
import sys,datetime,json,statistics as st
sys.path.insert(0,'.')
from passage import Passage
from walk_labels import load_record
h=Path('../history')
here=Path(__file__).parent
def rows(d):
 return [r+q for r,q in zip(d['rows'],d['counters'])] if 'counters' in d else d['rows']
def stamp(d,t):return datetime.datetime.fromtimestamp(t+d['start_unix']).strftime('%H:%M:%S')
def stat(win):
 if len(win)<2:return []
 x,y,z=zip(*[r[1:4] for r in win])
 delta=[abs(a-b) for a,b in zip(z,z[1:])]
 return [len(win),round(100*sum(v>0 for v in delta)/len(delta)),max(z)-min(z),max(delta),sum(v>=2 for v in delta),round(st.pstdev(z),1),max(x)-min(x),max(y)-min(y),round(st.pstdev(x),1),round(st.pstdev(y),1),round(st.mean(z),1)]
def analyze(d,name='',lo=0,step=0):
 p=Passage();fresh=[];last=-100;warn=False
 for row in rows(d):
  t,i,drv,b,rx,c,*_=row
  if c!=p.counter:fresh.append(row)
  p.observe(t,b,c)
  if t<lo:continue
  s=p.state(t);active=any(s[k] for k in ['rising','gradual','early','resumed'])
  if p.matched or step and (t-last>=step or active!=warn or p.short.triggered):
   print(name,stamp(d,t),'HIT' if p.matched else 'warning' if active else 'short' if p.short.triggered else '-',p.rate,*stat([r for r in fresh if t-8<r[0]]))
   last=t
  warn=active
if __name__=='__main__':
 print('window: n rate beaconRange maxJump jumps2 stdB rangeI rangeD stdI stdD meanB')
 for path in sorted(h.glob('guided-*.json')):analyze(load_record(path),path.name[:9])
 for pref in ['1797633030','1797632576','1797752435']:
  d=load_record(next(h.glob('stair-debug-'+pref+'*')));analyze(d,pref)
