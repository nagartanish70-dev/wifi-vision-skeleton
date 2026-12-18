"""Read-only evaluation of the frozen direction trial."""
from datetime import datetime
from walk_labels import guided
from collections import Counter
from random import Random
from direction_trial import recorded_trial, METHOD
from local_profiles import required_references
from evaluate_recovery import read, HISTORY, continuous
from passage import Passage


def noise(data, loss):
    totals=Counter()
    for seed in range(25):
        rng=Random(seed)
        samples=[(r,c) for r,c in zip(data['rows'],data['counters'],strict=True)
                 if rng.random()>=loss]
        trial=recorded_trial(dict(data,rows=[r for r,c in samples],counters=[c for r,c in samples]))
        totals[trial[0]['guess'] if trial else 'none']+=1
    return '/'.join(str(totals[key]) for key in ('up','down','unclear','none'))


def events(rows,gaps):
    m=Passage()
    gaps=iter(gaps)
    gap=next(gaps,None)
    for t,_,_,b,_,n in rows:
        while gap is not None and gap<=t:
            m.reset()
            gap=next(gaps,None)
        m.observe(t,b,n)
        if m.trial.decided:
            yield m.burst_start,m.last_hit,t,m.trial.result['guess']


def main():
    link=read(HISTORY/f'stairs-{required_references()[0]}.json')['link']
    labels=[]
    print('Stair direction experiment  | ',METHOD)
    print('The rule was developed with recorded walks.')
    print('These are development replays. Only new live tests can check performance.')
    print('The estimator receives beacon changes and timestamps alone.')
    print('A rise starts three 4-second windows, one before and two after the rise.')
    print('Percentages show the share of fresh readings that changed in each window.')
    print('Time is measured after the walk cue. Rows with no decision show a dash.')
    print('Simulated loss columns count up/down/unclear/no decision in 25 replays each.\n')
    print('Walk       Estimate   Time      Beacon changes (%)        5% loss     10% loss')
    for label,pattern in [('Up','guided-stair'),('Down','guided-descent'),('PC','pc-control')]:
        tests=(list(guided(HISTORY,link,label.lower())) if label!='PC' else
               [g for p in sorted(HISTORY.glob(pattern+'-*.json')) if (g:=read(p))['link']==link])
        for i,g in enumerate(tests,1):
            name=f'{label} {i}'
            labels.append((name,g['start_unix'],g['start_unix']+g['cue'],g['start_unix']+g['end']))
            trial=recorded_trial(g)
            if not trial:
                print(f'{name:<10} —')
                continue
            r=trial[0]
            print(f"{name:<10} {r['guess']:<9} {r['seconds']:>5.2f} s   {str(r['rates']):<21} {noise(g,.05):>10}  {noise(g,.10):>10}")
    print('\nContinuous replay with button times used only for scoring.')
    print('A possible descent means a burst within 15 seconds before an upstairs test.')
    print('Those timings are approximate and excluded from the labelled tests.\n')
    files=list(HISTORY.glob('stair-debug-*.json'))+list((HISTORY.parent/'work/stair-audit').glob('counters-*.json'))
    streams=continuous(files,link)
    print('Burst time          Estimate   Context')
    for rows,gaps in streams:
        for onset,hit,t,guess in events(rows,gaps):
            context='Unlabelled'
            for name,begin,cue,end in labels:
                if cue<=onset and hit<=end:
                    context=name
                    break
                if name.startswith('Up') and 0<begin-hit<=15:
                    context='Possible descent before '+name
            print(f"{datetime.fromtimestamp(hit):%d %b %H:%M:%S}     {guess:<9}  {context}")
    print('\nThe signal cannot confirm occupancy or the physical direction of a person.')


if __name__=='__main__':
    main()
