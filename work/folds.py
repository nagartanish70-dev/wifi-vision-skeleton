from checkfix import *
def scores(x,tr):
 scale=[2,3,.8,2,3,.5,2,3,.5,1,1]
 return [min(sum(min(4,((i-j)/k)**2) for i,j,k in zip(x,y,scale))/11 for label,y in tr if l==label)**.5 for l in [0,1]]
def p(x,tr):
 a,b=scores(x,tr)
 return '?' if abs(a-b)<.1 else 's' if a<b else 'T'
allrows=old+new
for i,b in enumerate(blocks):
 tr=old+[z for j,z in enumerate(new) if j//2!=i//2]
 print(i,''.join(p(describe([r for r in b if e-4<=r[0]<e]),tr) for e in [4+k*.25 for k in range(21)]))
