"""Manual landmarks on a single walk. The detector never receives these labels."""
from datetime import datetime
from math import isfinite
from passage import Passage
from route_cue import RouteCue
from short_motion import METHOD as SHORT_METHOD
import json


def comparison_row(result):
    """Align both trips to the same numbered sections, regardless of direction."""
    rates=[leg['rate'] if leg else None for leg in result['sections']]
    if result['direction']=='up':
        rates.reverse()
    return dict(stamp=result['stamp'],seconds=result['marks'][-1],rates=rates,
                live=result['burst'],replay=result['replay_burst'],warning=result['replay_warning'],
                limited=bool(result['limited'] or result['gaps']))


def latest_reports(folder,link):
    latest=None
    comparison={}
    for path in sorted(folder.glob('turn-walk-*.json'),reverse=True):
        try:
            data=json.loads(path.read_text())
            if data['schema']=='turn-walk-v1' and data['link']==link:
                if latest is not None and data.get('direction','down') in comparison:
                    continue
                result=report(data)
                if latest is None:
                    latest=result
                if result['arrived']:
                    comparison[result['direction']]=comparison_row(result)
                if len(comparison)==2:
                    break
        except (OSError,KeyError,ValueError,TypeError,IndexError,OverflowError):
            continue
    return latest,comparison


def last_report(folder,link):
    return latest_reports(folder,link)[0]


def interval(data,a,b):
    """Fraction of consecutive fresh beacon readings that changed within a leg."""
    if a is None or b is None or b<=a:
        return None
    start,end=data['cue']+a,data['cue']+b
    changed=n=0
    prev=first=last=None
    bad=any(start<=at<end for at,_ in data['gaps'])
    for (t,_,_,value),(_,counter) in zip(data['rows'],data['counters'],strict=True):
        if t<start or t>=end:continue
        if counter is None or value is None or not isfinite(value):
            bad=True
            continue
        if prev is not None:
            if counter==prev[0]:continue
            if counter<prev[0] or t-last>=.65:bad=True
            n+=1
            changed+=int(value!=prev[1])
        else:first=t
        prev=(counter,value)
        last=t
    valid=(not bad and n>=max(8,6*(b-a)) and first-start<.65 and end-last<.65)
    return dict(seconds=round(b-a,2),updates=n,rate=round(100*changed/n) if valid else None)


def replay_cues(data):
    detector=Passage()
    breaks=iter(data['gaps'])
    gap=next(breaks,None)
    short=gradual=None
    for (t,_,_,beacon),(_,n) in zip(data['rows'],data['counters'],strict=True):
        if t>data['end']:break
        while gap and gap[0]<=t:
            detector.reset()
            gap=next(breaks,None)
        detector.observe(t,beacon,n)
        if short is None and t-data['cue']>=3 and detector.short.detected:
            short=round(t-data['cue'],2)
        if gradual is None and detector.gradual_after(data['cue']):
            gradual=round(detector.gradual_at-data['cue'],2)
        if short is not None and gradual is not None:break
    return short,gradual


def replay_gradual(data):
    return replay_cues(data)[1]


def replay_route(data):
    """Replay without turn labels. Ignore held colors between fresh cues."""
    detector=Passage()
    cue=RouteCue(data.get('link'))
    evidence=[]
    warning=burst=None
    gaps=iter(data['gaps'])
    gap=next(gaps,None)
    for (t,instant,driver,beacon),(_,n) in zip(data['rows'],data['counters'],strict=True):
        if t>data['end']:break
        while gap and gap[0]<=t:
            detector.reset()
            cue.reset()
            gap=next(gaps,None)
        detector.observe(t,beacon,n)
        cue.observe(t,(instant,driver,beacon),n,detector.matched,
                    detector.rising or detector.gradual_at is not None or detector.early_until is not None,detector)
        start=data['cue']
        elapsed=t-start
        if elapsed>=3 and (cue.last_support==t or cue.learned.support==t):
            evidence.append((elapsed,cue.state(t)))
        if elapsed<0 or burst is not None:
            continue
        if detector.after(start):
            burst=round(elapsed,2)
        elif warning is None and detector.ready and (
                detector.rising_after(start) or detector.gradual_after(start)
                or (detector.early_at is not None and detector.early_at-4>=start)
                or (elapsed>=3 and cue.state(t))):
            warning=round(elapsed,2)
    return evidence,warning,burst


def report(data):
    end=data['end']-data['cue']
    up=data.get('direction')=='up'
    arrived=data['arrival']==('door' if up else 'router') and data['result']['reason']=='Stopped' and end>0
    marks=[0,*data['turn_times']]
    marks.extend([None]*(4-len(marks)))
    marks.append(round(end,3) if arrived else None)
    evidence,warning,burst=replay_route(data)

    def measure(times):
        legs=[]
        for a,b in zip(times,times[1:]):
            leg=interval(data,a,b)
            if leg and leg['rate'] is not None:
                leg['support']=next((source for t,source in evidence if a<=t<b),None)
            legs.append(leg)
        return legs

    # Preserve actual markers and the original unsplit legs for old clients.
    # Point 5 is a time estimate for display only, never a detector input.
    points=[6,5,4,3,2,1] if up else [1,2,3,4,5,6]
    split=points.index(5)
    a,b=marks[split-1:split+1]
    midpoint=(a+b)/2 if a is not None and b is not None and b>a else None
    point_times=marks[:split]+[midpoint]+marks[split:]
    live=data.get('gradual_method')==Passage.gradual_method and 'gradual_rise' in data
    short_live=data.get('short_method')==SHORT_METHOD and 'first_short' in data
    short,gradual=(None,None) if live and short_live else replay_cues(data)
    return dict(gradual=data['gradual_rise'] if live else gradual,gradual_replay=not live,
                first_short=data['first_short'] if short_live else short,short_replay=not short_live,
                stamp=datetime.fromtimestamp(data['start_unix']).strftime('%d %b · %H:%M:%S'),
                direction='up' if up else 'down',arrived=arrived,marks=marks,legs=measure(marks),
                points=points,point_times=point_times,sections=measure(point_times),
                estimated_points=[5] if midpoint is not None else [],
                baseline=interval(data,-8,0) if end>=0 else None,
                replay_warning=warning,replay_burst=burst,replay_method=Passage.method,
                rise=data['passage_rise'],burst=next(iter(data['passage_hits']),None),
                gaps=len(data['gaps']),limited=data['result']['limited'])
