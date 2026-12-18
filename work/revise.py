from pathlib import Path
p=Path('chair.py')
s=p.read_text().replace('from statistics import median','from statistics import median, pstdev')
a=s.index('class Chair:')
s=s[:a]+'''def variability(rows):
    if features(rows)[1] is None:
        return None
    return pstdev(row[2] for row in rows)


def boundary(levels):
    if None in levels:
        return None
    low, high = median(levels[::2]), median(levels[1::2])
    if high-low < .35:
        return None
    return (low + high)/2


def classify_change(cut, value):
    if cut is None or value is None or value>3 or abs(value-cut)<.10:
        return None
    return int(value>cut)


def train_change(rows):
    levels=[variability([r for r in rows if 9*i+4 <= r[0] < 9*i+9]) for i in range(8)]
    checks=[]
    for i in range(0,8,2):
        cut=boundary(levels[:i]+levels[i+2:])
        checks.extend(classify_change(cut,v) for v in levels[i:i+2])
    if any(checks[i::2].count(i)<2 or (1-i) in checks[i::2] for i in (0,1)):
        return None,checks
    return boundary(levels),checks


'''+s[a:]
s=s.replace('        self.window = deque()', '''        self.cut, checks = train_change(record['samples'])
        if self.cut is not None:
            self.checks = checks
        self.window = deque()
        self.snapshots = deque(maxlen=1600)''')
s=s.replace('        self.window.clear()', '        self.window.clear()\n        self.snapshots.clear()\n        self.change = None')
s=s.replace('        if self.model:\n            values', '        if self.model or self.cut is not None:\n            values')
s=s.replace('            guess = estimate(self.model,values)', '''            self.change = variability(list(self.window))
            guess = (classify_change(self.cut,self.change) if self.cut is not None
                     else estimate(self.model,values))''')
s=s.replace('    def state(self, now):','''        current = self.state(now)
        self.snapshots.append((current['sample'], current['posture'], list(self.window)))

    def report(self, stamps):
        if not isinstance(stamps,list) or len(stamps)!=8 or any(type(t)!=int for t in stamps):
            raise ValueError('Expected eight completed holds.')
        if any(b-a < 7500 for a,b in zip(stamps,stamps[1:])):
            raise ValueError('Incomplete holds. Repeat the silent test.')
        snapshots = {t:(label,window) for t,label,window in self.snapshots}
        if any(t not in snapshots for t in stamps):
            raise ValueError('Test expired or link changed. Please repeat.')
        answers=[snapshots[t][0] for t in stamps]
        samples=[]
        for i,t in enumerate(stamps):
            window=snapshots[t][1]
            for row in window:
                samples.append([round(9*i+8.99+(row[0]-window[-1][0]),4),*row[1:]])
        return dict(link=self.link, answers=answers, samples=samples,
                    threshold=self.cut, correct=sum(v==NAMES[i%2] for i,v in enumerate(answers)),
                    uncertain=answers.count('Uncertain'))

    def state(self, now):''')
s=s.replace('now-self.since>=.9','(self.cut is not None or now-self.since>=.9)')
s=s.replace('return dict(trained=bool(self.model), ready=valid,','''return dict(trained=bool(self.model) or self.cut is not None, ready=valid,
                    sample=round(self.last*1000) if valid else None,
                    change=self.change if valid else None, cutoff=self.cut,''')
s=s.replace("source='5-second medians'","source='5-second variation' if self.cut is not None else '5-second medians'")
p.write_text(s)
