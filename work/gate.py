exec(open('work/posture.py').read().split('for col in [[')[0])
for col in [[3,4,5,6,7,8,9],[3,4,5],[6,7,8,9]]:
 for k in [3,5]:
  for strategy in [0,1]:
   print(col,k,strategy,end=' ')
   for group in [2,8]:
    a=''
    for i,x in enumerate(D):
     base='1' if x[4]>1.15 else '0' if x[4]<.95 else '?'
     data=[(y,j%2) for j,y in enumerate(D) if j//group!=i//group]
     pred=knn(x,data,k)
     if x[3:]==[0]*7:pred='?'
     elif base=='1':pred=base
     elif strategy and pred=='1' and min(sum((y[z]-x[z])**2 for z in col) for y,l in data if l==1)>.8:pred=base
     a+=pred
    print(a, [sum(a[i]==str(i%2) for i in range(j,24,2)) for j in (0,1)],a.count('?'),end=' ')
   print()
