from show import *
from route_cue import RouteCue
import subprocess,urllib.request
room=json.load(urllib.request.urlopen('http://127.0.0.1:8765/api/room'))
for name,n in [('stair-debug-1797597394',3),('stair-debug-1797602087',3),('stair-debug-1797752553',0),('stair-debug-1797760190',4),('stair-debug-1797761060',2),('stair-debug-1797761386',2),('stair-debug-17977571069',2),('turn-walk-179775505',1),('turn-walk-179775510',1)]:
 d=load_record(next(h.glob(name+'*')))
 p=Passage();q=RouteCue(d['link'])
 frames=[]
 for t,i,driver,v,rx,c,*_ in rows(d):
  p.observe(t,v,c)
  q.observe(t,(i,driver,v),c,p.matched,p.rising or p.gradual_at is not None or p.early_until is not None,p)
  if not n and not 0<=t+d['start_unix']-float((here.parent/'room-filter/start').read_text())+4<60:continue
  b=p.state(t)
  for key in ('trial','history','events'):b.pop(key)
  b['stamp']=stamp(d,t)
  b['route_cue']=q.state(t)
  frames.append(b)
 print(name,len(frames),flush=True)
 subprocess.run(['node',Path(__file__).with_suffix('.cjs')],input=json.dumps(dict(room,frames=frames,stairs=n)).encode(),check=True)
