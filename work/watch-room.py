import urllib.request as u,json,time
def get(s):return json.load(u.urlopen("http://127.0.0.1:8765/api/"+s,timeout=2))
with open('work/room-retest.jsonl','w') as f:
 last=None
 for i in range(600):
  r=get('room');t=r['test'];s=get('state')
  print(json.dumps([time.time(),t,r['score'],{k:v for k,v in s.items() if 'signal' in k or 'rssi' in k or k=='age'},r['history'][-1][0]]),file=f,flush=True)
  if last!=t['stage']:print(t)
  last=t['stage']
  if not t['running']:break
  time.sleep(.16)
