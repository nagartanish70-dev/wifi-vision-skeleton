from scan import *
def peaks(r):
 z=series(r)
 out=[]
 for i,x in enumerate(z):
  t=x[0];window=[a for a in z[max(0,i-100):i+1] if a[0]>t-8]
  if len(window)<55 or x[0]-window[0][0]<7.6:continue
  out.append((round(S.mean(w[9] for w in window),3),t))
 top=[]
 for rate,t in sorted(out,reverse=True):
  if rate<.25:break
  if all(abs(t-v)>18 for _,v in top):top.append((rate,t))
 return sorted(top,key=lambda x:x[1])
def desc(r):
 z=series(r)
 for rate,t in peaks(r):
  v=[];v2=[]
  for a,b in [(-20,-12),(-12,-8),(-8,-4),(-4,0),(0,4),(4,8)]:
   q=[y for y in z if a<y[0]-t<=b]
   if len(q)<20: v.append('--');v2.append('--');continue
   v.append('%2d'%round(S.mean(y[9] for y in q)*100));v2.append('%.1f'%S.mean(y[7] for y in q))
  target=next((str(i)+' @'+str(round(t-s,1)) for i,s,e in ranges if s<=t<=e),'-')
  print(ts(t),target,rate,' '.join(v),'|',' '.join(v2))
if __name__=='__main__':
 for i,g in enumerate(guides):print(i+1,[(rate,round(t-g['cue'],1)) for rate,t in peaks(rows(g))])
 for r,_ in streams:desc(r)
