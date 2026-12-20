import sys
sys.path.insert(0,'.')
from pathlib import Path
from walk_labels import load_record
import datetime,json
from passage import Passage
h=Path('../history')
src=(Path(__file__).resolve().parent/'before'/'passage.py').read_text()
assert src.count('t-self.candidates[0][0] > 8')==1
def variant(reset):
 v=src.replace('t-self.candidates[0][0] > 8','t-self.candidates[0][0] > 16').replace('        self.rising = bool(self.candidates)','''        if self.candidates:
            at,peak = self.candidates[-1]
            if 8 < t-at <= 16 and min(d,e)>=.25 and (d+e)/2>peak:
                self.candidates[-1]=(at,(d+e)/2)
        self.rising = bool(self.candidates)''').replace('if t-at < 4 or e > .8*peak:', 'if t-at < 4 or e > .8*peak or (t-at>8 and (peak<.45 or e>.20)):')
 if reset:v=v.replace('0 <= t-self.last_hit <= 25','0 <= t-self.last_hit <= 25 and not (t-self.last_hit >= 16 and self.quiet_at is not None and self.last_hit-self.burst_start>16)')
 g={};exec(v,g);return g['Passage']
g={};exec(src,g)
models=[g['Passage'],variant(True),Passage]
def test(d,after=None):
 start=d['start_unix'];cue=d.get('cue',0);end=d.get('end',1e5);after=after or start+cue
 rows=d['rows'] if 'counters' not in d else [r+q for r,q in zip(d['rows'],d['counters'])]
 ps=[m() for m in models];hits=[[] for _ in ps]
 for t,i,drv,v,r,c,*_ in rows:
  if t>end:break
  for p,log in zip(ps,hits):
   p.observe(t,v,c)
   if p.after(cue) and t+start>=after:log.append(round(t-cue,2) if 'counters' in d else datetime.datetime.fromtimestamp(start+t).strftime('%H:%M:%S.%f')[:10])
 assert hits[1]==hits[2],hits
 return hits
for path in sorted([*h.glob('stair-debug-179763*'),*h.glob('guided-*.json'),*h.glob('pc-control-*.json'),*h.glob('turn-walk-*.json')]):
 d=load_record(path);print(path.name[:24],test(d))
for path in sorted(h.glob('context-stair-debug*')):
 s=json.loads(path.read_text());d=json.loads((h/s['source']).read_text());print(path.name[:32],test(d,s.get('after_unix')))

