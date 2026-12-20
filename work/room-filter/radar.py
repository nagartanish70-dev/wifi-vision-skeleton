from analyze import *
import subprocess,urllib.request
room=json.load(urllib.request.urlopen('http://127.0.0.1:8765/api/room'))
for name,n in [('1797752553',0),('1797752435',1),('1797633030',2)]:
 d=load_record(next(h.glob('stair-debug-'+name+'*')))
 p=Passage()
 frames=[]
 for t,i,driver,v,rx,c,*_ in rows(d):
  p.observe(t,v,c)
  if not n and not 0<=t+d['start_unix']-float((here/'start').read_text())+4<60:continue
  b=p.state(t)
  for key in ('trial','history','events'):b.pop(key)
  b['stamp']=stamp(d,t)
  frames.append(b)
 print('Frames',len(frames),flush=True)
 subprocess.run(['node',here/'check.cjs'],input=json.dumps(dict(room,frames=frames,stairs=n)).encode(),check=True)
