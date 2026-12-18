from checkfix import *
def scores(x,tr):
 scale=[2,3,.8,2,3,.5,2,3,.5,1,1]
 return [min(sum(min(4,((i-j)/k)**2) for i,j,k in zip(x,y,scale))/11 for label,y in tr if l==label)**.5 for l in [0,1]]
def p(x,tr):
 a,b=scores(x,tr)
 return '?' if abs(a-b)<.1 else 's' if a<b else 'T'
allrows=old+new
for i,(l,x) in enumerate(allrows):
 tr=[z for j,z in enumerate(allrows) if j//2!=i//2]
 print(i,'sT'[l],p(x,tr),*[round(z,2) for z in scores(x,tr)])
for tr in [old+new[:6],old[:6]+new[:6],old,old+new]:
 print(''.join(p(x,tr) for _,x in allrows))
