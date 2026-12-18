from study import *
from compare import candidate
from old_trial import estimate as old
from direction_trial import baseline_estimate
print('Stair radar v2  |  18 December 2026  |  Local development replay')
print('Saved Wi-Fi signals used to choose the rule. These results do not measure future accuracy.')
print('Guided walks use reported directions, including corrections. Both versions replay the same data.')
print('The live results in the dashboard are kept separately. Times below use the PC clock.\n')
print('Guided walk   v1         v2         Estimate after cue    Change rates (%)')
def check(e):
 onset,t,end,r,z,a=e
 v1=old(z,a)
 assert v1==baseline_estimate(z,a) and r['guess']==candidate(z,a,v1['guess'])
 return v1['guess'],r['guess']
for k,g in gs.items():
 e=next((e for e in track([(*r,*c) for r,c in zip(g['rows'],g['counters'])],[p[0] for p in g['gaps']]) if g['cue']<=e[0] and e[2]<=g['end']),None)
 if e:
  one,two=check(e)
  assert recorded_trial(g)[0]['guess']==two
  print(f"{k:<13} {one:<10} {two:<10} {e[2]-g['cue']:6.2f} s              {e[3]['rates']}")
 else: print(k,'no estimate')
print('\nContinuous recordings, excluding the guided walks above.')
print('Timing alone cannot establish whether someone walked past or which way they went.')
print('The 19:25 and 19:26 bursts align with the reported down and up sequence.')
print('Signal coverage totals %.1f minutes, including overlapping guided walks.'%sum((rows[-1][0]-rows[0][0])/60 for rows,g in streams))
print('Burst time             v1         v2')
for k,e in observed():
 if k not in gs:
  one,two=check(e)
  print(f"{datetime.fromtimestamp(e[1]):%d %b %H:%M:%S}        {one:<10} {two:<10}")
print('\nThe new rule checks six two-second intervals within the same 12-second window.')
print('A strong early peak can survive a partial rebound. A descent requires a quiet finish.')
print('Fewer than 12 fresh transitions in any interval leaves the direction unclear.')
