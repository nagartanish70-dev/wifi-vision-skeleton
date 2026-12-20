from pathlib import Path
import json,datetime,gi
from passage import Passage
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
h=Path('../history')
d=json.loads(next(h.glob('stair-debug-179776019*')).read_text())
live=[r['observed_unix'] for p in h.glob('beacon-burst-*.json') if 1797760095<(r:=json.loads(p.read_text()))['observed_unix']<1797760130]
p=Passage()
replay=[];segments=[]
for t,i,drv,b,rx,c,*_ in d['rows']:
 p.observe(t,b,c)
 at=d['start_unix']+t
 if 1797760095<=at<1797760130:
  if p.matched:replay.append(at)
  if p.fresh==t:segments.append((at,p.short.rate))
assert len(live)==1 and len(replay)==2 and abs(live[0]-replay[0])<.1
def stamp(t):return datetime.datetime.fromtimestamp(t).strftime('%H:%M:%S')
def x(t):return round(194+20*(t-1797760095),2)
s=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="374" font-family="DejaVu Sans" fill="#edf5fb"><rect width="960" height="374" rx="20" fill="#0b202e"/>']
def label(x,y,t,n=16,c='#edf5fb',w=400,a='start'):
 s.append(f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}" font-weight="{w}" text-anchor="{a}">{t}</text>')
def line(x1,y1,x2,y2,c,w=1):
 s.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="{w}"/>')
label(30,36,'Immediate return  /  20 Dec',23,w=700)
label(30,62,'Same Wi-Fi readings  ·  35 seconds  ·  PC time',15,'#a8c7d6')
for i in range(0,36,5):
 x0=194+i*20
 line(x0,92,x0,314,'#274654')
 if i%10==0 or i==35:label(x0,344,stamp(1797760095+i),14,'#b5cdd7',400,'middle')
label(30,118,'Beacon changes',16,w=600)
label(30,142,'3-second rate',14,'#a8c7d6')
for at,v in segments:line(x(at),169,x(at),169-v*1.45,'#6cbce2',1.85)
for row,title,events,col in [(220,'Live  ·  V7',live,'#6ee6af'),(299,'Replay  ·  V8',replay,'#abafff')]:
 label(30,row-10,title,18,col,700)
 label(30,row+12,f'{len(events)} burst'+('s' if len(events)>1 else ''),15)
 line(194,row,894,row,'#48606c',2)
 for at in events:
  s.append(f'<circle cx="{x(at)}" cy="{row}" r="8" fill="{col}"/>')
  label(x(at),row-17,stamp(at),16,col,700,'middle')
label(x(replay[-1]),203,'No second count',15,'#ffc17a',400,'middle')
s.append('</svg>')
Rsvg.Handle.new_from_data(''.join(s).encode()).get_pixbuf().savev(str(Path(__file__).with_name('round-trip.png')),'png',[],[])
