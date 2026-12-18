from look import *
def along(rows,gaps):
 p=Passage(); i=0;prev=None;first=None;pending=[]
 for t,_,_,beacon,_,counter in rows:
  while i<len(gaps) and gaps[i]<=t:
   p.reset();pending=[];i+=1
  p.observe(t,beacon,counter)
  if p.fresh!=t:continue
  if not p.ready:pending=[];continue
  bins=[[ch for at,ch in p.changes if j*4<=t-at<(j+1)*4] for j in (4,3,2,1,0)]
  a,b,c,d,e=[sum(q)/max(len(q),1) for q in bins]
  q=(a+b)/2
  if p.rising and not prev:yield 'standard',t
  prev=p.rising
  if p.matched:yield 'match',t
  pending=[pair for pair in pending if t-pair[0]<=8]
  if .10<=c<=.35 and Passage.burst(a,b,d,e) and not (p.rising or p.last_hit and t-p.last_hit<25):
   if not pending:yield 'gradual',t
   pending.append((t,(d+e)/2))
  if p.matched or p.rising:pending=[]
  if any(t-at>=4 and e<=peak*.8 for at,peak in pending):
   yield 'settled',t; pending=[]
def stamp(t):return datetime.fromtimestamp(t).strftime('%d %H:%M:%S')
if __name__=='__main__':
 for data in turns+list(guided(HISTORY,link,'up'))+list(guided(HISTORY,link,'down'))+[read(p) for p in HISTORY.glob('pc-control*json')]:
  print(data['label'],[(k,round(t,1)) for k,t in along(one(data),[at-data['cue'] for at,_ in data['gaps']])])
 for r,g in streams:
  hits=list(along(r,sorted(g)))
  if hits:print([(k,stamp(t)) for k,t in hits if k!='standard'])
