from checkfix import *
for n in range(4):
 tr=[z for j,z in enumerate(new) if j//2!=n]
 m=fit(tr)
 for j in range(2*n,2*n+2):
    print(j,NAMES[new[j][0]],predict(m,new[j][1]),[predict(m,describe([r for r in blocks[j] if e-4<=r[0]<e]))[1] for e in [5,6,7,8,9]])
print('older check on new', [predict(fit(new),x) for _,x in old[6:]])
