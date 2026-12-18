from pathlib import Path
def edit(file,*pairs):
 p=Path(file);s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 p.write_text(s)
edit('route_match.py',('        self.gate="warming up"','        self.hit_type=None\n        self.gate="warming up"'),
('        self.decisions=[]\n        raw,driver,beacon=values','        self.decisions=[]\n        self.hit_type=None\n        raw,driver,beacon=values'),
('            if score>=LIMIT and allowed:\n                self.count+=1','''            if score>=LIMIT and allowed:
                self.hit_type=('late' if fraction<.65 else 'relative' if relative_only else 'standard')
                self.count+=1'''))
edit('walk_compare.py',('class Compare:\n','class Compare:\n    method="adaptive-recovery-v1"\n'),
('return StairPattern(self.walks,require_counter=True,relative_driver=True)','return StairPattern(self.walks,require_counter=True,relative_driver=True,adaptive=True)'),
('        self.extra_hits=[]','        self.extra_hits=[]\n        self.hit_types=[]'),
('        hits=[]\n','        hits=[]\n        types=[]\n'),
('        return hits\n','                types.append(m.hit_type)\n        return hits,types\n'),
("""        live='relative_hits' in data
        hits=data['relative_hits'] if live else self.replay(data)""","""        live=data.get('comparison_method')==self.method and 'relative_hits' in data
        if live:
            hits,types=data['relative_hits'],data.get('adaptive_hit_types',[])
        else:
            hits,types=self.replay(data)"""),
('                   relative=hits,replay=not live,limited=r[\'limited\'],reason=reason_for(data))',"""                   relative=hits,replay=not live,limited=r['limited'],reason=reason_for(data),
                   adaptive_types=types)"""),
('                    hits.append(round(t-cue,2))','''                    hits.append(round(t-cue,2))
                    if m is self.shadow:self.hit_types.append(m.hit_type)'''),
('        return dict(total=self.total,recent=list(self.recent),main_hits=list(self.main_hits),','''        return dict(total=self.total,recent=list(self.recent),main_hits=list(self.main_hits),
                    method=self.method,adaptive_types=list(self.hit_types),'''))
edit('walk_session.py',("                data['comparison_method']='relative-driver-v1'","""                data['comparison_method']=self.compare.method
                data['adaptive_hit_types']=list(self.compare.hit_types)"""))
edit('walk_controls.html',
('The experimental detector compares the driver signal with its own recent median. Its matches never trigger the main alert. Replay results were calculated after the test.', 'Adaptive is experimental. It accepts a slower rebound only when the final readings stay strong. The main alert is unchanged. Replay means the new rule ran on a saved recording.'),
("   if(r.replay)cell(sensitive,'Replay','wcReplay');","""   if(r.replay)cell(sensitive,'Replay','wcReplay');
   const why={late:'Late recovery',relative:'Driver baseline',standard:'Standard recovery'}[r.adaptive_types?.[0]];
   if(why){sensitive.append(document.createElement('br'));cell(sensitive,why,'wcMuted')}"""),
("w.saved?'Start next test':'Start test'", "(w.saved||w.compare?.total)?'Start next test':'Start test'"))
p=Path('walk_controls.html')
p.write_text(p.read_text().replace('Experimental','Adaptive'))
