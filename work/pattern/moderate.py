from review import *
from collections import deque
ranges=[(j,g['start_unix']+g['cue'],g['start_unix']+g['end']) for j,g in enumerate(guides,1)]
def features(r):
 last=None;box=deque()
 for a,b in zip(r,r[1:]):
  t=b[0]
  if b[5]<a[5] or t-a[0]>=.65:last=None;box.clear()
  if b[5]<=a[5]:continue
  if last is None or t-last[0]>=.65:box.clear();last=b;continue
  box.append((t,int(b[3]!=last[3]),b[3],b[2],b[1]))
  last=b
  while box and t-box[0][0]>=20:box.popleft()
  if not box or t-box[0][0]<19.6:continue
  chunks=[[] for _ in range(5)]
  for at,x,*v in box:chunks[4-int((t-at)//4)].append(x)
  if min(map(len,chunks))<24:continue
  yield t,[sum(q)/len(q) for q in chunks]
def search(features,conf):
 hits=[]
 for t,(a,b,c,d,e) in features:
  pre=(a+b)/2;mid=(c+d)/2
  if pre<=conf[0] and mid>=conf[1] and min(c,d)>=conf[2] and e<=conf[3] and mid-e>=conf[4] and mid-pre>=conf[5] and (not hits or t-hits[-1][0]>28):
   hits.append((t,[round(k,2) for k in (a,b,c,d,e)]))
 return hits
def ts(t):return datetime.fromtimestamp(t).strftime('%d %H:%M:%S')
if __name__=='__main__':
 fs=[list(features(rows(g))) for g in guides+seated]
 bg=[list(features(r)) for r,br in streams]
 print('covered seconds',sum(len(x) for x in bg)/9.5)
 for conf in [(.15,.30,.2,.2,.15,.15),(.15,.30,.2,.25,.15,.15),(.15,.35,.2,.25,.15,.2),(.15,.30,.2,.3,.12,.2)]:
  print('conf',conf)
  for i,f in enumerate(fs):print(i+1,[(round(t-guides[i]['cue'],2) if i<7 else t,x) for t,x in search(f,conf)])
  for f in bg:
   for t,x in search(f,conf):
    label=next((j for j,s,e in ranges if s+10<=t<=e),'-')
    print(label,ts(t),x)
