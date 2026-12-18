from candidates import *
def seek(rows,wait=10):
 found=[]
 for i,(t,r,d,b) in enumerate(rows):
    if t<8:continue
    before=[row[3] for row in rows[:i] if 1<t-row[0]<=8]
    if not before:continue
    base=st.median(before)
    if b>base-1 or d>base+1 or st.pstdev(before)>.5:continue
    after=[row for row in rows[i:] if 1<=row[0]-t<wait]
    if not after or after[-1][0]-t<wait-.6:continue
    v=[row[3] for row in after]
    if st.fmean(v)-base<.75 or sum(a>=base+1 for a in v)/len(v)<.65:continue
    if not found or t-found[-1][0]>20:found.append((round(t,1),b,base,round(st.mean(v),1)))
 return found
if __name__=='__main__':
 for r in ds:
    for k in ('forward','reverse','quiet'):
        rows=control(r,k)
        print(k,seek(rows),[seek(sample(rows,j/10)) for j in range(5)])
 for p in Path('../history').glob('unlabelled-*.json'):print('amb',seek(json.load(open(p))['rows']))
