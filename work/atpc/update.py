from pathlib import Path
def edit(file,*pairs):
 p=Path(file);s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 p.write_text(s)
edit('route_match.py',('return 1.,.65','return 1.,.75'))
edit('vision.py',("walk.start(now,payload.get('delay',0),payload.get('id'))","""kind=payload.get('kind','walk')
                            if kind=='pc' and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before a PC check.')
                            walk.start(now,payload.get('delay',0),payload.get('id'),kind)"""))
edit('walk_session.py',
('def start(self,t,delay,expected):',"def start(self,t,delay,expected,kind='walk'):"),
('        if delay not in (0,45):',"""        if kind not in ('walk','pc') or (kind=='pc' and delay!=0):
            raise ValueError('Invalid test type or delay.')
        self.pc=kind=='pc'
        if delay not in (0,45):"""),
('self.cue=self.baseline+15','self.cue=self.baseline+(0 if self.pc else 15)'),
('self.deadline=self.cue+180','self.deadline=self.cue+(90 if self.pc else 180)'),
('        if self.running:\n            phase=',"""        if self.running and self.pc:
            info.update(phase='pc',seconds=max(0,math.ceil(self.deadline-t)))
        elif self.running:
            phase="""),
("t,reason=self.deadline,'Time limit'","t,reason=self.deadline,('Completed' if self.pc else 'Time limit')"),
("if reason=='Stopped' and t<=self.cue: reason='Stopped early'","if reason=='Stopped' and (self.pc or t<=self.cue): reason='Stopped early'"),
("label='user-timed'", "label='pc-control' if self.pc else 'user-timed'"),
("baseline=15,end=t-self.begin","baseline=self.cue-self.baseline,end=t-self.begin"),
("            save_new(self.folder/f'guided-stair-{time.time_ns()}.json',self.pending)", """            prefix='pc-control' if self.pc else 'guided-stair'
            save_new(self.folder/f'{prefix}-{time.time_ns()}.json',self.pending)"""))
edit('walk_compare.py',
('    method="adaptive-recovery-v1"','    method="adaptive-recovery-v2"'),
('        self.total=0','        self.total=0\n        self.pc_total=0'),
("        for path in sorted(folder.glob('guided-stair-*.json')):", """        paths=[*folder.glob('guided-stair-*.json'),*folder.glob('pc-control-*.json')]
        for path in sorted(paths,key=lambda p:p.stem.rsplit('-',1)[-1]):"""),
("        entry=dict(number=self.total+1,stamp=", """        pc=data.get('label')=='pc-control'
        number=self.pc_total+1 if pc else self.total-self.pc_total+1
        entry=dict(number=number,pc=pc,stamp="""),
("limited=r['limited'],reason=reason_for(data)", """limited=r['limited'],reason=(
                       ('Limited data' if r['limited'] else 'Main match' if r['matches'] else 'Main clear')
                       if pc and r['reason']=='Completed' else reason_for(data))"""),
('        self.total+=1','        self.total+=1\n        if pc:self.pc_total+=1'))
edit('walk_controls.html',
('#walkPanel button:disabled',"""#walkPanel #pcCheck{background:#183741;border:1px solid #558484;color:#d3f9f6}
#walkPanel .testButtons{display:flex;gap:10px;flex-wrap:wrap}
@media(max-width:600px){#walkPanel .testButtons{width:100%}}
#walkPanel button:disabled"""),
('<div class="walkHead">STAIR TEST','<div class="walkHead" id="walkHead">STAIR TEST'),
('  <button type="button" id="walkButton">Start test</button>', '''  <div class="testButtons">
   <button type="button" id="walkButton">Start test</button>
   <button type="button" id="pcCheck">PC check · 90 s</button>
  </div>'''),
('Times start at “Walk now”.','Walks are timed from “Walk now”. PC checks start immediately and should have no matches.'),
("last?'#'+last.number","last?(last.pc?'PC check #':'Walk #')+last.number"),
("cell(header,'Test / walk')","cell(header,'Test / time')"),
("const name=cell(item,'#'+r.number","const name=cell(item,(r.pc?'PC #':'Walk #')+r.number"),
("const inTest=w.running && w.phase==='walk';","const inTest=w.running && (w.phase==='walk'||w.phase==='pc');"),
("inTest?'This walk'","inTest?(w.phase==='pc'?'PC check':'This walk')"),
("  el('walkDelay').hidden=running;", """  const pc=running&&w.phase==='pc';
  el('walkHead').textContent=pc?'PC CHECK · NO WALKING':'STAIR TEST · DOWNSTAIRS → PC';
  el('pcCheck').hidden=running;
  el('pcCheck').disabled=offline||sending||blocked||signal?.coverage!=='ready';
  if(pc&&!offline&&!w.error){
   el('walkCue').textContent='Stay seated · '+w.seconds+' s';
   el('walkTip').textContent='Use your PC normally. Keep the stairs clear. This check saves automatically.';
  }
  el('walkDelay').hidden=running;"""),
("?'Start next test':'Start test';","?'Start next walk':'Start walk';"),
(" btn.onclick=async()=>{"," btn.onclick=()=>submitTest('walk');\n el('pcCheck').onclick=()=>submitTest('pc');\n async function submitTest(kind){"),
("JSON.stringify({id,delay:el('walkPrep').checked?45:0})","JSON.stringify({id,kind,delay:kind==='walk'&&el('walkPrep').checked?45:0})"))
