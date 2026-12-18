exec(open('../../work/replay-empty.py').read().split('for reference')[0])
from chair_lab import *
live=json.load(open('../chair-live-1797449485.json'))
blocks=[[[t-start,*v] for t,v,*_ in live['rows'] if v and start<=t<start+9] for start in live['bounds']]
old=[(l,describe([r for r in b if r[0]>=4])) for b,l in zip(pat['blocks'],pat['labels'])]
new=[(i%2,describe([r for r in b if r[0]>=5])) for i,b in enumerate(blocks)]
if __name__=='__main__':
 for i,(l,x) in enumerate(old+new):
    print(i,NAMES[l],*[round(v,2) for v in x])
 for tr in [new[:6],new,old+new,old[:6]+new]:
    model=fit(tr)
    print(''.join({'Sitting':'s','Standing':'T','Uncertain':'?'}[predict(model,x)] for _,x in old+new))
