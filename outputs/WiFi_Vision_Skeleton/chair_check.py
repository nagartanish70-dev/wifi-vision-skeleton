"""Silent desktop client for a fixed-model live posture test."""
import json
import time
from pathlib import Path
from recordings import save_new
from urllib.request import urlopen, Request
import gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, GLib, Gdk

BASE='http://127.0.0.1:8765'
def read():
    data=json.load(urlopen(BASE+'/api/room',timeout=.7))
    c=data['chair']
    if data['test']['running'] or not c['ready'] or not c['trained'] or data['error']:
        raise ValueError('Sensor unavailable')
    return c

class Test:
    def __init__(self):
        self.win=Gtk.Window(title='WiFi Vision  •  Silent accuracy test')
        self.win.set_default_size(810,510)
        self.win.set_position(Gtk.WindowPosition.CENTER)
        self.win.connect('destroy',lambda *_:Gtk.main_quit())
        self.win.connect('key-press-event',self.key)
        self.box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
        self.box.set_border_width(28)
        self.win.add(self.box)
        self.lines=[]
        for i in range(5):
            line=Gtk.Label()
            self.box.pack_start(line, True,True,0)
            self.lines.append(line)
        self.btn=Gtk.Button(label='Stop test')
        self.btn.connect('clicked',lambda *_:self.win.destroy())
        self.box.pack_start(self.btn,False,False,0)
        self.phase=-1
        self.holds=[]
        self.rows=[]
        self.sample=read()
        self.cut=self.sample['cutoff']
        self.deadline=time.monotonic()+10
        self.win.show_all()
        self.prompt(10)
        GLib.timeout_add(120,self.tick)

    def key(self,w,event):
        if event.keyval==65307:
            w.destroy()
    def paint(self,items):
        for label,(text,size) in zip(self.lines,items):
            label.set_markup(f'<span font_desc="Sans Bold {size}">{GLib.markup_escape_text(text)}</span>')

    def prompt(self,left):
        i=self.phase
        heading='WiFi Vision  ·  Silent chair test' if i<0 else f'Round {i//2+1} of 4'
        action='GET SEATED' if i<0 else 'STAND UP' if i%2 else 'SIT DOWN'
        hint='Stay beside your chair.' if i>=0 and i%2 else 'Sit in your usual position.'
        after='Results' if i==7 else 'Sit down' if (i+1)%2==0 else 'Stand up'
        self.paint([(heading,17),(action,62),(str(left)+'s',54),(hint,20),('Next  ·  '+after,16)])

    def tick(self):
        try:
            t=time.monotonic()
            if t-self.deadline>.7 or self.win.get_window().get_state() & Gdk.WindowState.ICONIFIED:
                raise ValueError('Test window paused or hidden')
            if t>=self.deadline:
                if self.phase>=0:
                    self.holds.append(self.rows)
                    self.rows=[]
                self.phase+=1
                if self.phase==8:
                    self.finish()
                    return False
                self.deadline=t+9
            self.prompt(max(1,int(self.deadline-t+.999)))
            s=read()
            if s['cutoff']!=self.cut:raise ValueError('Settings changed')
            if self.phase>=0:
                self.rows.append([round(time.monotonic()-self.deadline+9,3),s['sample'],s['posture'],s['previous'] if s.get('pattern') else s['baseline']])
            return True
        except Exception as e:
            print('Interrupted',e,flush=True)
            self.paint([('Test interrupted',24),('Check the sensor and retry.',18),('',10),('',10),('',10)])
            self.btn.set_label('Close')
            return False

    def finish(self):
        stamps=[r[-1][1] for r in self.holds]
        summary=[]
        for i,rows in enumerate(self.holds):
            label=['Sitting','Standing'][i%2]
            totals={'correct':0,'wrong':0,'uncertain':0}
            longest=run=0
            for (_,_,v,_),a,b in zip(rows,[0]+[row[0] for row in rows[1:]],[row[0] for row in rows[1:]]+[9]):
                dt=max(0,min(b,9)-max(4,a))
                key='correct' if v==label else 'uncertain' if v=='Uncertain' else 'wrong'
                totals[key]+=dt
                run=run+dt if key=='wrong' else 0
                longest=max(longest,run)
            summary.append(dict(target=label,final=rows[-1][2],baseline=rows[-1][3],longest_wrong=round(longest,2),**{k:round(v,2) for k,v in totals.items()}))
        ok=sum(x['target']==x['final'] for x in summary)
        maybe=sum(x['final']=='Uncertain' for x in summary)
        total=sum(x['correct'] for x in summary)
        out=Path(__file__).resolve().parent.parent/('chair-accuracy-'+str(int(time.time()))+'.json')
        out=save_new(out,dict(summary=summary,holds=self.holds,cutoff=self.cut))
        print(out,summary,flush=True)
        try:
            req=Request(BASE+'/api/chair/result',data=json.dumps(dict(stamps=stamps)).encode(),headers={'Origin':BASE,'Content-Type':'application/json'})
            print(urlopen(req,timeout=2).read(),flush=True)
        except OSError as e:print(e,flush=True)
        self.paint([('WiFi Vision  ·  Test complete',18),(f'{ok}/8 correct',42),(f'{maybe} uncertain   ·   {8-ok-maybe} wrong',24),(f'Correct for {total:.1f} of 40 seconds',21),('Scored the last 5 seconds of each hold',15)])
        self.btn.set_label('Close')
if __name__=='__main__':
    app=Test()
    Gtk.main()
