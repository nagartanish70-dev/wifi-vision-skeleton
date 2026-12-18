import json,subprocess,time,urllib.request as u
base='http://127.0.0.1:8765'
s=json.load(u.urlopen(base+'/api/state'))
assert not (s['room']['walk']['running'] or s['recording'] or s['range_test'])
print(json.load(u.urlopen(u.Request(base+'/api/stairs/save',b'{}',{'Origin':base,'Content-Type':'application/json'}))),flush=True)
subprocess.run(['systemctl','--user','restart','wifi-vision-passage.service'],check=True)
for _ in range(40):
 try:
  room=json.load(u.urlopen(base+'/api/room',timeout=2))
  if room['ready'] and room['link_match'] and 'short' in room['walk']['compare']['passage']:break
 except (OSError,ValueError):pass
 time.sleep(.35)
else:raise RuntimeError('Check PC service')
subprocess.run(['systemctl','--user','restart','wifi-vision-phone.service'],check=True)
print('Restarted')
