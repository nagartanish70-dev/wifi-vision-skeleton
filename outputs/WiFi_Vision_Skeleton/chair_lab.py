"""Silent high-rate chair experiment. Only queries the associated Wi-Fi station."""
import json
import math
import random
import re
from statistics import median, fmean, pstdev
import time
from pathlib import Path
from recordings import save_new

from radio import WifiReader, command, station_signal, quantile
from chair import NAMES,key_for


class Reader:
    def __init__(self):
        self.radio=WifiReader()
        s=self.radio.read()
        if not s.station:
            raise ValueError('Linux Wi-Fi station statistics required')
        self.station=s.station
        self.link=key_for(s.key)
        self.previous=None
        self.counters=(None,None)

    def sample(self):
        text=command(['iw','dev',self.radio.selected,'station','get',self.station])
        counts=dict(re.findall(r'^\s*(rx packets|beacon rx):\s*(\d+)',text,re.M))
        self.counters=tuple(int(counts[k]) if k in counts else None for k in ('rx packets','beacon rx'))
        if not counts or self.station not in text.lower():
            raise ValueError('Wi-Fi link changed')
        if counts==self.previous:
            return None
        self.previous=counts
        values=[station_signal(text,k) for k in ('signal','signal avg','beacon signal avg')]
        return None if None in values else values


def describe(rows):
    # The same four-second window is available at an arbitrary live instant.
    if len(rows)<20 or rows[-1][0]-rows[0][0]<3.4:
        return None
    if any(not 0<b[0]-a[0]<.65 for a,b in zip(rows,rows[1:])):
        return None
    raw,driver,beacon=zip(*(r[1:4] for r in rows))
    x=[]
    for col in (raw,driver,beacon):
        lo,hi=quantile(col,.1),quantile(col,.9)
        x.extend([median(col),hi-lo,fmean(abs(b-a) for a,b in zip(col,col[1:]))])
    x.extend([fmean(a-b for a,b in zip(driver,beacon)),fmean(abs(a-b) for a,b in zip(raw,beacon))])
    return x


def fit(examples):
    if any(x is None for _,x in examples):
        return None
    model=[]
    for i in range(len(examples[0][1])):
        groups=[[x[i] for label,x in examples if label==j] for j in (0,1)]
        if min(map(len,groups))<3:
            return None
        a,b=map(median,groups)
        floor=1 if i<9 and i%3!=2 else .5
        scale=max(floor,pstdev(groups[0]),pstdev(groups[1]))
        model.append((a,b,scale))
    return model


def predict(model,x):
    if model is None or x is None:
        return 'Uncertain'
    votes=weight=0
    for (a,b,scale),v in zip(model,x):
        w=min(2,abs(a-b)/scale)
        if w<.5:
            continue
        votes+=w*max(-1,min(1,(abs(v-a)-abs(v-b))/scale))
        weight+=w
    if weight<2 or abs(votes)<.15*weight:
        return 'Uncertain'
    return NAMES[int(votes>0)]


def plan():
    # Balance the checks and include both staying put and changing position.
    checks=[0,1]*3
    while True:
        random.SystemRandom().shuffle(checks)
        p=[1]+checks
        repeats=[a for a,b in zip(p,p[1:]) if a==b]
        if sorted(repeats)==[0,1]:
            return [0,1]*3+checks


def evaluate(blocks,labels):
    vectors=[describe([r for r in block if 4<=r[0]<8]) for block in blocks]
    model=fit(list(zip(labels[:6],vectors[:6])))
    results=[]
    for i in range(6,12):
        results.append(dict(target=NAMES[labels[i]],prediction=predict(model,vectors[i]),
                            existing=blocks[i][-1][4],samples=len(blocks[i])))
    return results


def main():
    from chair_check import Test, read, Gtk, GLib
    class Lab(Test):
        def __init__(self):
            self.reader=Reader()
            self.labels=plan()
            super().__init__()
            self.win.set_title('WiFi Vision · Chair pattern test')
            self.deadline=time.monotonic()+10
            self.next_poll=0
            GLib.timeout_add(96,self.observe)

        def observe(self):
            if self.phase==12:
                return False
            try:
                now=time.monotonic()
                if now>=self.next_poll:
                    self.sample=read()
                    self.next_poll=now+.24
                values=self.reader.sample()
                if self.phase>=0 and values:
                    elapsed=time.monotonic()-self.started
                    if 0<=elapsed<8:
                        self.rows.append([round(elapsed,4),*values,self.sample['posture']])
                return True
            except Exception as exc:
                self.interrupt(exc)
                return False

        def interrupt(self,error):
            self.phase=12
            print('Interrupted',error,flush=True)
            self.paint([('Test interrupted',24),('Check the sensor and retry.',18),('',10),('',10),('',10)])
            self.btn.set_label('Close')

        def prompt(self,left):
            i=self.phase
            if i<0:
                self.paint([('WiFi Vision · 12 silent steps',18),('GET SEATED',55),(str(left)+'s',52),('Keep your chair and feet in place.',18),('Follow each instruction until it changes.',16)])
                return
            label=self.labels[i]
            same=i==0 or label==self.labels[i-1]
            action=(('STAY SEATED','KEEP STANDING') if same else ('SIT DOWN','STAND UP'))[label]
            step='Learning' if i<6 else 'Checking'
            self.paint([(f'{step} · Step {i+1} of 12',18),(action,48),(str(left)+'s',54),
                        ('Stand still beside the chair.' if label else 'Sit in your usual position.',19),
                        ('Hold until the next instruction.' if i!=11 else 'Final step',15)])

        def tick(self):
            from gi.repository import Gdk
            if self.phase==12:
                return False
            now=time.monotonic()
            if now-self.deadline>.7 or self.win.get_window().get_state() & Gdk.WindowState.ICONIFIED:
                self.interrupt('Window hidden or delayed')
                return False
            if now>=self.deadline:
                if self.phase>=0:
                    if not self.rows:
                        self.interrupt('No samples')
                        return False
                    self.holds.append(self.rows)
                    self.rows=[]
                self.phase+=1
                if self.phase==12:
                    self.finish()
                    return False
                self.started=now
                self.deadline=now+8
                print('step',self.phase+1,flush=True)
            self.prompt(math.ceil(self.deadline-now))
            return True

        def finish(self):
            results=evaluate(self.holds,self.labels)
            out=Path(__file__).resolve().parent.parent/('chair-pattern-'+str(int(time.time()))+'.json')
            out=save_new(out,dict(link=self.reader.link,labels=self.labels,blocks=self.holds,results=results))
            print(out,results,flush=True)
            new=sum(r['prediction']==r['target'] for r in results)
            old=sum(r['existing']==r['target'] for r in results)
            unknown=sum(r['prediction']=='Uncertain' for r in results)
            self.paint([('Six independent checks · Complete',18),(f'{new}/6 correct',42),
                        (f'{unknown} uncertain · {6-unknown-new} wrong',22),
                        (f'Existing detector · {old}/6 correct',20),('Live settings unchanged',16)])
            self.btn.set_label('Close')
    app=Lab()
    Gtk.main()

if __name__=='__main__':
    main()


# Feature scales for each median, percentile spread, mean step and the two
# channel differences. Cap each contribution so a single spike cannot dominate.
SCALES=(2,3,.8,2,3,.5,2,3,.5,1,1)


def nearest_pose(examples,vector):
    def distance(ref):
        terms=(min(4,((a-b)/scale)**2) for a,b,scale in zip(vector,ref,SCALES))
        return math.sqrt(sum(terms)/len(SCALES))
    a,b=[min(distance(ref) for label,ref in examples if label==k) for k in (0,1)]
    if min(a,b)>1.2 or abs(a-b)<.1:
        return 'Uncertain'
    return NAMES[int(b<a)]


class PatternMonitor:
    """High-rate input, read only under the same lock as the main sensor."""
    def __init__(self, recording, empty_reference=None):
        from collections import deque
        self.link=recording['link']
        blocks=recording['blocks']
        labels=recording['labels']
        if len(blocks)!=12 or labels[:6]!=[0,1]*3:
            raise ValueError('Expected a full high-rate calibration')
        training=[(label,describe([r for r in b if 4<=r[0]<8]))
                        for label,b in zip(labels[:6],blocks[:6])]
        self.model=fit(training)
        if self.model is None:
            raise ValueError('Missing training samples')
        self.rows=deque(maxlen=64)
        self.hand_rows=deque(maxlen=64)
        self.examples=[]
        self.empty_level=None
        if empty_reference is not None:
            if empty_reference['link']!=self.link or len(empty_reference['blocks'])!=12:
                raise ValueError('Wrong link or incomplete empty-chair reference')
            refs=[describe(b) for b in empty_reference['blocks'][:8]]
            if None in refs:
                raise ValueError('Missing empty-chair samples')
            self.empty_level=median(median(x[:9:3]) for x in refs)
            self.occupied_levels=[median(x[:9:3]) for _,x in training]

    def add_pairs(self,original,pairs):
        # Use prompt labels only. Never learn from previous predictions.
        examples=[]
        for record,end,count in ((original,8,12),(pairs,9,8)):
            labels=record['labels']
            if (record['link']!=self.link or len(record['blocks'])!=count or len(labels)!=count
                    or labels.count(0)!=count//2 or labels.count(1)!=count//2):
                raise ValueError('Mismatched or incomplete calibration')
            for label,block in zip(labels,record['blocks']):
                vector=describe([row for row in block if end-4<=row[0]<end])
                if vector is None or not all(math.isfinite(x) for x in vector):
                    raise ValueError('Missing posture readings')
                examples.append((label,vector))
        self.examples=examples

    def screen(self,vector):
        # Compare signal levels in dB. Leave a 1 dB margin at the boundary.
        level=median(vector[:9:3])
        away=abs(level-self.empty_level)
        occupied=min(abs(level-v) for v in self.occupied_levels)
        if min(away,occupied)>4:
            return 'unfamiliar'
        if away<=occupied+1:
            return 'empty' if away<=2 else 'unfamiliar'
        return None

    def recent_level(self):
        recent=[r for r in self.rows if self.rows[-1][0]-r[0]<=1.2]
        if len(recent)>=7 and recent[-1][0]-recent[0][0]>=.9:
            return median(median(r[1:4]) for r in recent)
        return None

    def near_empty(self,level):
        return (level is not None and self.empty_level is not None
                and abs(level-self.empty_level)<=1
                and min(abs(level-v) for v in self.occupied_levels)>2)

    def feed(self,t,values):
        if self.rows and t-self.rows[-1][0]>=.65:
            self.rows.clear()
        if not self.rows:
            self.hand_rows.clear()
        self.rows.append([t,*values])
        self.hand_rows.append(self.rows[-1])
        while self.rows and t-self.rows[0][0]>=4:
            self.rows.popleft()

    def guess(self,now):
        if not self.rows or now-self.rows[-1][0]>=.65:
            return 'Uncertain','waiting'
        recent=self.recent_level()
        if self.near_empty(recent):
            return 'Uncertain','empty'
        rows=list(self.rows)
        if self.empty_level is not None:
            # Exclude sustained empty readings before a return. One noisy
            # sample cannot restart the posture window.
            run=0
            start=0
            for index,row in enumerate(rows):
                run=run+1 if self.near_empty(median(row[1:4])) else 0
                if run>=5:
                    start=index+1
            if start:
                rows=rows[start:]
                if not rows or rows[-1][0]-rows[0][0]<3.4:
                    return 'Uncertain','returning'
        vector=describe(rows)
        if vector is None:
            return 'Uncertain','waiting'
        if self.empty_level is not None:
            reason=self.screen(vector)
            if reason:
                return 'Uncertain',reason
        if all(v<.1 for v in (vector[1],vector[2],vector[4],vector[5],vector[7],vector[8])):
            return 'Uncertain','flat'
        answer=nearest_pose(self.examples,vector) if self.examples else predict(self.model,vector)
        # Do not display the older posture during a strong level shift.
        level=median(vector[:9:3])
        # Four consecutive fresh readings can clear an obsolete pose early.
        # Never select a new pose from a short burst.
        delta=[median(row[1:4])-level for row in rows[-4:]]
        if rows[-1][0]-rows[-4][0]<=.5 and (min(delta)>=4 or max(delta)<=-4):
            return 'Uncertain','changing'
        if recent is not None and abs(recent-level)>=4:
            return 'Uncertain','changing'
        if answer=='Uncertain':
            return answer,'mixed'
        return answer,'pairs' if self.examples else 'pattern'
