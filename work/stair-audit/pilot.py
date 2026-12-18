from pathlib import Path
from urllib.request import urlopen,Request
import json,time,subprocess,signal
files=sorted(Path('../../outputs/history').resolve().glob('stairs-*.json'))
p=subprocess.Popen(['python3','-B','vision.py','--port','8766','--no-browser',*[s for f in files for s in ('--stairs-trial',str(f))]],cwd='pilot/app')
base='http://127.0.0.1:8766'
try:
 time.sleep(1)
 assert p.poll() is None
 assert 'Save recent walk' in urlopen(base+'/details').read().decode()
 for i in range(24):
  s=json.load(urlopen(base+'/api/state'))['room']
  assert s['link_match'] and s['stair_pattern'] and not s['error']
  if i%5==0:print(s['trace'],flush=True)
  time.sleep(1)
 a=json.load(urlopen(Request(base+'/api/stairs/save',b'{}',{'Origin':base,'Content-Type':'application/json'})))
 d=json.loads((Path('pilot/history')/a['file']).read_text())
 assert len(d['rows'])==a['samples'] and len(d['rows'])>100 and all(r[5] for r in d['rows'])
 print(a,d['rows'][-1],d['gaps'])
finally:
 if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=10)
