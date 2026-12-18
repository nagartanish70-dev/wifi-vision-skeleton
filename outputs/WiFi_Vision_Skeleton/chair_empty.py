"""Collect a timed empty-chair reference with silent desktop prompts."""
from chair_check import Test,Gtk,GLib
from chair_lab import Reader,describe
from pathlib import Path
from recordings import save_new
import math,time,json


class Empty(Test):
    def __init__(self):
        self.reader=Reader()
        super().__init__()
        self.win.set_title('WiFi Vision · Empty chair calibration')
        self.deadline=time.monotonic()+12

    def prompt(self,left):
        preparing=self.phase<0
        self.paint([('WiFi Vision · Empty chair',18),
                    ('STEP AWAY' if preparing else 'STAY AWAY',56),
                    (f'{math.ceil(self.deadline-time.monotonic())}s',60),
                    ('Leave the chair and Wi-Fi path clear.',21),
                    ('Recording starts after this countdown.' if preparing else 'Wait for the return message.',16)])

    def tick(self):
        t=time.monotonic()
        if self.phase<0 and t>=self.deadline:
            self.phase=0
            self.start=t
            self.deadline=t+48
            GLib.timeout_add(96,self.collect)
            print('Recording',flush=True)
        if t>=self.deadline:
            self.phase=1
            self.finish()
            return False
        self.prompt(0)
        return True

    def collect(self):
        if self.phase!=0:
            return False
        try:
            values=self.reader.sample()
            t=time.monotonic()-self.start
            if values and t<48:
                self.rows.append([round(t,4),*values])
        except (RuntimeError,ValueError):
            pass
        return True

    def finish(self):
        blocks=[[r for r in self.rows if i*4<=r[0]<(i+1)*4] for i in range(12)]
        ok=all(describe(b) is not None for b in blocks)
        if ok:
            out=Path(__file__).resolve().parent.parent/('chair-empty-'+str(int(time.time()))+'.json')
            out=save_new(out,dict(link=self.reader.link,blocks=blocks))
            print(out,len(self.rows),flush=True)
        else:
            save_new(Path(__file__).resolve().parent.parent/'history'/f'incomplete-empty-{time.time_ns()}.json',
                     dict(link=self.reader.link,blocks=blocks,complete=False))
            print('Incomplete capture',list(map(len,blocks)),flush=True)
        self.paint([('Empty chair · Finished',18),('COME BACK',56),
                    ('Reference saved' if ok else 'Not enough signal',24),
                    (f'{len(self.rows)} readings',18),('You can close this window.',14)])
        self.btn.set_label('Close')


if __name__=='__main__':
    app=Empty()
    Gtk.main()
