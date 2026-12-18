from moderate import *
def run(fs, Q=.15,B=.35,F=.25,C=.75):
 hits=[]
 for t,(a,b,c,d,e) in fs:
  pre=(a+b)/2;mid=(c+d)/2
  if pre<=Q and mid>=B and min(c,d)>=F and e<=C*mid and mid-pre>=.2 and (not hits or t-hits[-1][0]>25):
   hits.append((t,[round(k,2) for k in (a,b,c,d,e)]))
 return hits
data=[list(features(rows(g))) for g in guides+seated]
bg=[list(features(r)) for r,_ in streams]
if __name__=='__main__':
 for cfg in [(),(.15,.35,.2,.8),(.12,.35,.25,.8),(.12,.35,.25,.7)]:
  print(cfg)
  for g,fs in zip(guides+seated,data):
   print([(round(t-g['cue'],1),x) for t,x in run(fs,*cfg)])
  print([(next((j for j,s,e in ranges if s+10<=t<=e),'-'),ts(t)) for fs in bg for t,x in run(fs,*cfg)])
