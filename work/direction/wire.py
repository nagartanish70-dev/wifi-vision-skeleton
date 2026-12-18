from pathlib import Path
p=Path('walk_compare.py')
s=p.read_text().replace("from route_match import StairPattern","from route_match import StairPattern\nfrom direction_trial import METHOD, recorded_trial")
s=s.replace('        self.down_total=0','''        self.down_total=0
        self.validation={d:dict(correct=0,wrong=0,unclear=0,missed=0) for d in ('up','down')}''')
s=s.replace('        self.passage_hits=[]','        self.passage_hits=[]\n        self.estimates=[]')
s=s.replace('        entry=dict(number=',"""        checked=data.get('trial_method')==METHOD and 'estimates' in data
        guesses=data['estimates'] if checked else recorded_trial(data)
        first=next((g for g in guesses if bursts and g['burst']==bursts[0]), None)
        if checked and not pc and r['reason']=='Stopped':
            guess=first['guess'] if first else 'unclear' if bursts else 'missed'
            outcome=('correct' if guess==direction else guess if guess in ('unclear','missed') else 'wrong')
            self.validation[direction][outcome]+=1
        entry=dict(estimate=first,trial_replay=not checked,number=""")
s=s.replace('            if self.passage.after(cue):',"""            if self.passage.trial.decided and self.passage.burst_start>=cue:
                self.estimates.append(dict(self.passage.trial.result,seconds=round(t-cue,2),
                                           burst=round(self.passage.last_hit-cue,2)))
            if self.passage.after(cue):""")
s=s.replace('        return dict(total=self.total,', """        return dict(trial_method=METHOD,estimates=list(self.estimates),
                    validation={k:dict(v) for k,v in self.validation.items()},total=self.total,""")
p.write_text(s)
p=Path('walk_session.py')
s=p.read_text().replace("                data['passage_rise']=", """                from direction_trial import METHOD
                data['trial_method']=METHOD
                data['estimates']=list(self.compare.estimates)
                data['passage_rise']=""")
p.write_text(s)
p=Path('vision.py')
s=p.read_text().replace("                                history.error=f'Could not log beacon burst: {exc}'","""                                history.error=f'Could not log beacon burst: {exc}'
                        if burst.trial.decided:
                            from direction_trial import METHOD
                            from recordings import save_new
                            try:
                                save_new(ROOT.parent/'history'/f'direction-trial-{time.time_ns()}.json',
                                         dict(link=route.link,method=METHOD,verified=False,
                                              observed_unix=time.time(),burst_age=now-burst.last_hit,
                                              during_test=cue is not None and burst.burst_start>=cue,
                                              **burst.trial.result))
                            except OSError as exc:
                                history.error=f'Could not log direction trial: {exc}'""")
p.write_text(s)
