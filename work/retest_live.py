import sys,time,json,threading
from pathlib import Path
sys.path.insert(0,'outputs/WiFi_Vision_Skeleton')
from chair_check import Test,read,Gtk,BASE,urlopen
from orig_lab import Reader,PatternMonitor
from chair import Chair
def load(name):return json.loads(Path('outputs/'+name).read_text())
m=PatternMonitor(load('chair-pattern-1797447903.json'),load('chair-empty-1797448233.json'))
reader=Reader()
assert reader.link==m.link
log=[]
done=threading.Event()
def collect():
    while not done.is_set():
        start=time.monotonic()
        try:
            values=reader.sample()
            t=time.monotonic()
            if values:m.feed(t,values)
            c=json.load(urlopen(BASE+'/api/state',timeout=.4))['room']['chair']
            log.append([t,values,c['posture'],c['pattern'],m.guess(t)[0],c['level'],c['sample']])
        except (OSError,ValueError,RuntimeError):pass
        done.wait(max(.01,.096-time.monotonic()+start))
class Compare(Test):
    def prompt(self,left):
        super().prompt(left)
        if self.phase%2 and self.phase>=0:self.lines[3].set_text('Stand in front of your chair.')
    def finish(self):
        done.set()
        out=Path('outputs')/f'chair-live-{int(time.time())}.json'
        out.write_text(json.dumps(dict(rows=log,bounds=bounds)))
        print(out,flush=True)
        super().finish()
    def tick(self):
        before=self.phase
        result=super().tick()
        if before!=self.phase and self.phase<8:bounds.append(self.deadline-9)
        return result
bounds=[]
app=Compare()
app.win.set_keep_above(True)
app.win.present()
threading.Thread(target=collect,daemon=True).start()
Gtk.main()
