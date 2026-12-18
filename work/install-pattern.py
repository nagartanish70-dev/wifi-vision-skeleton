from pathlib import Path
p=Path('vision.py')
s=p.read_text().replace("    p.add_argument('--room-trial'", """    p.add_argument('--chair-pattern',type=Path,help='Local high-rate chair calibration file.')
    p.add_argument('--room-trial'""")
s=s.replace("    result_path=ROOT.parent/'chair-latest.json'", """    pattern=None
    if chair and a.chair_pattern:
        from chair_lab import PatternMonitor,Reader
        try:
            candidate=PatternMonitor(json.loads(a.chair_pattern.read_text()))
            probe=Reader()
            if candidate.link==probe.link==chair.link:
                pattern=candidate
            else:
                print('Different Wi-Fi link. Skipping chair pattern.')
        except (KeyError,TypeError,OSError,ValueError,RuntimeError,IndexError) as exc:
            print('Skipping chair pattern',exc)
    result_path=ROOT.parent/'chair-latest.json'""")
s=s.replace("    def sampler():","""    def pattern_sampler():
        while not stop.is_set():
            start=time.monotonic()
            try:
                values=probe.sample()
                with lock:
                    if values and chair.match:
                        pattern.feed(time.monotonic(),values)
                    elif not chair.match:
                        pattern.rows.clear()
            except (ValueError,RuntimeError,OSError):
                with lock:
                    pattern.rows.clear()
                stop.wait(.5)
            stop.wait(max(.01,.096-(time.monotonic()-start)))

    def sampler():""")
s=s.replace('                        if chair: chair.feed(s,now)','                        if chair: chair.feed(s,now,pattern.guess(now) if pattern else None)')
s=s.replace('    if not demo: thread=threading.Thread','    if pattern: threading.Thread(target=pattern_sampler,daemon=True).start()\n    if not demo: thread=threading.Thread')
p.write_text(s)
p=Path('chair.py')
s=p.read_text().replace('    def feed(self, sample, now):','    def feed(self, sample, now, pattern=None):').replace('        self.shadow = None','        self.shadow = None\n        self.pattern = None')
s=s.replace('        current = self.state(now)','        self.pattern = pattern\n        current = self.state(now)')
s=s.replace("        return dict(trained=bool(self.model)", """        legacy = NAMES[self.guess] if stable else 'Uncertain'
        current = self.pattern[0] if self.pattern and valid else legacy
        return dict(trained=bool(self.model)""")
s=s.replace("                    posture=NAMES[self.guess] if stable else 'Uncertain',","""                    posture=current, previous=legacy,
                    pattern=self.pattern[1] if valid and self.pattern else None,""")
s=s.replace("seconds=self.seconds, source=f'{self.seconds}-second variation'", "seconds=4 if self.pattern else self.seconds, source='4-second pattern' if self.pattern else f'{self.seconds}-second variation'")
s=s.replace("threshold=self.cut, correct=", "method='pattern' if self.pattern else 'variation',threshold=self.cut, correct=")
p.write_text(s)
p=Path('start-room.sh')
s=p.read_text().replace(' --event-log',' --chair-pattern ../chair-pattern-1797447903.json --event-log')
p.write_text(s)
for f in ['dashboard.html','room.html']:
 p=Path(f);s=p.read_text().replace("   c.reason==='flat'?", """   c.pattern==='waiting'?'Waiting for four seconds of fresh Wi-Fi readings.':
   c.pattern==='flat'?'No variation · both postures can look the same.':
   c.pattern==='mixed'?'No clear match to the recorded postures.':
   c.pattern==='pattern'?'4-second Wi-Fi pattern · Experimental · Standing is less reliable.':
   c.reason==='flat'?""")
 p.write_text(s)
p=Path('chair_check.py')
s=p.read_text().replace("s['posture'],s['baseline']","s['posture'],s['previous'] if s.get('pattern') else s['baseline']")
p.write_text(s)
