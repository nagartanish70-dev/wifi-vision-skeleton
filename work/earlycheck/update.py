from pathlib import Path
root=Path(__file__).parent/'before'
def patch(name,changes):
 s=(root/name).read_text()
 assert Path(name).read_text()==s
 for a,b in changes:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 Path(name).write_text(s)
patch('passage.py',[
 ('        self.gradual_at = None','        self.gradual_at = self.gradual_event = None'),
 ('        self._sample(t,beacon,counter)','        self.gradual_event=None\n        self._sample(t,beacon,counter)'),
 ('            self.gradual_at=t\n','''            self.gradual_at=t
            self.gradual_event=dict(method=self.gradual_method,quiet_rate=round((a+b)/2,4),
                                    transition_rate=round(c,4),peak_rate=round((d+e)/2,4))
''')])
patch('walk_compare.py',[
 ('from passage import Passage, recorded_hits, recorded_rise', 'from passage import Passage, recorded_hits, recorded_rise\nfrom short_motion import METHOD as SHORT_METHOD'),
 ('        self.passages=deque(maxlen=5)', '''        self.gradual_log=deque(maxlen=5)
        self.free_seconds=0.
        self.free_count=0
        self.free_sample=None
        for path in sorted(folder.glob('gradual-rise-*.json'),reverse=True):
            try:
                self.note_gradual(json.loads(path.read_text()),loading=True)
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if len(self.gradual_log)==self.gradual_log.maxlen:break
        self.passages=deque(maxlen=5)'''),
 ('    def note_passage(self,record,loading=False):','''    def note_gradual(self,record,loading=False):
        if record.get('link')!=self.shadow.link or record.get('method')!=Passage.gradual_method:return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        item=dict(stamp=stamp,guided=bool(record['during_test']),
                  rates=[round(100*record[k]) for k in ('quiet_rate','transition_rate','peak_rate')])
        if loading:self.gradual_log.append(item)
        else:
            self.gradual_log.appendleft(item)
            if not item['guided']:self.free_count+=1

    def note_passage(self,record,loading=False):'''),
 ('        self.shadow.reset()','        self.free_sample=None\n        self.shadow.reset()'),
 ('        self.rise=self.gradual=None','        self.rise=self.gradual=self.first_short=None\n        self.free_sample=None'),
 ('        self.test_rising=cue is not None', '''        # Time only fresh samples outside tests. A pause or restart never adds exposure.
        if cue is not None or not self.passage.ready:
            self.free_sample=None
        elif self.passage.fresh==t:
            if self.free_sample is not None and 0<t-self.free_sample<.65:
                self.free_seconds+=t-self.free_sample
            self.free_sample=t
        if (cue is not None and self.first_short is None and t-cue>=3
                and self.passage.short.detected):
            self.first_short=round(t-cue,2)
        self.test_rising=cue is not None'''),
 ('                    rise=self.rise,gradual=self.gradual,test_rising=self.test_rising,','''                    rise=self.rise,gradual=self.gradual,test_rising=self.test_rising,
                    first_short=self.first_short,gradual_log=list(self.gradual_log),
                    free_seconds=int(self.free_seconds),free_count=self.free_count,'''),
 ('from short_motion import METHOD as SHORT_METHOD\n','')])
patch('vision.py',[
 ('                        if burst.short.triggered:', '''                        if burst.gradual_event is not None:
                            from recordings import save_new
                            event=dict(burst.gradual_event,observed_unix=time.time(),link=route.link,
                                       during_test=walk.running,verified=False)
                            walk.compare.note_gradual(event)
                            try:
                                save_new(ROOT.parent/'history'/f'gradual-rise-{time.time_ns()}.json',event)
                            except OSError as exc:
                                history.error=f'Could not log gradual rise: {exc}'
                        if burst.short.triggered:''')])
patch('walk_session.py',[
 ('from short_motion import Coverage,', 'from short_motion import METHOD as SHORT_METHOD, Coverage,'),
 ("                data['gradual_rise']=self.compare.gradual","""                data['gradual_rise']=self.compare.gradual
                data['first_short']=self.compare.first_short
                data['short_method']=SHORT_METHOD""")])
patch('turn_walk.py',[
 ('from passage import Passage','from passage import Passage\nfrom short_motion import METHOD as SHORT_METHOD'),
 ('def replay_gradual(data):','def replay_cues(data):'),
 ('    gap=next(breaks,None)\n    for','    gap=next(breaks,None)\n    short=gradual=None\n    for'),
 ("""        if detector.gradual_after(data['cue']):
            return round(detector.gradual_at-data['cue'],2)
    return None""","""        if short is None and t-data['cue']>=3 and detector.short.detected:
            short=round(t-data['cue'],2)
        if gradual is None and detector.gradual_after(data['cue']):
            gradual=round(detector.gradual_at-data['cue'],2)
        if short is not None and gradual is not None:break
    return short,gradual


def replay_gradual(data):
    return replay_cues(data)[1]"""),
 ("""    return dict(gradual=data['gradual_rise'] if live else replay_gradual(data),gradual_replay=not live,""","""    short_live=data.get('short_method')==SHORT_METHOD and 'first_short' in data
    short,gradual=(None,None) if live and short_live else replay_cues(data)
    return dict(gradual=data['gradual_rise'] if live else gradual,gradual_replay=not live,
                first_short=data['first_short'] if short_live else short,short_replay=not short_live,""")])
patch('walk_controls.html',[
 ('#wcAuto{font-size:', '#wcGradual,#wcAuto{font-size:'),
 ('#wcAuto summary{cursor:', '#wcGradual summary,#wcAuto summary{cursor:'),
 ('#wcAutoList,#wcValidation{white-space:', '#wcGradualList,#wcAutoList,#wcValidation{white-space:'),
 ('    <details id="wcAuto">','''    <details id="wcGradual">
     <summary id="wcGradualTotal">Gradual rises</summary>
     <div id="wcGradualList"></div>
     <div>Session time counts fresh readings outside tests. History shows up to five provisional cues across sessions. Rates cover the earlier 8 s, transition 4 s and latest 8 s. Other activity can cause similar changes.</div>
    </details>
    <details id="wcAuto">'''),
 ("  const quick=usable&&short?.active&&(!w.running||inTest||(w.phase==='spot-move'&&w.elapsed>=3)||w.phase==='spot-finish');","""  const quick=usable&&short?.active&&(!w.running||
    ((inTest||w.phase==='spot-move'||w.phase==='spot-finish')&&c.first_short!=null));"""),
 ("  const log=c.passages??[];","""  el('wcGradual').hidden=!!playing||c.free_seconds==null;
  const time=c.free_seconds??0;
  write('wcGradualTotal','Gradual rises outside tests · '+(c.free_count??0)+' in '+Math.floor(time/60)+'m '+time%60+'s');
  const gradualLog=c.gradual_log??[];
  write('wcGradualList',gradualLog.map(g=>g.stamp+' · '+g.rates.join('% → ')+'% · '+
    (g.guided?'During test':'Outside tests')).join('\\n')||'No gradual rises logged yet.');
  const log=c.passages??[];"""),
 ('  const cues=[];',"""  const cues=[];
  if(r.first_short!=null){
   const near=r.marks.findIndex((x,i)=>i>0&&i<4&&x!=null&&Math.abs(x-r.first_short)<=1);
   const name='First short signal'+(r.short_replay?' (replay)':'');
   cues.push(near>0?name+' '+seconds(r.first_short)+' (near tap '+near+')':event(name,r.first_short));
  }""")])
