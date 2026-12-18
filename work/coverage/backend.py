from pathlib import Path
def edit(name,*pairs):
 p=Path(name)
 s=(Path('../../work/coverage/before')/name).read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b,1)
 p.write_text(s)
edit('passage.py',('from direction_trial import DirectionTrial','from direction_trial import DirectionTrial\nfrom short_motion import ShortMotion'),
('        self.count = 0','        self.short = ShortMotion()\n        self.count = 0'),
('        self.trial = DirectionTrial()', '        self.short.reset()\n        self.trial = DirectionTrial()'),
('        self._sample(t,beacon,counter)','        self._sample(t,beacon,counter)\n        self.short.observe(t,beacon,counter)'),
('        return dict(trial=self.trial.state(t,fresh),','        return dict(short=self.short.state(t),trial=self.trial.state(t,fresh),'))
edit('walk_session.py',
('from recordings import save_new','from recordings import save_new\nfrom short_motion import Coverage, SPOTS, STILL, MOVE, FINISH, score_spot'),
('        self.compare=None','        self.compare=None\n        self.coverage=self.spot=None'),
('            self.compare=Compare(self.folder,walks)','            self.compare=Compare(self.folder,walks)\n            self.coverage=Coverage(self.folder,self.compare.shadow.link)'),
("        if kind not in ('walk','down','pc') or (kind!='walk' and delay!=0):","""        spot=kind[5:] if isinstance(kind,str) and kind.startswith('spot-') else None
        if ((kind not in ('walk','down','pc') and (spot not in SPOTS or self.coverage is None))
                or (kind!='walk' and delay!=0)):"""),
("        self.pc=kind=='pc'", "        self.spot=spot\n        self.pc=kind=='pc'"),
("        self.direction=None if self.pc else", "        self.direction=None if self.pc or self.spot else"),
('        self.deadline=self.cue+(90 if self.pc else 180)', '''        self.deadline=self.cue+(90 if self.pc else 180)
        if self.spot:
            self.cue=self.baseline+STILL
            self.deadline=self.cue+MOVE+FINISH'''),
('        if self.running and self.pc:', '''        if self.coverage:info['coverage']=self.coverage.state()
        if self.running and self.spot:
            phase,end=(('spot-still',self.cue) if t<self.cue else
                       ('spot-move',self.cue+MOVE) if t<self.cue+MOVE else ('spot-finish',self.deadline))
            info.update(spot=self.spot,phase=phase,seconds=max(0,math.ceil(end-t)))
        elif self.running and self.pc:'''),
("or self.pc or t<self.cue", "or self.pc or self.spot or t<self.cue"),
("('Completed' if self.pc else 'Time limit')", "('Completed' if self.pc or self.spot else 'Time limit')"),
('            if self.compare:\n                from direction_trial', '''            if self.spot:
                data.update(schema='spot-check-v1',spot=self.spot,label='short-motion',label_source='spot')
                data['check']=score_spot(data)
            elif self.compare:
                from direction_trial'''),
("            prefix='pc-control' if", "            prefix='spot-check' if self.spot else 'pc-control' if"),
('        if self.compare:self.compare.add(self.pending)',"""        if self.spot:self.coverage.add(self.pending['check'])
        elif self.compare:self.compare.add(self.pending)"""))
edit('vision.py',
("                            kind=payload.get('kind','walk')","""                            kind=payload.get('kind','walk')
                            if isinstance(kind,str) and kind.startswith('spot-') and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before a spot check.')"""),
('                        if burst.matched:',"""                        if burst.short.triggered:
                            from recordings import save_new
                            try:
                                save_new(ROOT.parent/'history'/f'short-motion-{time.time_ns()}.json',
                                         dict(link=route.link,method=burst.short.state(now)['method'],
                                              observed_unix=time.time(),rate=burst.short.rate,
                                              during_test=cue is not None,verified=False))
                            except OSError as exc:
                                history.error=f'Could not log short activity: {exc}'
                        if burst.matched:"""))
