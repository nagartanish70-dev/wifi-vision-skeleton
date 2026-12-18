import glob,json,time,statistics as st
for p in sorted(glob.glob('counters*')):
 d=json.load(open(p));r=d['rows']
 for i in range(0,60,5):
  z=[x for x in r if i<=x[0]<i+5]
  print(i,'rx/bcn/tx/loss',*(z[-1][j]-z[0][j] for j in range(4,8)), 'bcn std',round(st.pstdev(x[3] for x in z),2))
 a=[x for x,y in zip(r,r[1:]) if x[5]!=y[5]]
 print(len(a),len(r),max([y[0]-x[0] for x,y in zip(a,a[1:])] or [0]))
