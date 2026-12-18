from pathlib import Path
def edit(name,*pairs):
 p=Path(name)
 s=(Path('../../work/passages/before')/name).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b,1)
 p.write_text(s)
edit('passage.py',
('        self.last_hit = None','''        self.last_hit = None
        self.events = deque(maxlen=5)'''),
('        self.trial = DirectionTrial()', '''        self.trial = DirectionTrial()
        self.early_at = self.early_until = self.rise_at = None
        self.quiet_at = None
        self.history = deque(maxlen=125)'''),
('        for at, changed in q:', '''        recent_n = recent_changes = 0
        for at, changed in q:
            if t-at < 2:
                recent_n += 1
                recent_changes += changed'''),
('        while self.candidates and', '''        if not self.history or t-self.history[-1][0] >= .5:
            self.history.append((t,self.rate))
        # A provisional cue only. Never increment the passage count here.
        older_n = counts[4]-recent_n
        if (not cooling and not self.rising and span>=11.6 and min(counts[2:4])>=24
                and min(older_n,recent_n)>=12 and (c+d)/2<=.12 and e>=.40
                and recent_changes/recent_n>=.25 and (changes[4]-recent_changes)/older_n>=.25):
            if self.early_until is None or t>self.early_until:
                self.early_at = t
            self.early_until = t+3
        if self.early_until is not None and t>self.early_until and not self.rising:
            self.early_at = self.early_until = None
        if cooling and self.highlight and self.quiet_at is None and counts[4]>=24 and e<=.12:
            self.quiet_at = t
        while self.candidates and'''),
('        self.rising = bool(self.candidates)', '''        self.rising = bool(self.candidates)
        if self.rising and self.rise_at is None:
            self.rise_at = t
        if not self.rising:
            self.rise_at = None'''),
('            self.count += 1','''            self.count += 1
            self.quiet_at = None
            self.events.appendleft((t,round(peak*100)))
            self.early_lead = round(t-self.early_at,1) if self.early_at is not None else None
            self.rise_lead = round(t-self.rise_at,1)
            self.early_at = self.early_until = self.rise_at = None'''),
('        return dict(trial=self.trial.state(t,fresh),method=self.method, count=self.count, age=age,', '''        return dict(trial=self.trial.state(t,fresh),method=self.method, count=self.count, age=age,
                    early=bool(fresh and self.early_until is not None and t<=self.early_until),
                    quiet=bool(fresh and self.quiet_at is not None and t-self.quiet_at<6),
                    events=[[int(t-at),peak] for at,peak in self.events],
                    history=[[round(t-at,1),rate] for at,rate in self.history if 0<=t-at<=60],'''))
edit('walk_compare.py',
('        self.automatic=deque(maxlen=5)', '''        self.passages=deque(maxlen=5)
        for path in sorted(folder.glob('beacon-burst-*.json'),reverse=True):
            try:
                self.note_passage(json.loads(path.read_text()),loading=True)
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if len(self.passages)==self.passages.maxlen:
                break
        self.automatic=deque(maxlen=5)'''),
('    def note_automatic(self,record,loading=False):', '''    def note_passage(self,record,loading=False):
        if record.get('link')!=self.shadow.link or record.get('method')!=Passage.method:
            return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        item=dict(stamp=stamp,peak=round(100*record['peak_rate']),
                  duration=round(record['duration'],1),guided=bool(record['during_test']),
                  early_lead=record.get('early_lead'),rise_lead=record.get('rise_lead'))
        if loading:self.passages.append(item)
        else:self.passages.appendleft(item)

    def note_automatic(self,record,loading=False):'''),
('        self.test_rising=cue is not None and self.passage.rising_after(cue)', '''        self.test_rising=cue is not None and self.passage.rising_after(cue)
        self.test_early=(cue is not None and self.passage.early_at is not None
                         and self.passage.early_at-4>=cue)'''),
('        self.test_rising=False\n\n    def begin', '        self.test_rising=self.test_early=False\n\n    def begin'),
('        self.test_rising=False\n        self.main_hits', '        self.test_rising=self.test_early=False\n        self.main_hits'),
('                    map_method=MAP_METHOD,','                    map_method=MAP_METHOD,passages=list(self.passages),test_early=self.test_early,'))
edit('vision.py',
("""                            try:
                                save_new(ROOT.parent/'history'/f'beacon-burst-{time.time_ns()}.json',
                                         dict(link=route.link,method=burst.method,verified=False,
                                              observed_unix=time.time(),duration=now-burst.burst_start,
                                              peak_rate=burst.peak,settled_rate=burst.settled,
                                              during_test=cue is not None and burst.after(cue)))""",
"""                            event=dict(link=route.link,method=burst.method,verified=False,
                                       observed_unix=time.time(),duration=now-burst.burst_start,
                                       early_lead=burst.early_lead,rise_lead=burst.rise_lead,
                                       peak_rate=burst.peak,settled_rate=burst.settled,
                                       during_test=cue is not None and burst.after(cue))
                            walk.compare.note_passage(event)
                            try:
                                save_new(ROOT.parent/'history'/f'beacon-burst-{time.time_ns()}.json',event)"""))
