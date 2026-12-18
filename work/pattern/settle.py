from pathlib import Path
s=Path('../../work/pattern/fixed.py').read_text().replace('beacon-burst-v1','beacon-burst-v2').replace('self.changes = deque()','self.changes = deque()\n        self.candidates = deque()').replace('        self.rising = (not cooling and min(counts[1:]) >= 24 and span >= 15.6\n                       and self.burst(b,c,d,e))','''        while self.candidates and t-self.candidates[0][0] > 8:
            self.candidates.popleft()
        if not cooling and min(counts[1:]) >= 24 and span >= 15.6 and self.burst(b,c,d,e):
            self.candidates.append((t,(d+e)/2))
        self.rising = bool(self.candidates)''').replace('        if self.burst(a,b,c,d) and e <= .8*((c+d)/2):','''        for at, peak in self.candidates:
            if t-at < 4 or e > .8*peak:
                continue
            self.burst_start = at-8
            self.candidates.clear()''').replace('            self.count += 1','            self.count += 1\n            break').replace('self.last_hit-12 >= cue','self.burst_start >= cue').replace('yield t','yield t, model.burst_start').replace('for t in replay','for t, start in replay').replace('if t-12 >=','if start >=')
Path('../../work/pattern/flexible.py').write_text(s)
s=Path('evaluate_passage.py').read_text().replace('from passage import','from flexible import').replace('for t in replay','for t, onset in replay').replace("g['cue']<=dt-12","g['cue']<=onset-g['start_unix']")
Path('../../work/pattern/evalflex.py').write_text(s)
