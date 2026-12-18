from pathlib import Path
def edit(file,changes):
 s=Path('before',file).read_text()
 for a,b in changes:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 Path('stage',file).write_text(s)
edit('walk_session.py',[
('from recordings import save_new','from recordings import save_new\nfrom turn_walk import last_report, report'),
('        self.coverage=self.spot=None','        self.coverage=self.spot=None\n        self.turn_times=self.turn_report=None'),
('            self.coverage=Coverage(self.folder,self.compare.shadow.link)','            self.coverage=Coverage(self.folder,self.compare.shadow.link)\n            self.turn_report=last_report(self.folder,self.compare.shadow.link)'),
("        if ((kind not in ('walk','down','pc')", """        if kind=='turns' and not self.compare:
            raise ValueError('Turn walk needs the stair monitor.')
        if ((kind not in ('walk','down','pc','turns')"""),
("        self.spot=spot","        self.turn_times=[] if kind=='turns' else None\n        self.spot=spot"),
("else 'down' if kind=='down'", "else 'down' if kind in ('down','turns')"),
('    def state(self,t,trace=None):', '''    def mark_turn(self,t,expected,turn,skip=False):
        if (not self.running or expected!=self.id or self.pending is not None or
                self.turn_times is None or not self.cue<=t<self.deadline):
            raise ValueError('No active turn walk. Check the timer.')
        if type(turn)!=int or type(skip)!=bool or turn>4 or turn!=2+len(self.turn_times):
            raise ValueError('Turn already marked or out of order.')
        elapsed=round(t-self.cue,3)
        previous=next((x for x in reversed(self.turn_times) if x is not None),0)
        if not skip and elapsed-previous<.55:
            raise ValueError('Too soon. Mark the next turn when you reach it.')
        self.turn_times.append(None if skip else elapsed)

    def state(self,t,trace=None):'''),
('        if self.running:info[\'direction\']=self.direction',"""        if self.running:info['direction']=self.direction
        if self.turn_report:info['turn_report']=self.turn_report
        if self.running and self.turn_times is not None:
            info['turn_times']=list(self.turn_times)"""),
('            actual=self.direction',"""            if self.turn_times is not None and arrival=='pc':
                raise ValueError('This walk ends at the router.')
            actual=self.direction"""),
('            self.pending=data',"""            if self.turn_times is not None:
                data.update(schema='turn-walk-v1',label='turn-walk',label_source='manual-turns',
                            turn_times=list(self.turn_times),turn_origin='cue-at-1',
                            turn_units='seconds after cue at server receipt, turns 2 to 4, null if skipped')
                data['turn_report']=report(data)
            self.pending=data"""),
("            prefix='spot-check' if self.spot", """            prefix='turn-walk' if self.turn_times is not None else 'spot-check' if self.spot"""),
('        if self.spot:self.coverage.add',"""        if self.turn_times is not None:self.turn_report=self.pending['turn_report']
        elif self.spot:self.coverage.add""")])
edit('vision.py',[
("('/api/stairs/start','/api/stairs/stop')","('/api/stairs/start','/api/stairs/stop','/api/stairs/mark')"),
("                            if kind=='pc' and", """                            if kind=='turns' and route.state(now)['coverage']!='ready':
                                raise ValueError('Wait for fresh beacon data before the turn walk.')
                            if kind=='pc' and"""),
('                        else:\n                            walk.finish(now,trace,route,payload.get', """                        elif self.path.endswith('/mark'):
                            walk.mark_turn(now,payload.get('id'),payload.get('turn'),payload.get('skip',False))
                        else:
                            walk.finish(now,trace,route,payload.get""")])
edit('phone_view.py',[("(path+'/stairs/start',path+'/stairs/stop')","(path+'/stairs/start',path+'/stairs/stop',path+'/stairs/mark')")])
