exec(open('../../work/combine.py').read().split('for r in rr:')[0])
def feat(b):
 x=signature(b)
 return [x[i] for i in (1,2,4,5,7,8)]+[x[3]-x[6],x[0]-x[6]]
def fit(tr):
 vals=[]
 for i,col in enumerate(zip(*(x for _,x in tr))):
    a,b=[fmean(x[i] for k,x in tr if (k=='right')==v) for v in [False,True]]
    sd=max(pstdev(col),[1,1,.35,.25,.35,.25,1,1][i])
    vals.append(((a+b)/2,(b-a)/sd**2))
 def raw(x):return sum((v-m)*w for v,(m,w) in zip(x,vals))
 scale=max(.001,pstdev(raw(x) for _,x in tr))
 return lambda x:round(raw(x)/scale,2)
sets=[[(l,feat([x for x in b if x[0]>=end-2])) for l,b in zip(r['labels'],r['blocks'])] for r,end in zip(rr,(6,3))]
for i,seq in enumerate(sets):
 f=fit(sets[1-i]);g=fit(sets[0]+sets[1])
 print([(l,f(x),g(x)) for l,x in seq])
live=json.load(open('../chair-live-1797449485.json'))
for i,start in enumerate(live['bounds']):
 b=[[t-start,*v] for t,v,*_ in live['rows'] if v and start<=t<start+9]
 print(i,[g(feat([r for r in b if e-2<=r[0]<e])) for e in [4,5,6,7,8,9]])
def gate(x,tr):
 sc=(1,1,.35,.25,.35,.25,1,1)
 def d(y):return math.sqrt(fmean(((a-b)/s)**2 for a,b,s in zip(x,y,sc)))
 return [round(min(d(y) for k,y in tr if (k=='right')==t),2) for t in [True,False]]
for i,seq in enumerate(sets):
 f=fit(sets[1-i])
 for l,x in seq:
    if f(x)>.25 or l=='right':print(l,f(x),gate(x,sets[1-i]))
