import urllib.request as u,json,time,sys
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from room import DropDetector
from pathlib import Path
def get(s):return json.load(u.urlopen("http://127.0.0.1:8765/api/"+s,timeout=2))
initial=get('room')
means=initial['test']['means']
ref=min(means[:4:2])
det=DropDetector(ref,ref-max(means[1:4:2]))
print('Using prior reference and gap:',ref,det.gap)
last=None
prev=-100
start=None
alerts=[]
file=Path('work')/('fresh-trial-%d.jsonl'%time.time())
print(file)
with file.open('x') as f:
 for i in range(1050):
  r=get('room');t=r['test']
  if start==None and not t['running']:
   time.sleep(.2);continue
  if start==None:start=time.monotonic()-80*t['progress']
  offset=time.monotonic()-start-r['history'][-1][0]
  if t['running'] and offset-prev>=.25:
   prev=offset
   level=r['level']
   drop,fire=det.update(offset,level)
   if fire and offset>=8:
    alerts.append((round(offset,1),t['round'],t['stage'],drop))
    print('Prior setting trigger',alerts[-1])
   print(json.dumps([offset,t['stage'],t['round'],level,drop,fire]),file=f,flush=True)
  if last!=t['stage']:print(t['stage'],t['round'],round(offset,2))
  last=t['stage']
  if not t['running']:
   print(t);print('prior setting',alerts)
   print(json.dumps(t),file=f)
   break
  time.sleep(.15)
