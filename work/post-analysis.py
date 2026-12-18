from room import *
from radio import WifiReader
from pathlib import Path
link=WifiReader().read().key
m=replay_trial(Path('../../work/retest.json'),link)
print(m.test.state(90))
for line in open('../../work/room-post.jsonl'):
 t,v,a,b = json.loads(line)
 if m.last and t-m.last<.25:continue
 if m.last is None:start=t
 m.feed(Sample([a],a,'dBm',link,'post',2,instant_signal=v,average_signal=a,beacon_signal=b),t)
print(t-start,m.count,[(round(k-start,2),score) for k,score in m.events])
print(m.level,m.drop.armed)
