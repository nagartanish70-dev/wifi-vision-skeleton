import os,signal,json,time,urllib.request as u,sys
from pathlib import Path
base='http://127.0.0.1:8765'
s=json.load(u.urlopen(base+'/api/state'))
assert not (s['room']['walk']['running'] or s['recording'] or s['range_test'])
mobile=sys.argv[1]=='phone'
pid=367781 if mobile else 367587
name='phone_view.py' if mobile else 'vision.py'
p=Path(f'/proc/{pid}')
assert (p/'cwd').resolve()==Path.cwd() and (p/'cmdline').read_bytes().split(b'\0')[2]==name.encode()
if mobile:
 assert s['room']['walk']['compare']['method']=='adaptive-recovery-v2'
 assert s["room"]["walk"]["compare"]["passage"]["method"]=="beacon-burst-v2"
 assert s["room"]["walk"]["compare"]["trial_method"]=="burst-shape-v2"
 assert s["room"]["walk"]["compare"]["timing_method"]=="beacon-timing-v1"
 assert "passages" in s["room"]["walk"]["compare"]
 assert s["room"]["walk"]["compare"]["map_method"]=="shape-timing-v2"
 assert s['room']['ready']
 token=os.environ['WIFI_VIEW_TOKEN']
 assert u.build_opener(u.ProxyHandler({})).open(os.environ['WIFI_VIEW_BASE'].rstrip('/')+'/'+token).status==200
 os.environ['WIFI_VIEW_TOKEN']=token
else:
 print(json.load(u.urlopen(u.Request(base+'/api/stairs/save',b'{}',{'Origin':base,'Content-Type':'application/json'}))),flush=True)
os.kill(pid,signal.SIGTERM if mobile else signal.SIGINT)
for _ in range(70):
 if not p.exists():break
 time.sleep(.1)
assert not p.exists()
if mobile:
 os.execvp('python3',['python3','-B',name,'wlan0'])
else:
 os.execv('./start-room.sh',['./start-room.sh','--no-browser'])
