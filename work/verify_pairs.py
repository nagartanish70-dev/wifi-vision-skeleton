from checkfix import *
pairs=json.load(open('../chair-pairs-1797449485.json'))
def monitor():
 m=PatternMonitor(pat,empty)
 m.add_pairs(pat,pairs)
 return m
for omit in (True,False):
 c=collections.Counter()
 finals=[]
 for i,b in enumerate(blocks):
    m=monitor()
    if omit:
        j=12+i//2*2
        del m.examples[j:j+2]
    for k,row in enumerate(b):
        m.feed(row[0],row[1:])
        g=m.guess(row[0])[0]
        if (b[k+1][0] if k+1<len(b) else 9)>4:
            c['correct' if g==NAMES[i%2] else 'unknown' if g=='Uncertain' else 'wrong']+=(b[k+1][0] if k+1<len(b) else 9)-max(4,row[0])
    finals.append(g)
 print(omit,finals,c)
m=monitor()
for t,*v in sum(empty['blocks'][8:],[]):
 m.feed(t,v)
 assert m.guess(t)[0]=='Uncertain'
print('empty OK')
for i,b in enumerate(pat['blocks'][6:],6):
 m=monitor()
 del m.examples[6:12]
 for row in b:m.feed(row[0],row[1:4])
 print(NAMES[pat['labels'][i]],m.guess(8))
