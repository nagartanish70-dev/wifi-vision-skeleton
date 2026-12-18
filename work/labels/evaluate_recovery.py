"""Offline comparison of live-style rules. Run python3 -B evaluate_recovery.py."""
from pathlib import Path
from datetime import datetime
import json
from route_match import StairPattern

HISTORY=Path(__file__).resolve().parent.parent/'history'
REFERENCES=['1797452181664374464','1797452962610714660','1797453092045855047']

class Flat55(StairPattern):
    def recovery_limits(self,*args):
        return .75,.55

def read(path):
    return json.loads(path.read_text())

def models(refs):
    return {
        'main':StairPattern(refs,require_counter=True),
        'flat55':Flat55(refs,require_counter=True),
        'relative':StairPattern(refs,require_counter=True,relative_driver=True),
        'adaptive_main':StairPattern(refs,require_counter=True,adaptive=True),
        'adaptive':StairPattern(refs,require_counter=True,relative_driver=True,adaptive=True)
    }

def continuous(files,link):
    # Older snapshots may overlap. Never replay an interval twice or join
    # different captures across restarts. Time here uses PC wall seconds.
    streams=[]
    for path in files:
        d=read(path)
        if d.get('link')!=link or not d['rows']:continue
        start=d.get('start_unix',d.get('wall'))
        rows=[(start+r[0],*r[1:6]) for r in d['rows']]
        breaks=[start+t for t,_ in d.get('gaps',[])]
        streams.append((rows,breaks))
    merged=[]
    for rows,breaks in sorted(streams,key=lambda pair:pair[0][0][0]):
        if merged and rows[0][0]<=merged[-1][0][-1][0]:
            existing,gaps=merged[-1]
            end=existing[-1][0]
            existing.extend(r for r in rows if r[0]>end+.002)
            gaps.extend(x for x in breaks if x>end+.002)
        else:
            merged.append((rows,breaks))
    return merged

def replay(streams,refs,ranges):
    results={name:[] for name in models(refs)}
    for rows,breaks in streams:
        detectors=models(refs)
        i=0
        for t,x,d,b,_,c in rows:
            while i<len(breaks) and breaks[i]<=t:
                for m in detectors.values():m.reset()
                i+=1
            for name,m in detectors.items():
                m.observe(t,[x,d,b],c)
                if not m.matched:continue
                delay=next(dec[0] for dec in m.decisions if dec[-1]=='match')
                match=next(((idx,round(t-cue,2)) for idx,cue,end in ranges
                            if cue<=t-delay and t<=end),None)
                results[name].append(match or ('outside',datetime.fromtimestamp(t).strftime('%d %b %H:%M:%S')))
    return results

def main():
    refs=[read(HISTORY/f'stairs-{n}.json') for n in REFERENCES]
    link=refs[0]['link']
    guides=[g for p in sorted(HISTORY.glob('guided-stair-*.json')) if (g:=read(p))['link']==link]
    times=[]
    for i,g in enumerate(guides,1):
        start=g['start_unix']
        times.append((i,start+g['cue'],start+g['end']))
        rows=[[*row,*counts] for row,counts in zip(g['rows'],g['counters'],strict=True)]
        results=replay([(rows,[b[0] for b in g['gaps']])],refs,[(i,g['cue'],g['end'])])
        print('Test',i,g['result']['reason'], 'limited',g['result']['limited'],results)
    sources=list(HISTORY.glob('stair-debug-*.json'))
    sources+=list((HISTORY.parent.parent/'work/stair-audit').glob('counters-*.json'))
    streams=continuous(sources,link)
    print(len(sources),'files, non-overlapping seconds',round(sum(r[-1][0]-r[0][0] for r,_ in streams),2))
    print('Guided windows fully covered:',[i for i,c,e in times if any(r[0][0]<=c and r[-1][0]>=e for r,_ in streams)])
    print('Continuous replay. Outside events are unlabelled.')
    for name,hits in replay(streams,refs,times).items():print(name,hits)


def stress():
    """Fixed loss simulations on the first five timed walks. Never interpolate beacons."""
    from random import Random
    refs=[read(HISTORY/f'stairs-{n}.json') for n in REFERENCES]
    for i,path in enumerate(sorted(HISTORY.glob('guided-stair-*.json'))[:5],1):
        g=read(path)
        rows=[[*r,*c] for r,c in zip(g['rows'],g['counters'],strict=True)]
        counts=[]
        for loss in (.05,.1):
            hits=0
            for seed in range(20):
                rng=Random(seed)
                m=StairPattern(refs,require_counter=True,relative_driver=True,adaptive=True)
                for t,x,d,b,_,counter in rows:
                    if rng.random()<loss:continue
                    m.observe(t,[x,d,b],counter)
                    if m.matched and any(c[-1]=='match' and t-c[0]>=g['cue'] for c in m.decisions):
                        hits+=1
                        break
            counts.append(hits)
        print('Test',i,'adaptive matches in 20 replays at 5% and 10% random row loss:',counts)

if __name__=='__main__':
    main()
    stress()
