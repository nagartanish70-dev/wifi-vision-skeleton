import sys,json,glob
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
import chair,pre_audit
from radio import WifiReader,Sample
link=WifiReader().read().key
for f in sorted(glob.glob('outputs/chair-retest-*.json')):
 d=json.load(open(f))
 print(f)
 for module in [pre_audit,chair]:
  c=module.Chair(json.load(open('outputs/chair-test.json')))
  labels={}
  for t,v,a,b in d['samples']:
   c.feed(Sample([a],a,'dBm',link,'x',2,instant_signal=v,average_signal=a,beacon_signal=b),t)
   labels[int(t//9)]=c.state(t)['posture']
  print(module.__name__,list(labels.values()),sum(g==chair.NAMES[i%2] for i,g in labels.items()),list(labels.values()).count('Uncertain'))
