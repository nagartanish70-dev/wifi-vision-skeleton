from pathlib import Path
import time,json,zipfile,sys,statistics,subprocess,tempfile,os,urllib.request as u
sys.path.insert(0,'.')
from chair_check import Gtk
from chair_lab import Reader
from route_match import StairPattern
from recordings import save_new
reader=Reader()
assert Gtk.init_check()[0]
with zipfile.ZipFile('../Stair-walks-3.zip') as z:
 files=sorted(Path('../history').glob('stairs-*.json'))
 assert len(files)==3 and all(p.read_bytes()==z.read(p.name) for p in files)
 records=[json.loads(p.read_text()) for p in files]
model=StairPattern(records)
assert reader.link==model.link
print('Reference, seconds, cooldown',model.reference,model.recovery,model.duration)
with tempfile.TemporaryDirectory(dir='../history') as td:
 p=save_new(Path(td)/'check.json',dict(check=True))
 assert json.loads(p.read_text())['check']
print('GTK and recording path ready',flush=True)
o=u.build_opener(u.ProxyHandler({}))
pc='http://127.0.0.1:8765';phone=__import__('os').environ['WIFI_VIEW_URL']
for url in [pc+'/',pc+'/details',phone,phone+'/room']:
 html=o.open(url,timeout=2).read().decode()
 assert 'No match' in html and 'Route similarity' not in html
 js=html.split('<script>')[1].split('</script>')[0]
 subprocess.run(['node','--check'],input=js,text=True,check=True)
def read(url):
 s=json.load(o.open(url,timeout=2));return s.get('room',s)
t0=time.monotonic(); raw=[]; ages=[]; lat=[]; polls=0
while time.monotonic()-t0<30:
 t=time.monotonic();values=reader.sample()
 if values:raw.append((t,*values))
 if polls%3==0:
    a=read(pc+'/api/room');b=read(phone+'/live')
    assert all(r['ready'] and r['stair_pattern'] and r['link_match'] and not r['error'] for r in (a,b))
    assert a['count']==b['count'] and a['threshold']==b['threshold']==75
    ages.append(a['history'][-1][0]);lat.append(time.monotonic()-t)
 polls+=1
 time.sleep(max(.001,.096-time.monotonic()+t))
print('reads',len(raw),'max gap',max(y[0]-x[0] for x,y in zip(raw,raw[1:])))
print('age, max',statistics.median(ages),max(ages),'poll pair time',max(lat),'comparisons',len(lat))
print('beacon median',statistics.median(row[3] for row in raw))
print('room',a['score'],a['count'],a['events'],len(a['history']),max(v for _,v in a['history']))
