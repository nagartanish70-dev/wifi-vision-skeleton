import json,urllib.request as u,subprocess,time,array,math,sys,hashlib
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from radio import WifiReader
reader=WifiReader()
link=reader.read().key
def beep(f):
 data=array.array('h',(int(4800*math.sin(2*math.pi*f*i/24000)*min(1,i/200,(14000-i)/1000)) for i in range(14000)))
 sub=subprocess.Popen(['aplay','-q','-t','raw','-f','S16_LE','-r','24000'],stdin=subprocess.PIPE)
 sub.stdin.write(data.tobytes());sub.stdin.close()
def live():
 return json.load(u.urlopen('http://127.0.0.1:8765/api/room',timeout=2))['chair']
profile=live()['centers']
pred=[]
start=time.monotonic()
rows=[];last=-1;prev=-2
while time.monotonic()-start<72:
 n=int((time.monotonic()-start)//9)
 if n!=last:
  beep(820 if n%2 else 370)
  print(n,'stand' if n%2 else 'sit')
  last=n
 s=json.load(u.urlopen('http://127.0.0.1:8765/api/state',timeout=2))
 t=time.monotonic()-start-s['age']
 if t-prev>.25 and t>=0:
  rows.append([round(t,3),s['instant_signal'],s['average_signal'],s['beacon_signal']])
  c=live()
  pred.append([round(t,3),c['posture'],c['ready'],c['centers']==profile])
  prev=t
 time.sleep(.13)
beep(570);time.sleep(.7);beep(570)
assert reader.read().key==link
json.dump(dict(link=hashlib.sha256(link.encode()).hexdigest(),samples=rows,predictions=pred,centers=profile),open('outputs/chair-retest-'+str(int(time.time()))+'.json','x'))
for i in range(8):
 x=[v[1:] for v in rows if i*9+4<=v[0]<(i+1)*9]
 print(i,[v[1] for v in pred if i*9+6<=v[0]<(i+1)*9],len(x),[round(sum(v)/len(v),2) for v in zip(*x)])
