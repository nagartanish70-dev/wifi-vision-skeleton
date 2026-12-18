import urllib.request as u,json,time,subprocess,math,array
base='http://127.0.0.1:8765'
def get(path=''):return json.load(u.urlopen(base+'/api/room'+path,timeout=3))
def tone(freq):
 data=array.array('h',(int(3200*math.sin(2*math.pi*freq*i/24000)*min(1,i/180,(10560-i)/900)) for i in range(10560)))
 subprocess.run(['aplay','-q','-t','raw','-f','S16_LE','-r','24000'],input=data.tobytes(),timeout=3)
if not (get()['test'] or {}).get('running'):
 print(json.load(u.urlopen(u.Request(base+'/api/room/start',data=b'{}',headers={'Origin':base,'Content-Type':'application/json'}))))
last=None
for _ in range(520):
 t=get()['test']
 if not t['running']:
  print(t)
  if t['stage'] in ['passed','failed','overlap']:
   record=get('/trial')
   with open('outputs/room-test-new-position.json','w') as f:json.dump(record,f)
   print(len(record['samples']))
  break
 if last!=t['stage']:
  last=t['stage']
  print(last,t['round'],t['selected'])
  if last in ['walk','still']:tone(820 if last=='walk' else 370)
 time.sleep(.2)
