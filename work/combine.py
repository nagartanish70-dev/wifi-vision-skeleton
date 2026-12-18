import sys,json,glob
sys.path.insert(0,'.')
from hand_change import *
rr=[json.load(open(f)) for f in sorted(glob.glob('../hand-*.json'))]
for r in rr:
 print('session')
 for i,(label,b) in enumerate(zip(r['labels'],r['blocks'])):
    x=signature([row for row in b if row[0]>= (4 if len(r['labels'])==15 else 1)])
    print(i,label,*[round(v,1) for v in x])
