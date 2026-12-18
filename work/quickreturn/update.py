from pathlib import Path
def patch(file,changes):
 p=Path(file)
 s=(Path(__file__).parent/'before'/file).read_text()
 assert p.read_text()==s
 for a,b in changes:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 p.write_text(s)
patch('passage.py',[
 ("    gradual_method = 'gradual-rise-v1'", """    gradual_method = 'gradual-rise-v1'
    resumed_method = 'resumed-activity-v1'"""),
 ('        self.gradual_at = self.gradual_event = None','''        self.gradual_at = self.gradual_event = None
        self.resume_hit=self.resume_short=self.resumed_at=self.resume_event=None'''),
 ('        self.trial.track(t,self)','''        self.trial.track(t,self)
        self._check_resumed(t)

    def _check_resumed(self,t):
        """One advisory per burst during cooldown. No direction or count change."""
        self.resume_event=None
        if self.matched:
            self.resume_hit=t
            self.resume_short=self.resumed_at=None
            return
        if (self.resume_hit is None or self.resumed_at is not None or
                self.fresh!=t or not self.ready or t-self.resume_hit>25):
            return
        if self.short.triggered:
            self.resume_short=t
        if (t-self.resume_hit<4 or self.resume_short is None or t-self.resume_short>4):
            return
        # Require a lull, then two consecutive active two-second intervals.
        counts=[0]*3
        changes=[0]*3
        for at,changed in reversed(self.changes):
            if t-at>=6:break
            i=int((t-at)//2)
            counts[i]+=1
            changes[i]+=changed
        if min(counts)<12:return
        now,prior,lull=[n/k for n,k in zip(changes,counts)]
        if lull<=.12 and min(now,prior)>=.25 and (prior+now)/2>=.40:
            self.resumed_at=t
            self.resume_event=dict(method=self.resumed_method,after_seconds=round(t-self.resume_hit,2),
                                   rates=[round(100*x) for x in (lull,prior,now)])'''),
 ('                    gradual=bool(fresh', '''                    resumed=bool(fresh and self.resumed_at is not None and 0<=t-self.resumed_at<6),
                    gradual=bool(fresh''')])
patch('walk_compare.py',[
 ('        self.passages=deque(maxlen=5)',"""        self.last_resumed=None
        for path in sorted(folder.glob('resumed-activity-*.json'),reverse=True):
            try:
                self.note_resumed(json.loads(path.read_text()))
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if self.last_resumed:break
        self.passages=deque(maxlen=5)"""),
 ('    def note_gradual(self,record,loading=False):',"""    def note_resumed(self,record):
        if record.get('link')!=self.shadow.link or record.get('method')!=Passage.resumed_method:return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        self.last_resumed=dict(stamp=stamp,after_seconds=round(record['after_seconds'],1),
                               guided=bool(record['during_test']))

    def note_gradual(self,record,loading=False):"""),
 ('                    free_seconds=int(self.free_seconds),','                    last_resumed=self.last_resumed,free_seconds=int(self.free_seconds),')])
patch('vision.py',[
 ('                        if burst.gradual_event is not None:',"""                        if burst.resume_event is not None:
                            from recordings import save_new
                            event=dict(burst.resume_event,observed_unix=time.time(),link=route.link,
                                       during_test=walk.running,verified=False)
                            walk.compare.note_resumed(event)
                            try:
                                save_new(ROOT.parent/'history'/f'resumed-activity-{time.time_ns()}.json',event)
                            except OSError as exc:
                                history.error=f'Could not log resumed activity: {exc}'
                        if burst.gradual_event is not None:""")])
patch('walk_controls.html',[
 ('     <div id="wcAutoList"></div>', '''     <div id="wcAutoList"></div>
     <div id="wcResumed" hidden></div>'''),
 ('  const active=usable&&b.active&&', '''  const resumed=usable&&b.resumed&&(!w.running||(inTest&&c.passage_hits.length>0));
  const active=!resumed&&usable&&b.active&&'''),
 ('  const early=gradual||quick||','  const early=resumed||gradual||quick||'),
 ('quick:quick&&!gradual', 'quick:quick&&!resumed&&!gradual'),
 ("early:gradual?'Gradual rise'", "early:resumed?'Activity resumed':gradual?'Gradual rise'"),
 ("early:gradual?'Wi-Fi activity", "early:resumed?'Another signal change followed a brief lull. A second passage is unconfirmed.':gradual?'Wi-Fi activity"),
 ("  const log=c.passages??[];", """  const follow=c.last_resumed;
  el('wcResumed').hidden=!follow;
  if(follow)write('wcResumed','Last resumed activity · '+follow.stamp+' · '+seconds(follow.after_seconds)+
   ' after a burst'+(follow.guided?' · Test':'')+' · Provisional');
  const log=c.passages??[];""")])
