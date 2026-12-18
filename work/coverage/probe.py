from study import *
from collections import deque
door=read(HISTORY/'stair-debug-1797604286318437797.json')
start=read(HISTORY/'context-stair-debug-1797604286318437797.json')['after_unix']
groups={k:([(*r,*c) for r,c in zip(g['rows'],g['counters']) if r[0]<=g['end']],g['cue']) for k,g in [*gs.items(),('pc',read(next(HISTORY.glob('pc-control-*.json'))))]}
groups['room']=([r[:6] for r in door['rows']],start-door['start_unix'])
def calc(rows,cue,period=3):
 q=deque(); prev=None;last=None; old=None
 for t,x,d,b,_,c in rows:
  if b==None or c==None or last is not None and (t-last>=.65 or c<old):
   q.clear();prev=last=old=None
   if b==None or c==None:continue
  if c==old:continue
  old=c;last=t
  if prev is not None:q.append((t,b,int(b!=prev)))
  prev=b
  while q and t-q[0][0]>=period:q.popleft()
  if t-cue<period or len(q)<6*period or t-q[0][0]<period-.35:continue
  half=[[],[]]
  for at,v,z in q:half[int(t-at<period/2)].append(z)
  if min(map(len,half))<period*3:continue
  levels=[v for _,v,z in q]
  yield t-cue,sum(sum(a) for a in half)/len(q),min(map(mean,half)),max(levels)-min(levels)
if __name__=='__main__':
 for k,(rows,cue) in groups.items():
  out=[]
  for n in (2,3,4):
   vals=list(calc(rows,cue,n))
   top=max(vals,key=lambda x:x[1])
   hit=next((t for t,r,h,v in vals if r>=.30 and h>=.18 and v>=2),None)
   out.append([round(top[1],2),round(hit,1) if hit else '-'])
  print(k,*out)
 for t,r,h,v in calc(*groups['room'],2):
  if r>=.23 and h>=.1: print(datetime.fromtimestamp(t+start).strftime('%T'),round(r,2),round(h,2),v)
