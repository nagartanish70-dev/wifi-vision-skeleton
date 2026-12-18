import sys,statistics as S, math
sys.path.insert(0,'.')
from evaluate_recovery import *
guides=[read(p) for p in sorted(HISTORY.glob('guided-stair-*.json'))[:7]]
seated=[read(p) for p in sorted(HISTORY.glob('pc-control-*.json'))]
link=guides[0]['link']
def rows(g):return [[*x,*c] for x,c in zip(g['rows'],g['counters'])]
def series(r):
 return [(b[0],b[1],b[2],b[3],b[4]-a[4],b[5]-a[5],*[abs(b[j]-a[j]) for j in (1,2,3)],int(b[3]!=a[3])) for a,b in zip(r,r[1:]) if b[5]>a[5]]
def stats(s):
 return [*(S.pstdev(c) for c in list(zip(*s))[1:4]),*(S.mean(c) for c in list(zip(*s))[4:])]
sources=sorted(HISTORY.glob('stair-debug-*.json'))+sorted((HISTORY.parent.parent/'work/stair-audit').glob('counters-*.json'))
streams=continuous(sources,link)
if __name__=='__main__':
 for i,g in enumerate(guides+seated):
  r=series(rows(g)); c=g['cue'];dur=g['end']-c
  print(i+1)
  intervals=[(c-12,c-6),(c-6,c)]+[(c+dur*j/5,c+dur*(j+1)/5) for j in range(5)]
  for a,b in intervals:
   z=[x for x in r if a<=x[0]<b]
   if z: print(round(a-c,1),*[round(v,2) for v in stats(z)])
 for r,_ in streams:print('stream',r[0][0],r[-1][0],len(r))
