import json,sys,collections
sys.path.insert(0,'.')
from chair_lab import PatternMonitor,NAMES
pat=json.load(open('../chair-pattern-1797447903.json'))
empty=json.load(open('../chair-empty-1797448233.json'))
for reference in [None,empty]:
 def replay(rows,start,end):
    m=PatternMonitor(pat,reference)
    i=0
    answers=[]
    for j in range(start*2,end*2+1):
        t=j/2
        while i<len(rows) and rows[i][0]<t:
            r=rows[i]
            m.feed(r[0],r[1:4])
            i+=1
        answers.append(m.guess(t))
    return answers
 print('filter',bool(reference),collections.Counter(replay(sum(empty['blocks'][8:],[]),36,48)))
 print([(NAMES[l],replay(b,8,8)[0]) for l,b in zip(pat['labels'][6:],pat['blocks'][6:])])
