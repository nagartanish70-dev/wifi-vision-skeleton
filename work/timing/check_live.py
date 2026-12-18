import json,hashlib
from datetime import datetime
from pathlib import Path
from passage import Passage
from direction_trial import METHOD
folder=Path('../history')
source=folder/'stair-debug-1797603368538790589.json'
data=json.loads(source.read_text())
m=Passage()
events=[]
def dt(t):return datetime.fromtimestamp(t).strftime('%T.%f')[:-3]
assert data['gaps']==[]
for t,_,_,beacon,_,n,*rest in data['rows']:
 now=t+data['start_unix']
 m.observe(now,beacon,n)
 if m.trial.decided:
  print('start, burst, estimate',*[dt(v) for v in [m.burst_start,m.last_hit,now]],m.trial.result)
  events.append(dict(burst_unix=m.last_hit,estimate_unix=now,**m.trial.result))
assert len(events)==2
for e,direction in zip(events,['down','up']):
 e['expected_from_order']=direction
 for pattern,key in [('beacon-burst','burst_unix'),('direction-trial','estimate_unix')]:
  records=[r for f in folder.glob(pattern+'-*.json') if abs((r:=json.loads(f.read_text()))['observed_unix']-e[key])<.1 and not r['during_test'] and r['link']==data['link']]
  assert len(records)==1
  if key=='estimate_unix':
   assert all(e[k]==records[0][k] for k in ('guess','rates','timing','map_guess','map_source')) and records[0]['method']==METHOD
print('Agreement with both logs. Seconds between bursts:',round(events[1]['burst_unix']-events[0]['burst_unix'],2))
note=dict(source=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),method=METHOD,description='Unguided round trip after first timing rollout. User confirmed completion. Down and up assigned by instructed order only. Exact event and pause times unverified. Live map first up then unclear. Timing guessed up twice. Both burst and direction logs agree with replay.',events=events)
with source.with_name('context-'+source.name).open('x') as f:json.dump(note,f)
