"""Shared, manually labelled stair attempts. Caller holds the application lock."""
from pathlib import Path
import math
import secrets
import time
from recordings import save_new
from turn_walk import comparison_row, latest_reports, report
from short_motion import METHOD as SHORT_METHOD, Coverage, SPOTS, STILL, MOVE, FINISH, score_spot

class WalkSession:
    def __init__(self,folder,walks=None):
        self.folder=Path(folder)
        self.compare=None
        self.coverage=self.spot=None
        self.turn_times=self.turn_report=None
        self.turn_comparison={}
        if walks:
            from walk_compare import Compare
            self.compare=Compare(self.folder,walks)
            self.coverage=Coverage(self.folder,self.compare.shadow.link)
            self.turn_report,self.turn_comparison=latest_reports(self.folder,self.compare.shadow.link)
        self.id=secrets.token_hex(12)
        self.running=False
        self.saved=0
        self.last=None
        self.error=None

    def start(self,t,delay,expected,kind='walk'):
        if self.running or expected!=self.id:
            raise ValueError('Test changed. Check the current timer.')
        spot=kind[5:] if isinstance(kind,str) and kind.startswith('spot-') else None
        turns=kind in ('turns','turns-up')
        if turns and not self.compare:
            raise ValueError('Turn walk needs the stair monitor.')
        if ((not turns and kind not in ('walk','down','pc') and (spot not in SPOTS or self.coverage is None))
                or (kind!='walk' and delay!=0)):
            raise ValueError('Invalid test type or delay.')
        self.turn_times=[] if turns else None
        self.spot=spot
        self.pc=kind=='pc'
        self.direction=None if self.pc or self.spot else 'down' if kind in ('down','turns') else 'up'
        if delay not in (0,45):
            raise ValueError('Invalid preparation time.')
        self.id=secrets.token_hex(12)
        self.running=True
        if self.compare:self.compare.begin()
        self.begin=t
        self.baseline=t+delay
        self.cue=self.baseline+(0 if self.pc else 15)
        self.deadline=self.cue+(90 if self.pc else 180)
        if self.spot:
            self.cue=self.baseline+STILL
            self.deadline=self.cue+MOVE+FINISH
        self.error=None
        self.pending=None

    def mark_turn(self,t,expected,turn,skip=False):
        if (not self.running or expected!=self.id or self.pending is not None or
                self.turn_times is None or not self.cue<=t<self.deadline):
            raise ValueError('No active turn walk. Check the timer.')
        count=len(self.turn_times)
        next_turn=4-count if self.direction=='up' else 2+count
        if type(turn)!=int or type(skip)!=bool or count>=3 or turn!=next_turn:
            raise ValueError('Turn already marked or out of order.')
        elapsed=round(t-self.cue,3)
        previous=next((x for x in reversed(self.turn_times) if x is not None),0)
        if not skip and elapsed-previous<.55:
            raise ValueError('Too soon. Mark the next turn when you reach it.')
        self.turn_times.append(None if skip else elapsed)

    def state(self,t,trace=None):
        info=dict(id=self.id,running=self.running,saved=self.saved,last=self.last,error=self.error)
        if self.running:info['direction']=self.direction
        if self.turn_report:info['turn_report']=self.turn_report
        if self.turn_comparison:info['turn_comparison']=dict(self.turn_comparison)
        if self.running and self.turn_times is not None:
            info['turn_times']=list(self.turn_times)
        if self.coverage:info['coverage']=self.coverage.state()
        if self.running and self.spot:
            phase,end=(('spot-still',self.cue) if t<self.cue else
                       ('spot-move',self.cue+MOVE) if t<self.cue+MOVE else ('spot-finish',self.deadline))
            info.update(spot=self.spot,phase=phase,seconds=max(0,math.ceil(end-t)))
        elif self.running and self.pc:
            info.update(phase='pc',seconds=max(0,math.ceil(self.deadline-t)))
        elif self.running:
            phase='prepare' if t<self.baseline else 'still' if t<self.cue else 'walk'
            info.update(phase=phase,seconds=max(0,int(t-self.cue) if phase=='walk' else
                       math.ceil((self.baseline if phase=='prepare' else self.cue)-t)))
        if self.running and trace is not None:
            end=min(t,self.deadline)
            rows=[r for r in trace.rows if self.baseline<=r[0]<=end]
            info.update(elapsed=round(max(0,end-self.cue),2),fresh=self.fresh_count(rows),
                        gaps=sum(self.begin<=at<=end for at,_ in trace.breaks))
        if self.compare:info["compare"]=self.compare.state(t)
        return info

    def fresh_count(self,rows):
        return sum(b[5] is not None and a[5] is not None and b[5]>a[5]
                   for a,b in zip(rows,rows[1:]) if b[0]>=self.cue)

    def finish(self,t,trace,model,expected,reason='Stopped',*,arrival=None):
        if not self.running or expected!=self.id:
            raise ValueError('This test is no longer active.')
        if self.pending is None:
            actual=self.direction
            if arrival is not None:
                if self.pc or self.spot or t<self.cue:
                    raise ValueError('Invalid arrival for this test.')
                if self.turn_times is not None:
                    destination='door' if actual=='up' else 'router'
                    if arrival!=destination:
                        raise ValueError('Wrong endpoint for this turn walk.')
                elif arrival in ('pc','router'):
                    actual='up' if arrival=='pc' else 'down'
                else:
                    raise ValueError('Invalid arrival for this test.')
            if t>=self.deadline:
                t,reason=self.deadline,('Completed' if self.pc or self.spot else 'Time limit')
            rows=[r for r in trace.rows if self.begin<=r[0]<=t]
            gaps=[[at-self.begin,why] for at,why in trace.breaks if self.begin<=at<=t]
            # A decision for a dip before the cue belongs only to the live counter.
            hits=[round(at-self.cue,2) for at,*rest in rows if rest[-1] and
                  any(c[-1]=='match' and at-c[0]>=self.cue for c in rest[-3])]
            walked=max(0,t-self.cue)
            if reason=='Stopped' and (self.pc or t<=self.cue): reason='Stopped early'
            sampled=[r for r in rows if r[0]>=self.baseline]
            fresh=self.fresh_count(sampled)
            limited=bool(gaps or not sampled or t-sampled[-1][0]>.65 or
                         walked<model.recovery or fresh<4*walked)
            result=dict(reason=reason,seconds=round(walked,1),matches=len(hits),
                        samples=len(rows),limited=limited,fresh=fresh)
            data=dict(schema='guided-stair-v1',direction=actual,link=model.link,
                      selected_direction=self.direction,arrival=arrival,
                      label_source='arrival' if arrival else 'start',
                      label='pc-control' if self.pc else 'downstairs' if actual=='down' else 'user-timed',
                      start_unix=time.time()-(time.monotonic()-self.begin),
                      prepare=self.baseline-self.begin,baseline=self.cue-self.baseline,end=t-self.begin,
                      cue=self.cue-self.begin,result=result,hits_after_cue=hits,gaps=gaps,
                      rows=[[r[0]-self.begin,*r[1:4]] for r in rows],
                      counters=[r[4:6] for r in rows],counter_columns=['rx_packets','beacon_rx'],
                      decisions=[r[6:] for r in rows],
                      decision_columns=['dip_check','pending','recovery_checks','total_matches','matched'])
            if self.spot:
                data.update(schema='spot-check-v1',spot=self.spot,label='short-motion',label_source='spot')
                data['check']=score_spot(data)
            elif self.compare:
                from direction_trial import METHOD,TIMING_METHOD
                data['trial_method']=METHOD
                data['timing_method']=TIMING_METHOD
                data['estimates']=list(self.compare.estimates)
                data['passage_rise']=self.compare.rise
                data['passage_hits']=list(self.compare.passage_hits)
                data['passage_method']=self.compare.passage.method
                data['relative_hits']=list(self.compare.extra_hits)
                data['comparison_method']=self.compare.method
                data['adaptive_hit_types']=list(self.compare.hit_types)
            if self.turn_times is not None:
                up=self.direction=='up'
                data.update(schema='turn-walk-v1',label='turn-walk',label_source='manual-turns',
                            turn_times=list(self.turn_times),turn_origin='cue-at-router' if up else 'cue-at-1',
                            turn_order=[4,3,2] if up else [2,3,4],
                            turn_units='seconds after cue at server receipt, null if skipped')
                data['gradual_method']=self.compare.passage.gradual_method
                data['gradual_rise']=self.compare.gradual
                data['first_short']=self.compare.first_short
                data['short_method']=SHORT_METHOD
                data['turn_report']=report(data)
            self.pending=data
        try:
            prefix='turn-walk' if self.turn_times is not None else 'spot-check' if self.spot else 'pc-control' if self.pc else 'guided-descent' if self.pending['direction']=='down' else 'guided-stair'
            save_new(self.folder/f'{prefix}-{time.time_ns()}.json',self.pending)
        except OSError:
            self.error='Save failed. Check disk space and retry Stop.'
            raise ValueError(self.error)
        if self.turn_times is not None:
            self.turn_report=self.pending['turn_report']
            if self.turn_report['arrived']:
                self.turn_comparison[self.turn_report['direction']]=comparison_row(self.turn_report)
        elif self.spot:self.coverage.add(self.pending['check'])
        elif self.compare:self.compare.add(self.pending)
        self.last=self.pending['result']
        self.pending=None
        self.error=None
        self.saved+=1
        self.running=False
        self.id=secrets.token_hex(12)

def controls(html,endpoint):
    snippet=Path(__file__).with_name('walk_controls.html').read_text()
    return html.replace('</header>','</header>'+snippet.replace('WALK_ENDPOINT',endpoint),1)
