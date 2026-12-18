"""Score two uninterrupted holds against the live dashboard, without training."""
from chair_check import Test, Gtk, GLib, Gdk, read
from pathlib import Path
from recordings import save_new
import json, time, math

LABELS = ('Sitting', 'Standing')
SECONDS = 24

def score(rows):
    totals = dict.fromkeys((*LABELS,'Uncertain'),0)
    for row,end in zip(rows,[r[0] for r in rows[1:]]+[SECONDS]):
        totals[row[2]] += end-row[0]
    return {k:round(v,2) for k,v in totals.items()}

class Solo(Test):
    def __init__(self,standing_only=False):
        self.standing_only=standing_only
        self.reports=[]
        self.stamp=int(time.time())
        super().__init__()
        if standing_only:
            self.phase=1
        self.win.set_keep_above(True)
        self.win.present()

    def prompt(self,left):
        standing=self.standing_only or self.phase>0
        action={-1:'GET SEATED',0:'STAY SEATED',1:'STAND UP',2:'KEEP STANDING'}[self.phase]
        hint='Stand beside the chair in the Wi-Fi path.' if standing else 'Sit normally in your chair.'
        note='Recording begins after countdown.' if self.phase%2 else 'Recording · Hold this position.'
        if self.phase==1 and not self.standing_only:
            note=f"Seated test · {self.reports[0]['Sitting']:.1f} of {SECONDS}s matched"
        self.paint([('Standing retest' if self.standing_only else 'Standing only · 2 of 2' if standing else 'Sitting only · 1 of 2',20),
                    ('STAND UP' if self.standing_only and self.phase<0 else action,52),(f'{left}s',54),(hint,19),(note,16)])

    def tick(self):
        try:
            c=read()
            now=time.monotonic()
            if not c.get('pattern') or c['cutoff']!=self.cut or now-self.deadline>.8 or self.win.get_window().get_state() & Gdk.WindowState.ICONIFIED:
                raise ValueError('Test interrupted or detector changed')
            if now>=self.deadline:
                if self.phase in (0,2):
                    label=LABELS[self.phase//2]
                    result=score(self.rows)
                    path=Path(__file__).resolve().parent.parent/f'chair-solo-{self.stamp}-{label.lower()}.json'
                    path=save_new(path,dict(prompt=label,seconds=result,rows=self.rows))
                    self.reports.append(result)
                    print(path,result,flush=True)
                    self.rows=[]
                    if self.phase==2:
                        self.paint([('Solo tests complete',24),('You can relax',40),
                                    ("Standing only" if self.standing_only else f"Sitting matched · {self.reports[0]['Sitting']:.1f} / 24 s",22),
                                    (f"Standing matched · {result['Standing']:.1f} / 24 s",22),
                                    ('Live model unchanged',16)])
                        self.btn.set_label('Close')
                        return False
                self.phase+=1
                self.deadline=now+(10 if self.phase%2 else SECONDS)
            if self.phase in (0,2) and (not self.rows or c['sample']!=self.rows[-1][1]):
                self.rows.append([round(now-self.deadline+SECONDS,3),c['sample'],c['posture'],c['pattern'],c['level']])
            self.prompt(math.ceil(self.deadline-now))
            return True
        except Exception as exc:
            print('Interrupted',exc,flush=True)
            self.paint([('Test interrupted',24),(str(exc),16),('',10),('',10),('',10)])
            self.btn.set_label('Close')
            return False

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--standing-only',action='store_true')
    app=Solo(parser.parse_args().standing_only)
    Gtk.main()
