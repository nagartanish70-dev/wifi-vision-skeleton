import json,sys
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from room import *
def compare(rows):
 m=RoomMonitor();m.model=(0,5)
 last=[-10,-10]; starts=[[],[]]
 for t,v,a,b in rows:
  m.feed(Sample([a],a,'dBm','r','x',2,instant_signal=v,average_signal=a,beacon_signal=b),t)
  if (m.last_score or 0)<5:continue
  avg,beacon=[min(z[i] for _,z in m.scores) for i in [1,2]]
  signal=[x[0] for _,x in m.samples]; steps=[y-x for x,y in zip(signal,signal[1:])]
  for i,ok in enumerate([True,avg>=2 and beacon>=2 and max(steps)>=2 and min(steps)<=-2]):
   if ok:
    if t-last[i]>=3:starts[i].append((round(t,2),int((t-8)//9),m.last_score,avg,beacon))
    last[i]=t
 print(starts)
for path in sys.argv[1:]:
 print(path)
 compare(json.load(open(path))['samples'] if path.endswith('.json') else [json.loads(l) for l in open(path)])
