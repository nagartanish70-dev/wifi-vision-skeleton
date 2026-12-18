from checkfix import *
from pathlib import Path
def edit(name,fn):
 p=Path(name)
 p.write_text(fn(p.read_text()))
def cut(s,a,b):return s[:s.index(a)]+s[s.index(b,s.index(a)):]
latest=json.loads(Path('../chair-latest.json').read_text())
assert latest['time']==1797449485 and latest['link']==pat['link'] and len(blocks)==8
Path('../chair-pairs-1797449485.json').write_text(json.dumps(dict(link=latest['link'],labels=[0,1]*4,blocks=blocks)))
s=Path('chair.py').read_text()
s=cut(s,'    def learn_front','    def reset')
s=s.replace('        self.front_level = None\n','').replace('        self.recent_levels=deque(maxlen=3)\n','').replace('        self.recent_levels.append((now,self.value))\n','').replace('self.refine(pattern,now)','pattern').replace('self.refine(monitor.guess(now),self.last)','monitor.guess(now)')
Path('chair.py').write_text(s)
edit('test_chair.py',lambda s:s.split('class FrontTests')[0])
edit('start-room.sh',lambda s:s.replace('--chair-front ../chair-solo-1797449064-standing.json','--chair-pairs ../chair-pairs-1797449485.json'))
s=Path('vision.py').read_text().replace('--chair-front','--chair-pairs').replace('Confirmed front standing recording.','Additional high-rate sitting and standing rounds.')
s=cut(s,'    if pattern and a.chair_front:', '    result_path=')
s=s.replace('                pattern=candidate','''                if a.chair_pairs:
                    try:
                        candidate.add_pairs(json.loads(a.chair_pattern.read_text()),
                                            json.loads(a.chair_pairs.read_text()))
                    except (KeyError,TypeError,OSError,ValueError,IndexError) as exc:
                        print('Skipping paired calibration',exc)
                pattern=candidate''')
Path('vision.py').write_text(s)
for name in ('room.html','dashboard.html'):
 edit(name,lambda s:s.replace("   c.pattern==='front'?'Signal resembles your standing test in front of the chair. Experimental estimate.':","   c.pattern==='pairs'?'4-second Wi-Fi pattern · Compared with seated and standing examples. Experimental.':"))
s=Path('chair_lab.py').read_text()
s=s.replace('class PatternMonitor:', '''# Feature scales for each median, percentile spread, mean step and the two
# channel differences. Cap each contribution so a single spike cannot dominate.
SCALES=(2,3,.8,2,3,.5,2,3,.5,1,1)


def nearest_pose(examples,vector):
    def distance(ref):
        terms=(min(4,((a-b)/scale)**2) for a,b,scale in zip(vector,ref,SCALES))
        return math.sqrt(sum(terms)/len(SCALES))
    a,b=[min(distance(ref) for label,ref in examples if label==k) for k in (0,1)]
    if min(a,b)>1.2 or abs(a-b)<.1:
        return 'Uncertain'
    return NAMES[int(b<a)]


class PatternMonitor:''')
s=s.replace('        self.empty_level=None','        self.examples=[]\n        self.empty_level=None')
s=s.replace('    def screen(self,vector):','''    def add_pairs(self,original,pairs):
        # Use prompt labels only. Never learn from previous predictions.
        examples=[]
        for record,end,count in ((original,8,12),(pairs,9,8)):
            labels=record['labels']
            if (record['link']!=self.link or len(record['blocks'])!=count or len(labels)!=count
                    or labels.count(0)!=count//2 or labels.count(1)!=count//2):
                raise ValueError('Mismatched or incomplete calibration')
            for label,block in zip(labels,record['blocks']):
                vector=describe([row for row in block if end-4<=row[0]<end])
                if vector is None or not all(math.isfinite(x) for x in vector):
                    raise ValueError('Missing posture readings')
                examples.append((label,vector))
        self.examples=examples

    def screen(self,vector):''')
s=s.replace('        answer=predict(self.model,vector)','        answer=nearest_pose(self.examples,vector) if self.examples else predict(self.model,vector)').replace("        return answer,'mixed' if answer=='Uncertain' else 'pattern'", """        if answer=='Uncertain':
            return answer,'mixed'
        return answer,'pairs' if self.examples else 'pattern'""")
Path('chair_lab.py').write_text(s)
