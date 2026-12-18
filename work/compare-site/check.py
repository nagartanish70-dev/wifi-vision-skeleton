import subprocess,time,signal,urllib.request as u,json,pathlib
paths=sorted(pathlib.Path('../../outputs/history').resolve().glob('stairs-*.json'))
pc='http://127.0.0.1:8766'
procs=[]
get=u.build_opener(u.ProxyHandler({})).open
def start(*args):
 p=subprocess.Popen(['python3','-B',*args],cwd='pilot/app',stdout=subprocess.PIPE,text=True)
 procs.append(p)
 return p
def action(path,name,session,delay=0):
 origin='/'.join(path.split('/')[:3])
 req=u.Request(path+'/stairs/'+name,json.dumps(dict(id=session['id'],delay=delay)).encode(),{'Content-Type':'application/json','Origin':origin})
 return json.load(get(req))
try:
 start('vision.py','--no-browser','--port','8766',*[s for p in paths for s in ('--stairs-trial',str(p))])
 time.sleep(1)
 mobile=start('phone_view.py','wlan0').stdout.readline().strip()
 assert ':8767/' in mobile
 def snapshot():
  x=json.load(get(pc+'/api/room'))['walk'];y=json.load(get(mobile+'/live'))['room']['walk']
  assert (x['running'],x['id'])==(y['running'],y['id'])
  print(x['running'],x['compare']['total'],flush=True);assert x['compare']['total']==y['compare']['total']
  return x
 initial=snapshot()
 action(mobile,'start',initial)
 assert snapshot()['phase']=='still'
 time.sleep(16)
 a=snapshot()
 assert a['phase']=='walk'
 time.sleep(10)
 action(pc+'/api','stop',a)
 b=snapshot()
 assert b['saved']==1 and b['last']['samples']>100
 action(pc+'/api','start',b,45)
 c=snapshot()
 assert c['phase']=='prepare'
 action(mobile,'stop',c)
 assert snapshot()['saved']==2
 assert len(list(pathlib.Path('pilot/history').glob('guided-stair*')))==2
finally:
 for p in reversed(procs):
  if p.poll() is None:p.send_signal(signal.SIGINT);p.wait(timeout=6)
