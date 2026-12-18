from moderate_run import *
for j,g in enumerate(guides,1):
 print(j,ts(g['start_unix']),ts(g['start_unix']+g['cue']),g['end']-g['cue'])
def inspect(t,r):
 print(ts(t),end=' ')
 for k in range(1,4):
  print([round(S.mean([v[k] for v in r if t+a<=v[0]<t+a+4]),1) if r[-1][0]>t+a else '-' for a in range(-20,8,4)],end=' ')
 print()
for rbr,fs in zip(streams,bg):
 r,br=rbr
 print(ts(r[0][0]),ts(r[-1][0]),len(br))
 for t,x in run(fs,.12,.35,.25,.80):
  print(next((j for j,s,e in ranges if s+10<=t<=e),'-'),x,end=' ');inspect(t,r)
