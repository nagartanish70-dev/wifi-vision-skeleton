import json,sys,hashlib
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
import radio
rows=[]
for line in open('work/room-retest.jsonl'):
 wall,t,score,d,age=json.loads(line)
 if abs(d['age']-age)>.02:continue
 if not rows:zero=wall-80*t['progress']
 now=wall-zero-d['age']
 if rows and now-rows[-1][0]<.25:continue
 rows.append([round(now,4),d['instant_signal'],d['average_signal'],d['beacon_signal']])
assert max(b[0]-a[0] for a,b in zip(rows,rows[1:]))<.6
print(len(rows),rows[0],rows[-1])
with open('work/retest.json','w') as f:
 json.dump(dict(link=hashlib.sha256(radio.WifiReader().read().key.encode()).hexdigest(),samples=rows),f)
