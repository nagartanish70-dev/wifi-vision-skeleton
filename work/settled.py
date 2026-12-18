exec(open('../../work/replay-empty.py').read().split('for reference')[0])
import itertools
def stream(b,offset):return [(r[0]+offset,r[1:4]) for r in b]
for i in range(6,12):
 b=pat['blocks'][i]
 away=sum(empty['blocks'][8:],[])
 for name,rows in [('leave',stream(b,-8)+stream(away,-32)),('return',stream(away,-48)+stream(b,-4)[sum(r[0]<4 for r in b):])]:
    m=PatternMonitor(pat,empty)
    j=0;line=''
    for k in range(0,17):
        t=k*.25
        while j<len(rows) and rows[j][0]<t:
            m.feed(*rows[j]);j+=1
        g,reason=m.guess(t)
        line+=dict(Standing='T',Sitting='S',Uncertain='-')[g] if reason!='empty' else 'e'
    print(i,NAMES[pat['labels'][i]],name,line)
