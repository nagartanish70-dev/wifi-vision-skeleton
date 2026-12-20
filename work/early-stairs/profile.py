import sys
sys.path.insert(0,'../../work/roundtrip')
from show import *
for prefix in ['turn-walk-179775510','stair-debug-179775710','stair-debug-179775842']:
 d=load_record(next(h.glob(prefix+'*')))
 for t,*_ in rows(d):
  s=t+d['start_unix']
  if not (prefix.startswith('turn') and 1<t-d['cue']<5 or 1797757077<s<1797757082 or 1797758244<s<1797758249):continue
  if t%.3>=.1:continue
  r=[a for a in d['rows'] if 0<=t-a[0]<2]
  print(stamp(d,t),round(t-d.get('cue',0),1),stat(r)[:7],max(a[2] for a in r)-min(a[2] for a in r))
