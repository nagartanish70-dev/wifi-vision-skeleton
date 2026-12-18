"""Silent desktop hand calibration. Run from the WiFi Vision project."""
from chair_check import Test,Gtk,GLib,Gdk
from chair_lab import Reader
from hand import PLAN,train
from hand_change import STEPS,train_change
from pathlib import Path
from recordings import save_new
import time,math,json

class Hands(Test):
    def __init__(self,paired=False):
        self.paired=paired
        self.plan=STEPS if paired else PLAN
        self.seconds=3 if paired else 6

        self.reader=Reader()
        super().__init__()
        self.win.set_title('WiFi Vision · Hand test')
        self.win.set_keep_above(True)
        self.win.present()
        GLib.timeout_add(96,self.collect)

    def prompt(self,left):
        k='ready' if self.phase<0 else self.plan[self.phase]
        title=dict(ready='GET SEATED',down='BOTH DOWN',right='RIGHT HAND UP',left='LEFT HAND UP')[k]
        hint='Rest both hands on your lap.' if k in ('ready','down') else 'Raise your '+k+' hand beside your head.'
        self.paint([('Stay seated · '+('Prepare' if self.phase<0 else f'{self.phase+1} of {len(self.plan)}'),20),
                    (title,50),(str(left)+'s',52),(hint,22),
                    ('Keep the other hand on your lap.' if k in ('right','left') else 'Keep your shoulders still.',16)])

    def collect(self):
        if self.phase>=len(self.plan):return False
        try:
            values=self.reader.sample()
            t=time.monotonic()-self.deadline+self.seconds
            if self.phase>=0 and values and 0<=t<self.seconds:self.rows.append([round(t,4),*values])
        except (ValueError,RuntimeError,OSError):
            pass
        return True

    def tick(self):
        now=time.monotonic()
        if now-self.deadline>.7 or self.win.get_window().get_state() & Gdk.WindowState.ICONIFIED:
            self.phase=len(self.plan)
            self.paint([('Interrupted',30),('Test stopped',25),('',10),('',10),('',10)])
            self.btn.set_label('Close')
            return False
        if now>=self.deadline:
            if self.phase>=0:
                self.holds.append(self.rows)
                self.rows=[]
            self.phase+=1
            if self.phase==len(self.plan):
                self.finish()
                return False
            self.deadline=now+self.seconds
        self.prompt(math.ceil(self.deadline-now))
        return True

    def finish(self):
        path=Path(__file__).resolve().parent.parent/f'hand-{int(time.time())}.json'
        record=dict(link=self.reader.link,labels=self.plan,blocks=self.holds)
        try:
            result=train_change(record) if self.paired else train(record)
            record['model']=result
            line=f"Right hand · {result['hits']}/2 detected"
            detail=f"False alerts · {result['false']}/{2 if self.paired else 4}     Uncertain · {result['unknown']}/{len(result['predictions'])}"
            path=save_new(path,record)
            print(path,result['predictions'],result['passed'],flush=True)
        except ValueError as exc:
            line=str(exc)
            detail='Training incomplete'
            path=save_new(path,record)
            print(path,exc,flush=True)
        self.paint([('Hand test complete',20),('You can relax',38),(line,24),(detail,18),('Paired test' if self.paired else 'Six separate checks',15)])
        self.btn.set_label('Close')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--paired',action='store_true')
    app=Hands(parser.parse_args().paired)
    Gtk.main()
