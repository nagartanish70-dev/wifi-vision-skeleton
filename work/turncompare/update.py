from pathlib import Path
before=Path(__file__).parent/'before'
def change(name,edits):
 s=(before/name).read_text()
 assert Path(name).read_text()==s
 for old,new in edits:
  assert s.count(old)==1,old
  s=s.replace(old,new)
 Path(name).write_text(s)

change('passage.py',[
("    method = 'beacon-burst-v2'", "    method = 'beacon-burst-v2'\n    gradual_method = 'gradual-rise-v1'"),
('        self.quiet_at = None\n        self.history', '        self.gradual_at = None\n        self.quiet_at = None\n        self.history'),
('        _,b,c,d,e =','        a,b,c,d,e ='),
('        if not self.ready or cooling:', '''        # Provisional only. Allow a four-second transition between the earlier
        # quiet period and the elevated readings. Never seed a burst candidate.
        if self.gradual_at is not None and t-self.gradual_at>8:
            self.gradual_at=None
        if self.rising or cooling or not self.ready:
            self.gradual_at=None
        elif self.gradual_at is None and .10<=c<=.35 and self.burst(a,b,d,e):
            self.gradual_at=t
        if not self.ready or cooling:'''),
('    def rising_after(self, cue):','''    def gradual_after(self, cue):
        return self.gradual_at is not None and self.gradual_at-12>=cue

    def rising_after(self, cue):'''),
('                    early=bool(fresh', '''                    gradual=bool(fresh and self.gradual_at is not None and 0<=t-self.gradual_at<=8),
                    early=bool(fresh''')])
change('walk_compare.py',[
('        self.rise=None\n','        self.rise=self.gradual=None\n'),
('        if self.test_rising and self.rise is None:', '''        if cue is not None and self.gradual is None and self.passage.gradual_after(cue):
            self.gradual=round(self.passage.gradual_at-cue,2)
        if self.test_rising and self.rise is None:'''),
('                    rise=self.rise,test_rising=self.test_rising,','                    rise=self.rise,gradual=self.gradual,test_rising=self.test_rising,')])
change('walk_session.py',[
("                data['turn_report']=report(data)", """                data['gradual_method']=self.compare.passage.gradual_method
                data['gradual_rise']=self.compare.gradual
                data['turn_report']=report(data)""")])
change('turn_walk.py',[
('from math import isfinite','from math import isfinite\nfrom passage import Passage'),
('def report(data):','''def replay_gradual(data):
    detector=Passage()
    breaks=iter(data['gaps'])
    gap=next(breaks,None)
    for (t,_,_,beacon),(_,n) in zip(data['rows'],data['counters'],strict=True):
        if t>data['end']:break
        while gap and gap[0]<=t:
            detector.reset()
            gap=next(breaks,None)
        detector.observe(t,beacon,n)
        if detector.gradual_after(data['cue']):
            return round(detector.gradual_at-data['cue'],2)
    return None


def report(data):'''),
("    return dict(stamp=", """    live=data.get('gradual_method')==Passage.gradual_method and 'gradual_rise' in data
    return dict(gradual=data['gradual_rise'] if live else replay_gradual(data),gradual_replay=not live,
                stamp=""")])
change('walk_controls.html',[
('  const short=b.short;', '''  const gradual=usable&&b.gradual&&(!w.running||(inTest&&c.gradual!=null));
  const short=b.short;'''),
("  const early=quick||","  const early=gradual||quick||"),
("quick:quick&&!active&&!rising","quick:quick&&!gradual&&!active&&!rising"),
("early:quick?'Possible movement'", "early:gradual?'Gradual rise':quick?'Possible movement'"),
("early:quick?'A brief change", "early:gradual?'Wi-Fi activity built up gradually. Provisional only. No burst counted.':quick?'A brief change"),
("  write('turnEvents',event('First rise',r.rise)+' · '+event('Burst',r.burst)+", """  const cues=[];
  if(r.rise!=null)cues.push(event('First rise',r.rise));
  if(r.gradual!=null)cues.push(event(r.gradual_replay?'Gradual rise (replay)':'Gradual rise',r.gradual));
  cues.push(r.burst==null?'No burst confirmed':event('Burst',r.burst));
  write('turnEvents',cues.join(' · ')+""")])
