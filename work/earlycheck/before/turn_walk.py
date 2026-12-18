"""Manual landmarks on a single walk. The detector never receives these labels."""
from datetime import datetime
from math import isfinite
from passage import Passage
import json


def last_report(folder,link):
    for path in sorted(folder.glob('turn-walk-*.json'),reverse=True):
        try:
            data=json.loads(path.read_text())
            if data['schema']=='turn-walk-v1' and data['link']==link:
                return report(data)
        except (OSError,KeyError,ValueError,TypeError,IndexError,OverflowError):
            continue
    return None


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


def replay_gradual(data):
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


def report(data):
    end=data['end']-data['cue']
    arrived=data['arrival']=='router' and data['result']['reason']=='Stopped' and end>0
    marks=[0,*data['turn_times']]
    marks.extend([None]*(4-len(marks)))
    marks.append(round(end,3) if arrived else None)
    legs=[interval(data,a,b) for a,b in zip(marks,marks[1:])]
    live=data.get('gradual_method')==Passage.gradual_method and 'gradual_rise' in data
    return dict(gradual=data['gradual_rise'] if live else replay_gradual(data),gradual_replay=not live,
                stamp=datetime.fromtimestamp(data['start_unix']).strftime('%d %b · %H:%M:%S'),
                arrived=arrived,marks=marks,legs=legs,baseline=interval(data,-8,0) if end>=0 else None,
                rise=data['passage_rise'],burst=next(iter(data['passage_hits']),None),
                gaps=len(data['gaps']),limited=data['result']['limited'])
