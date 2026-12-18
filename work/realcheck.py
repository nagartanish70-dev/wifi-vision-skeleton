from chair import *
from radio import Sample, WifiReader
import glob,json
link=WifiReader().read().key
for f in ['../chair-test.json',*glob.glob('../chair-retest*.json')]:
 c=Chair(json.load(open('../chair-test.json')))
 print(c.cut,c.checks)
 stamps={}
 for t,i,a,b in json.load(open(f))['samples']:
  c.feed(Sample([a],a,'dBm',link,'x',2,instant_signal=i,average_signal=a,beacon_signal=b),t)
  stamps[int(t//9)]=c.state(t)['sample']
 report=c.report(list(stamps.values())); print(f,report['answers'],report['correct'],report['uncertain'])
