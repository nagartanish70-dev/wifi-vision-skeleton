import sys,json,subprocess,datetime,urllib.request
from pathlib import Path
sys.path.insert(0,'.')
from passage import Passage
room=json.load(urllib.request.urlopen('http://127.0.0.1:8765/api/room'))
for stem,stairs in [('1797631576430541972',False),('1797632176588588548',True)]:
 d=json.loads(Path('../history/stair-debug-'+stem+'.json').read_text())
 p=Passage()
 frames=[]
 for t,i,driver,v,rx,c,*_ in d['rows']:
  p.observe(t,v,c)
  b=p.state(t)
  for key in ('trial','history','events'):b.pop(key)
  b['stamp']=datetime.datetime.fromtimestamp(d['start_unix']+t).strftime('%H:%M:%S.%f')[:10]
  frames.append(b)
 print('Replay',stem,len(frames),flush=True)
 subprocess.run(['node',Path(__file__).with_name('check.cjs')],input=json.dumps(dict(room,frames=frames,stairs=stairs)).encode(),check=True)
