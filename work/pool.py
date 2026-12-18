from pathlib import Path
p=Path('chair.py')
s=p.read_text().replace('from statistics import median, pstdev','from statistics import median, pstdev, fmean\nfrom math import dist')
i=s.index('class Chair:')
s=s[:i]+'''def signature(rows):
    if None in features(rows):
        return None
    raw,avg,beacon=zip(*(r[1:] for r in rows))
    def difference(x,y):
        return fmean(abs(a-b) for a,b in zip(x,y))
    return (pstdev(raw),pstdev(avg),pstdev(beacon),fmean(avg)-fmean(beacon),
            difference(avg,beacon),difference(raw,avg),difference(raw,beacon))


def examples(records,link):
    out=[]
    for record in records:
        if record.get('link')!=link:
            raise ValueError('Chair examples must use the same link.')
        for phase in range(8):
            x=signature([r for r in record['samples'] if phase*9+4<=r[0]<phase*9+9])
            if x is None:
                raise ValueError('Incomplete chair example.')
            out.append((x,phase%2))
    return out


def combined(x, training, baseline):
    """Use a local vote for low-variation holds, excluding flat readings."""
    if x is None:
        return baseline, 'warming up'
    if max(x[:3]) < .1:
        return None, 'flat signal'
    if x[1] > 3:
        return None, 'large change'
    if baseline==1:
        return 1, 'variation'
    near=sorted((dist(x,v),label) for v,label in training)
    if near[0][0]>.9:
        return baseline, 'variation'
    # Include ties, avoiding any preference for the lower label.
    radius=near[min(2,len(near)-1)][0]
    weights=[0.,0.]
    for distance,label in near:
        if distance>radius:
            break
        weights[label]+=1/(.25+distance)
    fraction=weights[1]/sum(weights)
    if abs(fraction-.5)<.07:
        return None, 'mixed evidence'
    return int(fraction>.5), 'matched examples'


'''+s[i:]
s=s.replace('def __init__(self, record):','def __init__(self, record, extra=()):').replace('        self.window = deque()', '''        self.training = examples([record,*extra],self.link) if extra and self.cut is not None else []
        self.window = deque()''')
s=s.replace('        self.value = None','        self.baseline = None\n        self.reason = None\n        self.value = None')
s=s.replace('            if self.guess != guess:', '''            self.baseline = guess
            if self.training:
                guess,self.reason=combined(signature(list(self.window)),self.training,guess)
            if self.guess != guess:''')
s=s.replace("                    sample=round", """                    baseline=NAMES[self.baseline] if valid and self.baseline is not None else 'Uncertain',
                    reason=self.reason if valid else None, examples=len(self.training),
                    sample=round""")
p.write_text(s)
p=Path('vision.py')
s=p.read_text().replace('            chair=Chair(json.loads(chair_path.read_text()))',"""            base_record=json.loads(chair_path.read_text())
            chair=Chair(base_record)
            training_path=ROOT.parent/'chair-training.json'
            if training_path.is_file():
                chair=Chair(base_record,json.loads(training_path.read_text())['recordings'])""")
p.write_text(s)
import json
records=[]
for f in ['../chair-retest-1797446398.json','../chair-retest-1797447093.json']:
 data=json.loads(Path(f).read_text())
 records.append({key:data[key] for key in ('link','samples')})
Path('../chair-training.json').write_text(json.dumps(dict(recordings=records)))
p=Path('chair_check.py')
s=p.read_text().replace("s['sample'],s['posture']","s['sample'],s['posture'],s['baseline']").replace("for (_,_,v),a,b","for (_,_,v,_),a,b")
p.write_text(s)
for name in ['room.html','dashboard.html']:
 p=Path(name);s=p.read_text().replace("   c.cutoff==null?", """   c.reason==='flat signal'?'Signal is flat. Both positions have produced this pattern.':
   c.reason==='mixed evidence'?'Similar readings appeared in both positions.':
   c.reason==='matched examples'?'Matches recorded chair examples · Experimental estimate':
   c.cutoff==null?""")
 p.write_text(s)
