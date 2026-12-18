from pathlib import Path
p=Path('chair.py')
s=p.read_text().replace('if cut is None or value is None or value>3 or abs(value-cut)<.10:', '''# A constant driver average occurred in both labelled classes.
    if cut is None or value is None or not 0 < value <= 3 or abs(value-cut)<.10:''')
s=s.replace('        self.pending = self.pending_since = None\n        self.value', '''        self.pending = self.pending_since = None
        self.last_support = None
        self.value''')
s=s.replace('            self.update_guess(guess, now)','''            if self.cut is not None and (self.change is None or not 0 < self.change <= 3):
                # No usable evidence. Never keep a previous confident label.
                self.pending = self.pending_since = self.last_support = None
                self.guess = self.since = None
            else:
                self.update_guess(guess, now)''')
a=s.index('        # A single changed sample')
b=s.index('    def report(',a)
s=s[:a]+'''        # Suppress a one-poll change, but bound the lifetime of a stale label
        # even when the pending candidate keeps changing.
        if self.cut is not None and self.since is not None and guess != self.guess:
            if self.pending_since is None or self.pending != guess:
                self.pending, self.pending_since = guess, now
            if now-self.pending_since < .45:
                if self.last_support is not None and now-self.last_support >= .9:
                    self.guess, self.since = None, now
                    self.last_support = None
                return
        self.pending = self.pending_since = None
        self.last_support = now
        if self.guess != guess:
            self.guess, self.since = guess, now

'''+s[b:]
s=s.replace("reason='checking' if valid and self.pending_since is not None else None,", """reason=('flat' if valid and self.cut is not None and self.change==0 else
                            'checking' if valid and self.pending_since is not None else None),""")
s=s.replace('                    centers=self.model, uncertain=self.checks.count(None),','                    centers=self.model, evaluation="training-fold checks only", uncertain=self.checks.count(None),')
p.write_text(s)
p=Path('vision.py')
s=p.read_text()
a=s.index("            if self.path=='/api/room' and room:")
b=s.index("            if self.path=='/api/disturbances.csv'",a)
s=s[:a]+"""            if self.path=='/api/room' and room:
                with lock:
                    data=self.room_snapshot(time.monotonic())
                return self.reply(data)
            if self.path=='/api/state':
                with lock:
                    now=time.monotonic()
                    state=demo.state(now) if demo else engine.state(now)
                    if room:
                        state['room']=self.room_snapshot(now)
                    state['disturbances']=list(reversed(event_log.recent))[:8]
                    state['disturbance_log_error']=event_log.error
                return self.reply(state)
"""+s[b:]
s=s.replace('        def do_GET(self):',"""        def room_snapshot(self,now):
            data=room.state(now)
            if chair: data['chair']=chair.state(now)
            data['error']=engine.error
            data['unit']='dB' if engine.sample and engine.sample.unit=='dBm' else 'points'
            return data
        def do_GET(self):""")
p.write_text(s)
for file in ['dashboard.html','room.html']:
 p=Path(file)
 s=p.read_text().replace("   c.reason==='checking'?'Checking a change · showing the last stable estimate.':","""   c.reason==='flat'?'Flat signal · Sitting and standing have produced identical readings.':
   c.reason==='checking'?(guess==='Uncertain'?'Waiting for a stable estimate.':'Checking a change · showing the last stable estimate.'):""")
 if file=='dashboard.html':
  a=s.index('let room=null;\nif(data.mode')
  b=s.index('update(data,room)',a)
  s=s[:a]+"const room=data.room||null;\n"+s[b:]
 p.write_text(s)
p=Path('test_chair.py')
s=p.read_text().replace("c.feed(Sample([-50],-50,'dBm','desk','',2,instant_signal=-50,average_signal=-50,beacon_signal=-50),i*.5)","c.feed(Sample([-50],-50,'dBm','desk','',2,instant_signal=-50,average_signal=-50+i%2,beacon_signal=-50),i*.5)")
p.write_text(s)
