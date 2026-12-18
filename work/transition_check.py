import json,statistics as st,glob
for p in ['outputs/Chair-test.json'.lower(),*sorted(glob.glob('outputs/chair-retest*.json'))]:
 print(p)
 r=json.load(open(p))['samples']
 for i in range(8):
  x=[z for z in r if i*9<=z[0]<(i+1)*9]
  print('sit' if not i%2 else 'up ',*[str(int(z[2])) for z in x])
