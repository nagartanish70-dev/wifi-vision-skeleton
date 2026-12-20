from pathlib import Path
d=Path(__file__).parent
s=(d/'before/passage.py').read_text().replace("method = 'beacon-burst-v8'","method = 'beacon-burst-v9'").replace("logged_methods = (method,","logged_methods = (method, 'beacon-burst-v8',")
s=s.replace('        self.return_hit=False','        self.return_hit=False\n        self.return_lull=self.long_rise=None')
s=s.replace('    def _check_return(self,t):','''    def _long_return(self,t):
        """Require a post-hit lull, eight sustained seconds, then a distinct fall."""
        if self.return_hit or self.resume_hit is None or t-self.resume_hit<2:
            return
        bins=[[],[],[],[]]
        for when,changed in reversed(self.changes):
            if t-when>=8 or when<=self.resume_hit:
                break
            bins[int((t-when)//2)].append(changed)
        if len(bins[0])<12:
            return
        recent=sum(bins[0])/len(bins[0])
        if self.long_rise is not None:
            at,peak=self.long_rise
            if 2<=t-at<=10 and recent<=.15 and self.supported:
                self.rise_at=at
                self._confirm(t,at-8,peak,recent,False)
                self.return_hit=True
            return
        if recent<=.10:
            self.return_lull=t
        if (self.return_lull is None or not 8<=t-self.return_lull<=12
                or self.resume_short is None or self.resume_short<=self.return_lull
                or min(map(len,bins))<12):
            return
        rates=[sum(b)/len(b) for b in bins]
        levels=[v for _,v in self.levels]
        if min(rates)>=.25 and sum(rates)/4>=.40 and max(levels)-min(levels)>=5:
            self.long_rise=(t,sum(rates)/4)

    def _check_return(self,t):''').replace('            self._check_return(t)','            self._check_return(t)\n            if not self.matched:self._long_return(t)')
(d/'trial.py').write_text(s)
s=Path('../../work/returns/verify.py').read_text()
(d/'verify.py').write_text(s)
