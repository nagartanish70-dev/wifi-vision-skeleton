from checkfix import *
def rel(x):return [x[3]-x[6],x[0]-x[6],x[9],x[4]-x[7],x[5]-x[8],x[10],x[7],x[8],x[1],x[2],x[4]]
for dataset in [new,old+new]:
 for j,(label,vec) in enumerate(dataset):
    tr=[(l,rel(x)) for i,(l,x) in enumerate(dataset) if i//2!=j//2]
    print(j,NAMES[label],predict(fit(tr),rel(vec)))
 print(fit([(l,rel(x)) for l,x in dataset]))
