from chair import *
import json,glob,statistics
from radio import WifiReader,Sample
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('old','../../work/previous-latency.py')
old=module_from_spec(spec);spec.loader.exec_module(old)
link=WifiReader().read().key
for file in ('../chair-test.json',*glob.glob('../chair-retest*.json')):
 for cls in [old.Chair,Chair]:
  c=cls(json.load(open('../chair-test.json')))
  scores=[]
  for t,i,a,b in json.load(open(file))['samples']:
   c.feed(Sample([a],a,'dBm',link,'x',2,instant_signal=i,average_signal=a,beacon_signal=b),t)
   scores.append((t,c.state(t)['posture']))
  delays=[]
  for j in range(1,8):
   x=[(t-9*j,g) for t,g in scores if j*9<=t<j*9+9]
   delays.append(next((t for (t,g),(_,h) in zip(x,x[1:]) if g==h==NAMES[j%2]),None))
  print(file,cls,delays)
