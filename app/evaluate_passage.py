"""Read-only replay of the Wi-Fi burst detector on the stair link."""
from datetime import datetime
from walk_labels import guided
from random import Random
from statistics import median
from local_profiles import required_references
from evaluate_recovery import HISTORY, continuous, read
from passage import Passage, recorded_hits, replay
from walk_compare import Compare


def stress(g,loss):
    rng=Random(451)
    trials=0
    for _ in range(20):
        pairs=[(r,c) for r,c in zip(g['rows'],g['counters'],strict=True) if rng.random()>=loss]
        trials+=bool(recorded_hits(dict(g,rows=[r for r,c in pairs],counters=[c for r,c in pairs])))
    return trials


def first_rise(g):
    gaps=iter(g.get('gaps',[]))
    gap=next(gaps,None)
    model=Passage()
    for (t,_,_,beacon),(_,n) in zip(g['rows'],g['counters'],strict=True):
        while gap and gap[0]<=t:
            model.reset()
            gap=next(gaps,None)
        model.observe(t,beacon,n)
        if model.rising and t-8>=g['cue']:
            return [t-g['cue']]
    return []


def main():
    refs=[read(HISTORY/f'stairs-{n}.json') for n in required_references()]
    link=refs[0]['link']
    walks=list(guided(HISTORY,link,'up'))
    pc=[g for p in sorted(HISTORY.glob('pc-control-*.json')) if (g:=read(p))['link']==link]
    compare=Compare(HISTORY,refs)
    print('Wi-Fi burst evaluation   |   '+Passage.method)
    print('The first seven walks informed the thresholds. Results measure replay fit only.')
    print('Times in seconds after Walk now. Main uses the saved live result.')
    print('Rise is the provisional cue. Adaptive, Rise and Burst use replay. Loss columns show detections out of 20')
    print('when randomly discarding 5% or 10% of the same samples.\n')
    print('Walk     End     Main   Adaptive     Rise    Burst    5%   10%')
    def fmt(hits):
        return f'{hits[0]:.2f}' if hits else '—'
    times=[]
    for i,g in enumerate(walks,1):
        hits=recorded_hits(g)
        if hits: times.append(hits[0])
        print(f"{i:4} {g['end']-g['cue']:7.2f} {fmt(g['hits_after_cue']):>8} {fmt(compare.replay(g)[0]):>10} {fmt(first_rise(g)):>8} {fmt(hits):>8} {stress(g,.05):5} {stress(g,.10):5}")
    if times:print(f'\nBurst on {len(times)}/{len(walks)} walks. Median delay {median(times):.2f} s.')
    for i,g in enumerate(pc,1):
        print(f"PC check {i} ({g['end']:.1f} s), {len(recorded_hits(g))} bursts.")
    sources=sorted(HISTORY.glob('stair-debug-*.json'))+sorted((HISTORY.parent/'work/stair-audit').glob('counters-*.json'))
    streams=continuous(sources,link)
    descents=list(guided(HISTORY,link,'down'))
    print('\nContinuous replay with no start or stop cues sent to the detector.')
    print('Overlapping captures are merged. Each separate stream starts cold.')
    print('Captured minutes',round(sum(r[-1][0]-r[0][0] for r,_ in streams)/60,2))
    print('Walk windows fully covered', [i for i,g in enumerate(walks,1)
          if any(r[0][0]<=g['start_unix']+g['cue'] and r[-1][0]>=g['start_unix']+g['end'] for r,_ in streams)])
    print('Likely descents use the 15 seconds before Start based on reported routine.')
    print('Recorded descents take priority over timing guesses.\n')
    for rows,gaps in streams:
        for t, onset in replay(rows,gaps):
            label='Unlabelled'
            for i,g in enumerate(walks,1):
                dt=t-g['start_unix']
                if g['cue']<=onset-g['start_unix'] and dt<=g['end']:
                    label=f"Walk {i}, +{dt-g['cue']:.2f} s"
                elif -15<=dt<0 and not g['prepare']:
                    label=f'Likely descent, {-dt:.1f} s before Start {i}'
            for i,g in enumerate(descents,1):
                if g['cue']<=onset-g['start_unix'] and t<=g['start_unix']+g['end']:
                    label=f'Downstairs {i}'
            for i,g in enumerate(pc,1):
                if 0<=t-g['start_unix']<=g['end']:label=f'PC check {i}'
            print(datetime.fromtimestamp(t).strftime('%d %b %H:%M:%S'),label)
    print('\nThese beacon changes alone cannot establish a person, direction or floor.')


if __name__=='__main__':
    main()
