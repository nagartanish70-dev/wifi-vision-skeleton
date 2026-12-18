from pathlib import Path
def edit(name, *pairs):
 p=Path(name+'.py')
 s=p.read_text()
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s)
edit('passage',('        self.changes = deque()', '        self.changes = deque()\n        self.energy = deque()'),('        q.append((t, int(beacon != previous)))','''        q.append((t, int(beacon != previous)))
        self.energy.append((t, (beacon-previous)**2))'''),('            q.popleft()', '            q.popleft()\n            self.energy.popleft()'))
edit('direction_trial',("METHOD = 'burst-shape-v2'", """METHOD = 'burst-shape-v2'
TIMING_METHOD = 'beacon-timing-v1'
# Avoid drawing an arrow from a shift of less than one nominal sample.
TIMING_MARGIN = .10


def timing_estimate(energy, rise):
    '''Weighted center of fresh beacon changes relative to the first rise.'''
    samples = [(t-rise, weight) for t, weight in energy if -4 < t-rise <= 4]
    weight = sum(w for _, w in samples)
    counts = [0]*4
    for dt, _ in samples:
        counts[0 if dt <= -2 else 1 if dt <= 0 else 2 if dt <= 2 else 3] += 1
    if min(counts) < 12 or not weight:
        return dict(method=TIMING_METHOD, guess='unclear', score=None, weak=True)
    score = round(sum(dt*w for dt, w in samples)/weight, 4)
    guess = 'up' if score < 0 else 'down' if score > 0 else 'unclear'
    return dict(method=TIMING_METHOD, guess=guess, score=score, weak=abs(score)<TIMING_MARGIN)


def map_decision(shape, timing):
    other = timing['guess']
    if shape != 'unclear' and other != 'unclear' and shape != other:
        return 'unclear', 'conflict'
    if shape != 'unclear':
        return shape, 'both' if other == shape and not timing['weak'] else 'shape'
    if other != 'unclear' and not timing['weak']:
        return other, 'timing'
    return 'unclear', 'weak' if other != 'unclear' else 'unclear'
"""),("        self.at = t\n", """        timing = timing_estimate(burst.energy, self.pending)
        arrow, source = map_decision(self.result['guess'], timing)
        self.result.update(timing=timing, map_guess=arrow, map_source=source)
        self.at = t
"""))
edit('walk_session',("from direction_trial import METHOD","from direction_trial import METHOD,TIMING_METHOD"),("data['trial_method']=METHOD","data['trial_method']=METHOD\n                data['timing_method']=TIMING_METHOD"))
edit('walk_compare',('import METHOD, LEGACY_METHOD,','import METHOD, TIMING_METHOD, LEGACY_METHOD,'),
('        self.previous_validation=', '        self.timing_validation={d:dict(v) for d,v in self.validation.items()}\n        self.previous_validation='),
('        if loading:self.automatic.append(entry)',"""        timing=record.get('timing')
        if isinstance(timing,dict) and timing.get('method')==TIMING_METHOD:
            entry['timing']={k:timing[k] for k in ('guess','score','weak','method')}
            entry.update(map_guess=record.get('map_guess'),map_source=record.get('map_source'))
        if loading:self.automatic.append(entry)"""),
('        outcome=None','        outcome=timing_outcome=None'),('            scores[direction][outcome]+=1',"""            scores[direction][outcome]+=1
            if saved_method==METHOD and data.get('timing_method')==TIMING_METHOD:
                timing=first.get('timing',{}) if first else {}
                timed=timing.get('guess','unclear') if bursts else 'missed'
                timing_outcome=('correct' if timed==direction else timed if timed in ('unclear','missed') else 'wrong')
                self.timing_validation[direction][timing_outcome]+=1"""),
('entry=dict(trial_method=saved_method if checked else METHOD,','entry=dict(trial_method=saved_method if checked else METHOD,timing_outcome=timing_outcome,'),
('return dict(trial_method=METHOD,automatic=list(self.automatic),',"""return dict(trial_method=METHOD,automatic=list(self.automatic),timing_method=TIMING_METHOD,
                    timing_validation={k:dict(v) for k,v in self.timing_validation.items()},"""))
edit('test_direction_trial',('from direction_trial import LEGACY_METHOD,','from direction_trial import timing_estimate,map_decision,TIMING_METHOD,LEGACY_METHOD,'),
('p=SimpleNamespace(changes=', 'p=SimpleNamespace(energy=[],changes='),
('    def test_wait_and_expire(self):','''    def test_timing_is_weighted_and_cautious(self):
        def sample(weights):
            return timing_estimate([(i/10, weights.get(i,0)) for i in range(-45,55)],0)
        early=sample({-10:4,10:1,41:100,-40:100})
        self.assertEqual((early['score'],early['guess']),(-.6,'up'))
        self.assertEqual(map_decision('unclear',early),('up','timing'))
        self.assertEqual(map_decision('down',early),('unclear','conflict'))
        self.assertEqual(map_decision('up',early),('up','both'))
        late=sample({-10:1,10:4})
        self.assertEqual(map_decision('unclear',late),('down','timing'))
        weak=sample({-10:1,11:1})
        self.assertEqual(weak['guess'],'down')
        self.assertEqual(map_decision('unclear',weak),('unclear','weak'))
        self.assertEqual(sample({})['guess'],'unclear')
        self.assertIsNone(timing_estimate([(i/10,1) for i in range(-39,25)],0)['score'])

    def test_energy_only_uses_fresh_beacons(self):
        p=Passage()
        for i,(value,n) in enumerate([(-62,1),(-62,2),(-80,2),(-60,3),(-59,4)]):
            p.observe(i/10,value,n)
        self.assertEqual(list(p.energy),[(.3,4),(.4,1)])
        p.observe(1.5,-59,5)
        self.assertFalse(p.energy)

    def test_wait_and_expire(self):'''),
("            self.assertEqual(indexed.validation['up']['correct'],1)", """            self.assertEqual(up['estimate']['timing']['method'],TIMING_METHOD)
            for label in ['up','down']:
                self.assertEqual(sum(indexed.timing_validation[label].values()),1)
            self.assertEqual(indexed.validation['up']['correct'],1)"""),
("            self.assertEqual(sum(WalkSession(folder,refs).compare.validation['up'].values()),0)", """            restored=WalkSession(folder,refs).compare
            self.assertEqual(sum(restored.validation['up'].values()),0)
            self.assertEqual(sum(restored.timing_validation['up'].values()),0)"""))
