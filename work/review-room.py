import json,sys,statistics as st
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
import room,radio
from collections import defaultdict
monitor=room.RoomMonitor()
monitor.test=room.WalkTest(0)
samples=defaultdict(list)
last=-1
errors=[]
for line in open('work/room-retest.jsonl'):
 wall,t,score,d,age=json.loads(line)
 if abs(d['age']-age)>.02:continue
 if 'zero' not in globals(): zero=wall-80*t['progress']
 now=wall-zero-d['age']
 if now-last<.25:continue
 last=now
 vals=[d[k] for k in room.CHANNELS]
 sample=radio.Sample([vals[1]],vals[1],'dBm','link','sample',2,instant_signal=vals[0],average_signal=vals[1],beacon_signal=vals[2])
 monitor.feed(sample,now)
 if now>=11 and monitor.last_score!=score:errors.append((now,monitor.last_score,score))
 if 8<now<80 and (now-8)%9>1:
  samples[int((now-8)//9)].append(vals)
print(t)
print('mismatches',errors,'candidate',monitor.test.candidate)
for phase,vs in samples.items():
 p=monitor.test.peaks[phase] if phase<len(monitor.test.peaks) else []
 print(phase//2+1,'walk ' if phase%2 else 'still',p,len(vs),'mean',*[round(st.mean(x),1) for x in zip(*vs)],'std',*[round(st.pstdev(x),2) for x in zip(*vs)],'avg series',*[int(x[1]) for x in vs])
raw=[]
for line in open('work/room-retest.jsonl'):
 wall,t,score,d,age=json.loads(line)
 now=wall-zero-d['age']
 if not raw or now-raw[-1][0]>.2:raw.append((now,d['instant_signal']))
for line in open('work/room-post.jsonl'):
 wall,v,*_=json.loads(line)
 if wall-zero-raw[-1][0]>.2:raw.append((wall-zero,v))
means=[(t,st.mean(z[1] for z in raw[i-15:i+1])) for i,(t,v) in enumerate(raw) if i>=15]
print('each second per phase')
for phase in range(int((raw[-1][0]-8)//9)+1):
 print(phase, [round(v,2) for t,v in means if (t-8)//9==phase][1::2])
drops=[(t,means[i-18][1]-v) for i,(t,v) in enumerate(means) if i>=18]
for th in [1,1.25,1.5]:
 alerts=[];armed=True; active=0
 for t,d in drops:
  if d<=0:armed=True
  active=active+1 if d>=th else 0
  if armed and active>=2:
   alerts.append((round(t,2),round(d,2),int((t-8)//9)))
   armed=False
 print(th,alerts)
for phase in range(1,int((raw[-1][0]-8)//9)+1):
 print(phase, [round(v,2) for t,v in drops if (t-8)//9==phase][1::2])
for size in (1,1.5):
 armed=False;alerts=[];lastquiet=-100;peak=-100;count=0
 for i,(t,v) in enumerate(means):
  peak=max(m for s,m in means[:i+1] if t-s<=12)
  if v>=-22:armed=True;lastquiet=t
  count=count+1 if v<=-22.5 and peak-v>=size else 0
  if armed and t-lastquiet<=12 and count>=2:
   alerts.append((round(t,2),v,peak));armed=False
 print(size, alerts)
