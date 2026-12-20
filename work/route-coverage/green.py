from windows import *
src=Path('passage.py').read_text()
target='''        # If the transition was gradual, require another four seconds of
        # elevated readings before starting a separate slowdown check.
        if (not cooling and self.ready and self.supported and not self.candidates
                and self.gradual_at is not None and 4 <= t-self.gradual_at <= 8
                and min(d,e)>=.25 and (d+e)/2>=.35):
            self.candidates.append((t,(d+e)/2))
'''
src=src.replace('        # A later crest',target+'        # A later crest')
g={};exec(src,g)
def check(d):
 l=[[],[]];ps=[Passage(),g['Passage']()]
 for t,i,drv,v,rx,c,*_ in rows(d):
  for p,a in zip(ps,l):
   p.observe(t,v,c)
   if p.matched:a.append(stamp(d,t))
 return l
for path in sorted([*h.glob('stair-debug-*'),*h.glob('guided-*'),*h.glob('pc-control-*'),*h.glob('turn-walk-*')]):
 d=load_record(path)
 a,b=check(d)
 if a!=b: print(path.name,a,b)
