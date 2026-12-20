"""Experimental detectors. Never increments the main route counter."""
import json
from collections import Counter, deque
from datetime import datetime
from walk_labels import load_record, direction as actual_direction
from route_match import StairPattern
from direction_trial import METHOD, TIMING_METHOD, MAP_METHOD, LEGACY_METHOD, recorded_trial
from route_cue import RouteCue
from live_motion import LiveMotion
from passage import Passage, recorded_hits, recorded_rise


def accepted(model, t, cue):
    # Ignore decisions based on dips before the onscreen cue.
    return model.matched and any(
        d[-1] == 'match' and t-d[0] >= cue for d in model.decisions)


def reason_for(data):
    r=data['result']
    if r['reason']!='Stopped':
        return r['reason']
    if r['limited']:
        return 'Limited data'
    if r['matches']:
        return 'Dip and recovery'
    after=[d for row,d in zip(data['rows'],data['decisions']) if row[0]>=data['cue']]
    gates=Counter(d[0] for d in after)
    reasons=Counter(c[-1] for row,d in zip(data['rows'],data['decisions'])
                    for c in d[2] if row[0]-c[0]>=data['cue'])
    if reasons['cooldown']:return 'Repeat suppressed'
    if reasons['weak recovery']:return 'Weak recovery'
    if reasons['sparse recovery']:return 'Too few updates'
    if gates['dip queued']:return 'Stopped before decision'
    if gates['driver did not support dip'] or gates['unstable baseline']:
        return ('Driver check failed' if gates['driver did not support dip']>=gates['unstable baseline']
                else 'Unstable baseline')
    return 'No qualifying dip'


class SignalTimeline:
    """One summary per second in RAM. No raw samples or persistent labels."""
    def __init__(self):
        self.bins=deque(maxlen=120)
        self.followup=deque(maxlen=16)
        self.hold_until=None
        self.warning=False
        self.elevated=False

    def observe(self,t,p,route_warning,moving=False):
        if not p.ready or p.fresh is None or t-p.fresh>=.65:
            self.followup.clear()
            self.hold_until=None
            self.warning=self.elevated=False
            return
        if p.fresh!=t or p.short.rate is None:
            return
        # Use precise sample times. A short event held from a green highlight
        # cannot turn the radar orange once the six seconds expire.
        resumed=p.resumed_at is not None and 0<=t-p.resumed_at<6
        green=p.highlight and p.last_hit is not None and t-p.last_hit<6 and not resumed
        renewed=(p.resume_hit is not None and p.short.last is not None
                 and p.short.last-p.resume_hit>=6 and p.cooling(t))
        quick=p.short.until is not None and t<=p.short.until
        # During cooldown require repeated fresh detections within a second.
        # Briefly bridge fluctuations to avoid repeated audio on the same peak.
        if not renewed or green:
            self.followup.clear()
            self.hold_until=None
        elif p.supported and p.rate>=25 and p.short.detected:
            while self.followup and t-self.followup[0]>=1:
                self.followup.popleft()
            self.followup.append(t)
            if len(self.followup)>=4 and t-self.followup[0]>=.3:
                self.hold_until=t+1.5
        self.elevated=bool(not green and p.supported and quick and (
            (p.rate>=35 and (self.warning or renewed))
            or (self.hold_until is not None and t<=self.hold_until)))
        self.warning=bool(not green and (p.rising or p.early_until is not None
                          or p.gradual_at is not None or resumed or route_warning or self.elevated))
        level=2 if p.matched else 1 if self.warning or moving else 0
        second=int(t)
        rate=p.short.rate
        if self.bins and self.bins[-1][0]==second:
            _,previous,stage=self.bins.pop()
            rate=max(previous,rate)
            level=max(stage,level)
        self.bins.append((second,rate,level))

    def state(self,t):
        # Age zero is the current partial second. Missing seconds are gaps.
        return [(int(t)-at,rate,stage) for at,rate,stage in self.bins
                if 0<=int(t)-at<120]


class Compare:
    method="adaptive-recovery-v2"
    def __init__(self,folder,walks):
        self.walks=walks
        self.shadow=self.model()
        self.passage=Passage()
        self.route_cue=RouteCue(self.shadow.link)
        self.timeline=SignalTimeline()
        self.motion=LiveMotion()
        self.recent=deque(maxlen=12)
        self.total=0
        self.pc_total=0
        self.down_total=0
        self.validation={d:dict(correct=0,wrong=0,unclear=0,missed=0) for d in ('up','down')}
        self.timing_validation={d:dict(v) for d,v in self.validation.items()}
        self.previous_validation={d:dict(v) for d,v in self.validation.items()}
        self.gradual_log=deque(maxlen=5)
        self.free_seconds=0.
        self.free_count=0
        self.free_sample=None
        for path in sorted(folder.glob('gradual-rise-*.json'),reverse=True):
            try:
                self.note_gradual(json.loads(path.read_text()),loading=True)
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if len(self.gradual_log)==self.gradual_log.maxlen:break
        self.last_resumed=None
        for path in sorted(folder.glob('resumed-activity-*.json'),reverse=True):
            try:
                self.note_resumed(json.loads(path.read_text()))
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if self.last_resumed:break
        self.passages=deque(maxlen=5)
        for path in sorted(folder.glob('beacon-burst-*.json'),reverse=True):
            try:
                self.note_passage(json.loads(path.read_text()),loading=True)
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if len(self.passages)==self.passages.maxlen:
                break
        self.automatic=deque(maxlen=5)
        for path in sorted(folder.glob('direction-trial-*.json'),reverse=True):
            try:
                self.note_automatic(json.loads(path.read_text()), loading=True)
            except (OSError,TypeError,ValueError,OverflowError,KeyError,AttributeError):
                continue
            if len(self.automatic)==self.automatic.maxlen:
                break
        self.begin()
        paths=[*folder.glob('guided-stair-*.json'),*folder.glob('pc-control-*.json'),*folder.glob('guided-descent-*.json')]
        for path in sorted(paths,key=lambda p:p.stem.rsplit('-',1)[-1]):
            try:
                data=load_record(path)
                if data['link']!=self.shadow.link or data['schema']!='guided-stair-v1':
                    continue
                self.add(data)
            except (OSError,IndexError,KeyError,TypeError,ValueError,OverflowError) as exc:
                print('Could not load stair summary',path.name,exc,flush=True)

    def note_resumed(self,record):
        if record.get('link')!=self.shadow.link or record.get('method')!=Passage.resumed_method:return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        self.last_resumed=dict(stamp=stamp,after_seconds=round(record['after_seconds'],1),
                               guided=bool(record['during_test']))

    def note_gradual(self,record,loading=False):
        if record.get('link')!=self.shadow.link or record.get('method')!=Passage.gradual_method:return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        item=dict(stamp=stamp,guided=bool(record['during_test']),
                  rates=[round(100*record[k]) for k in ('quiet_rate','transition_rate','peak_rate')])
        if loading:self.gradual_log.append(item)
        else:
            self.gradual_log.appendleft(item)
            if not item['guided']:self.free_count+=1

    def note_passage(self,record,loading=False):
        if record.get('link')!=self.shadow.link or record.get('method') not in Passage.logged_methods:
            return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        item=dict(stamp=stamp,peak=round(100*record['peak_rate']),
                  duration=round(record['duration'],1),guided=bool(record['during_test']),
                  early_lead=record.get('early_lead'),rise_lead=record.get('rise_lead'))
        if record.get('followup') is True:item['followup']=True
        if loading:self.passages.append(item)
        else:self.passages.appendleft(item)

    def note_automatic(self,record,loading=False):
        if (record.get('link')!=self.shadow.link or record.get('during_test') is not False
            or record.get('method') not in (METHOD,LEGACY_METHOD)
            or record.get('guess') not in ('up','down','unclear')):
            return
        stamp=datetime.fromtimestamp(record['observed_unix']).strftime('%d %b · %H:%M:%S')
        entry=dict(stamp=stamp,guess=record['guess'],trial_method=record['method'])
        timing=record.get('timing')
        if isinstance(timing,dict) and timing.get('method')==TIMING_METHOD:
            entry['timing']={k:timing[k] for k in ('guess','score','weak','method')}
            entry.update(map_guess=record.get('map_guess'),map_source=record.get('map_source'),
                         map_method=record.get('map_method','shape-timing-v1'))
        if loading:self.automatic.append(entry)
        else:self.automatic.appendleft(entry)

    def model(self):
        return StairPattern(self.walks,require_counter=True,relative_driver=True,adaptive=True)

    def reset(self):
        self.free_sample=None
        self.shadow.reset()
        self.passage.reset()
        self.route_cue.reset()
        self.motion.reset()
        self.test_rising=self.test_early=False

    def begin(self):
        self.passage_hits=[]
        self.estimates=[]
        self.rise=self.gradual=self.first_short=None
        self.free_sample=None
        self.test_rising=self.test_early=False
        self.main_hits=[]
        self.extra_hits=[]
        self.hit_types=[]

    def replay(self,data):
        m=self.model()
        hits=[]
        types=[]
        breaks=iter(data.get('gaps',[]))
        gap=next(breaks,None)
        for (t,*values),(_,counter) in zip(data['rows'],data['counters'],strict=True):
            while gap and gap[0]<=t:
                m.reset()
                gap=next(breaks,None)
            m.observe(t,values,counter)
            if accepted(m,t,data['cue']):
                hits.append(round(t-data['cue'],2))
                types.append(m.hit_type)
        return hits,types

    def add(self,data):
        live=data.get('comparison_method')==self.method and 'relative_hits' in data
        if live:
            hits,types=data['relative_hits'],data.get('adaptive_hit_types',[])
        else:
            hits,types=self.replay(data)
        r=data['result']
        # Preserve timings actually recorded by earlier detector versions.
        burst_live=data.get('passage_method') in Passage.logged_methods and 'passage_hits' in data
        bursts=data['passage_hits'] if burst_live else recorded_hits(data)
        rise_live=burst_live and 'passage_rise' in data
        rise=data['passage_rise'] if rise_live else recorded_rise(data)
        duration=max(0,data.get('end',data['cue']+r['seconds'])-data['cue'])
        lead=round(max(0,duration-bursts[0]),2) if bursts else None
        pc=data.get('label')=='pc-control'
        direction=actual_direction(data)
        down=direction=='down'
        selected=data.get('selected_direction',direction)
        number=1+(self.pc_total if pc else self.down_total if down else self.total-self.pc_total-self.down_total)
        saved_method=data.get('trial_method')
        checked=saved_method in (METHOD,LEGACY_METHOD) and 'estimates' in data
        guesses=data['estimates'] if checked else recorded_trial(data)
        first=next((g for g in guesses if bursts and g['burst']==bursts[0]), None)
        outcome=timing_outcome=None
        if checked and not pc and r['reason']=='Stopped':
            guess=first['guess'] if first else 'unclear' if bursts else 'missed'
            outcome=('correct' if guess==direction else guess if guess in ('unclear','missed') else 'wrong')
            scores=self.validation if saved_method==METHOD else self.previous_validation
            scores[direction][outcome]+=1
            if saved_method==METHOD and data.get('timing_method')==TIMING_METHOD:
                timing=first.get('timing',{}) if first else {}
                timed=timing.get('guess','unclear') if bursts else 'missed'
                timing_outcome=('correct' if timed==direction else timed if timed in ('unclear','missed') else 'wrong')
                self.timing_validation[direction][timing_outcome]+=1
        entry=dict(trial_method=saved_method if checked else METHOD,timing_outcome=timing_outcome,
                   outcome=outcome,corrected=selected!=direction,estimate=first,trial_replay=not checked,number=number,pc=pc,direction=direction,stamp=datetime.fromtimestamp(data['start_unix']).strftime('%d %b · %H:%M'),
                   rise=rise,rise_replay=not rise_live,lead=lead,gaps=len(data.get('gaps',[])),
                   seconds=r['seconds'],fresh=r['fresh'],main=data['hits_after_cue'],
                   relative=hits,replay=not live,limited=r['limited'],reason=(
                       ('Limited data' if r['limited'] else 'Main match' if r['matches'] else 'Main clear')
                       if pc and r['reason']=='Completed' else reason_for(data)),
                   adaptive_types=types,passage=bursts,passage_replay=not burst_live)
        self.recent.appendleft(entry)
        self.total+=1
        if pc:self.pc_total+=1
        elif down:self.down_total+=1

    def observe(self,t,values,counter,main,cue):
        self.shadow.observe(t,values,counter)
        self.passage.observe(t,values[2],counter)
        p=self.passage
        self.route_cue.observe(t,values,counter,p.matched,
                               p.rising or p.gradual_at is not None or p.early_until is not None,p)
        self.motion.observe(t,values,counter)
        self.timeline.observe(t,p,self.route_cue.state(t),self.motion.active)
        # Time only fresh samples outside tests. A pause or restart never adds exposure.
        if cue is not None or not self.passage.ready:
            self.free_sample=None
        elif self.passage.fresh==t:
            if self.free_sample is not None and 0<t-self.free_sample<.65:
                self.free_seconds+=t-self.free_sample
            self.free_sample=t
        if (cue is not None and self.first_short is None and t-cue>=3
                and self.passage.short.detected):
            self.first_short=round(t-cue,2)
        self.test_rising=cue is not None and self.passage.rising_after(cue)
        self.test_early=(cue is not None and self.passage.early_at is not None
                         and self.passage.early_at-4>=cue)
        if cue is not None and self.gradual is None and self.passage.gradual_after(cue):
            self.gradual=round(self.passage.gradual_at-cue,2)
        if self.test_rising and self.rise is None:
            self.rise=round(t-cue,2)
        if cue is not None and t>=cue:
            if self.passage.trial.decided and self.passage.burst_start>=cue:
                self.estimates.append(dict(self.passage.trial.result,seconds=round(t-cue,2),
                                           burst=round(self.passage.last_hit-cue,2)))
            if self.passage.after(cue):
                self.passage_hits.append(round(t-cue,2))
            for m,hits in ((main,self.main_hits),(self.shadow,self.extra_hits)):
                if accepted(m,t,cue):
                    hits.append(round(t-cue,2))
                    if m is self.shadow:self.hit_types.append(m.hit_type)

    def state(self,t):
        m=self.shadow
        age=int(t-m.events[0][0]) if m.events else None
        return dict(trial_method=METHOD,automatic=list(self.automatic),timing_method=TIMING_METHOD,
                    map_method=MAP_METHOD,passages=list(self.passages),test_early=self.test_early,
                    timing_validation={k:dict(v) for k,v in self.timing_validation.items()},
                    previous_validation={k:dict(v) for k,v in self.previous_validation.items()},
                    estimates=list(self.estimates),
                    validation={k:dict(v) for k,v in self.validation.items()},total=self.total,recent=list(self.recent),main_hits=list(self.main_hits),
                    rise=self.rise,gradual=self.gradual,test_rising=self.test_rising,
                    first_short=self.first_short,gradual_log=list(self.gradual_log),
                    last_resumed=self.last_resumed,free_seconds=int(self.free_seconds),free_count=self.free_count,
                    timeline=self.timeline.state(t),motion=self.motion.state(t),
                    walk_model_loaded=self.route_cue.learned.weights is not None,
                    walk_model_support=self.route_cue.learned.active(t) and self.route_cue.state(t) is not None,
                    elevated=bool(self.timeline.elevated and self.passage.ready
                                  and self.passage.fresh is not None and 0<=t-self.passage.fresh<.65),
                    route_cue=self.route_cue.state(t),passage=self.passage.state(t),passage_hits=list(self.passage_hits),
                    method=self.method,adaptive_types=list(self.hit_types),
                    relative_hits=list(self.extra_hits),relative_count=m.count,age=age,
                    active=bool(age is not None and age<6 and m.rows and
                                t-m.rows[-1][0]<1.25 and m.events[0][0]>=m.rows[0][0]))
