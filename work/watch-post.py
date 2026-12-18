import time,json,urllib.request as u
def get(path):return json.load(u.urlopen('http://127.0.0.1:8765/api/'+path,timeout=2))
while get('room')['test']['running']:time.sleep(.25)
with open('work/room-post.jsonl','w') as stream:
 for _ in range(360):
  d=get('state')
  print(json.dumps([time.time()-d['age'],d['instant_signal'],d['average_signal'],d['beacon_signal']]),file=stream,flush=True)
  time.sleep(.32)
