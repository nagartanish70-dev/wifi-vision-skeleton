import json,urllib.request as u,time
with open("work/chair-initial.jsonl","w") as f:
 start=time.monotonic();last=-1
 while time.monotonic()-start<16:
  s=json.load(u.urlopen('http://127.0.0.1:8765/api/state'))
  t=time.monotonic()-start-s['age']
  if t-last>.2:
   print(json.dumps([t,s['instant_signal'],s['average_signal'],s['beacon_signal']]),file=f,flush=True)
   last=t
  time.sleep(.18)
