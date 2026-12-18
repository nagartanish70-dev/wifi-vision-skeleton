exec(open('../../work/replay-empty.py').read().split('for reference')[0])
import orig_lab,short_lab as chair_lab
for mod in (orig_lab,chair_lab):
 m=mod.PatternMonitor(pat,empty)
 print(mod.__name__)
 for i,b in enumerate(pat['blocks']):
    line=''
    for r in b:
        m.feed(i*8+r[0],r[1:4])
        g,reason=m.guess(i*8+r[0])
        line+=dict(Standing='T',Sitting='S',Uncertain='-')[g] if reason!='empty' else 'e'
    print(i,NAMES[pat['labels'][i]],line)
