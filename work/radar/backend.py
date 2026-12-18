from pathlib import Path
p=Path('passage.py')
s=p.read_text().replace('    def after(self, cue):','''    def rising_after(self, cue):
        # Qualify the start of the active interval, not its quiet baseline.
        return self.rising and self.candidates[-1][0]-8 >= cue

    def after(self, cue):''')
s+="""

def recorded_rise(data):
    \"\"\"Recover the first qualifying provisional cue in earlier recordings.\"\"\"
    detector = Passage()
    gaps = iter(data.get('gaps', []))
    gap = next(gaps, None)
    for (t, _, _, beacon), (_, counter) in zip(data['rows'], data['counters'], strict=True):
        if t > data['end']:
            break
        while gap and gap[0] <= t:
            detector.reset()
            gap = next(gaps, None)
        detector.observe(t, beacon, counter)
        if detector.rising_after(data['cue']):
            return round(t-data['cue'], 2)
    return None
"""
p.write_text(s)
p=Path('walk_compare.py')
s=p.read_text().replace('import Passage, recorded_hits','import Passage, recorded_hits, recorded_rise')
s=s.replace('        self.passage.reset()', '        self.passage.reset()\n        self.test_rising=False').replace('        self.passage_hits=[]','        self.passage_hits=[]\n        self.rise=None\n        self.test_rising=False')
s=s.replace("        pc=data.get('label')", """        rise_live=burst_live and 'passage_rise' in data
        rise=data['passage_rise'] if rise_live else recorded_rise(data)
        duration=max(0,data['end']-data['cue'])
        lead=round(max(0,duration-bursts[0]),2) if bursts else None
        pc=data.get('label')""")
s=s.replace("seconds=r['seconds'],fresh=", """rise=rise,rise_replay=not rise_live,lead=lead,gaps=len(data.get('gaps',[])),
                   seconds=r['seconds'],fresh=""")
s=s.replace('        if cue is not None and t>=cue:', '''        self.test_rising=cue is not None and self.passage.rising_after(cue)
        if self.test_rising and self.rise is None:
            self.rise=round(t-cue,2)
        if cue is not None and t>=cue:''')
s=s.replace('passage=self.passage.state(t),','rise=self.rise,test_rising=self.test_rising,\n                    passage=self.passage.state(t),')
p.write_text(s)
p=Path('walk_session.py')
s=p.read_text().replace('    def state(self,t):','    def state(self,t,trace=None):')
s=s.replace('        if self.compare:info["compare"]', '''        if self.running and trace is not None:
            end=min(t,self.deadline)
            rows=[r for r in trace.rows if self.baseline<=r[0]<=end]
            info.update(elapsed=round(max(0,end-self.cue),2),fresh=self.fresh_count(rows),
                        gaps=sum(self.begin<=at<=end for at,_ in trace.breaks))
        if self.compare:info["compare"]''')
s=s.replace('    def finish(self,t,trace,model,expected,reason=', '''    def fresh_count(self,rows):
        return sum(b[5] is not None and a[5] is not None and b[5]>a[5]
                   for a,b in zip(rows,rows[1:]) if b[0]>=self.cue)

    def finish(self,t,trace,model,expected,reason=''')
a=s.index('            fresh=sum(');b=s.index('            limited=',a)
s=s[:a]+'''            fresh=self.fresh_count(sampled)
'''+s[b:]
s=s.replace("                data['passage_hits']","                data['passage_rise']=self.compare.rise\n                data['passage_hits']")
p.write_text(s)
p=Path('vision.py')
p.write_text(p.read_text().replace('walk.state(now)','walk.state(now,trace)'))
