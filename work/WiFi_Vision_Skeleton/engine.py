"""Local RF features and a deliberately conservative, session-validated classifier."""
from collections import Counter, deque
from dataclasses import dataclass
import math
import statistics as st
from radio import Sample, quantile

LABELS = ('empty', 'still', 'walking', 'jumping', 'running', 'sitting', 'stairs')
WINDOW = 3.0
MIN_TRIALS = 3


def features(rows):
    """Time-window summaries; rows contain time, inter-poll delta, packet deltas."""
    if len(rows) < 10 or rows[-1][0]-rows[0][0] < 2.4:
        return None
    if max(b[0]-a[0] for a,b in zip(rows,rows[1:])) > .6:
        return None
    packet = [v for r in rows for v in r[2]]
    if len(packet) < 30:
        return None
    x = [r[1] for r in rows]
    p = [st.median(r[2]) if r[2] else 0 for r in rows]
    burst_cut=max(.4, 2*st.median(packet))
    return [st.mean(x), st.pstdev(x), quantile(x,.9), max(x),
            st.mean(packet), st.pstdev(packet), quantile(packet,.9),
            quantile(packet,.5), quantile(packet,.99),
            st.pstdev(p), st.mean(abs(a-b) for a,b in zip(p,p[1:])),
            st.mean(v > burst_cut for v in packet)]


class Model:
    """Standardized nearest-neighbor classifier, fitted only to supplied trials."""
    def __init__(self, trials):
        points = [(t['label'], f) for t in trials for f in t['features']]
        cols = list(zip(*(f for _,f in points)))
        self.mean = [st.mean(c) for c in cols]
        self.scale = [max(st.pstdev(c), .03) for c in cols]
        self.points = [(lab,self.norm(f)) for lab,f in points]
        self.labels = sorted({lab for lab,_ in points})
        # Establish rough novelty bound on distances between separate trials.
        gaps=[]
        for i,t in enumerate(trials):
            same=[self.norm(f) for j,u in enumerate(trials) if i!=j and u['label']==t['label'] for f in u['features']]
            if same:
                for f in t['features']:
                    gaps.append(min(self.distance(self.norm(f),v) for v in same))
        self.radius = max(.5, 1.5*quantile(gaps,.9)) if gaps else 1.0

    def norm(self,f):
        return [(v-m)/s for v,m,s in zip(f,self.mean,self.scale)]

    @staticmethod
    def distance(a,b):
        return math.sqrt(sum((x-y)**2 for x,y in zip(a,b))/len(a))

    def predict(self,f):
        v=self.norm(f)
        # Use up to 3 closest examples per class; balanced despite unequal trials.
        d={lab: [] for lab in self.labels}
        for lab,point in self.points:
            d[lab].append(self.distance(v,point))
        ranks=sorted((st.mean(sorted(vals)[:3]),lab) for lab,vals in d.items())
        best,lab=ranks[0]
        second=ranks[1][0] if len(ranks)>1 else float('inf')
        margin=1-best/max(second,1e-9)
        if best>self.radius or margin<.20:
            return 'unknown', round(max(0,margin),2)
        return lab, round(margin,2)


def train(trials):
    counts=Counter(t['label'] for t in trials)
    if 'empty' not in counts or not any(l not in ('empty','still') for l in counts):
        raise ValueError('Record empty room plus at least one movement class.')
    if min(counts.values())<MIN_TRIALS:
        raise ValueError('Record at least 3 separate trials for every selected class.')
    hits=Counter(); total=Counter(); confusion={l:Counter() for l in counts}
    for i,t in enumerate(trials):
        m=Model(trials[:i]+trials[i+1:])
        for f in t['features']:
            pred,_=m.predict(f)
            total[t['label']]+=1; hits[t['label']]+=pred==t['label']
            confusion[t['label']][pred]+=1
    recall={k:round(hits[k]/total[k],3) for k in counts}
    balanced=round(st.mean(recall.values()),3)
    ok=balanced>=.65 and min(recall.values())>=.5
    report={'balanced_accuracy':balanced,'recall':recall,'confusion':{k:dict(v) for k,v in confusion.items()},'passed':ok,'trials':dict(counts)}
    return (Model(trials) if ok else None),report


class Engine:
    def __init__(self, mode, delay=5, duration=20):
        self.mode=mode; self.delay=delay; self.duration=duration
        self.key=None; self.previous=None; self.last_t=None; self.sample=None
        self.error=None; self.threshold=None; self.cal_start=None; self.baseline=[]
        self.history=deque(maxlen=240); self.rows=deque(maxlen=500); self.recent=deque(maxlen=5)
        self.hold_until=0; self.score=None; self.activity='unknown'; self.margin=None
        self.trials=[]; self.recording=None; self.model=None; self.report=None
        self.message='Calibrate the quiet link to begin.'; self.last_prediction=-1e9
        self.votes=deque(maxlen=3); self.last_feature=None

    def calibrate(self,now):
        if not self.sample or self.error: raise ValueError('Wait for usable radio data.')
        self.threshold=None; self.cal_start=now+self.delay; self.baseline=[]
        self.rows.clear(); self.recent.clear(); self.votes.clear(); self.hold_until=0; self.last_feature=None
        self.previous=None; self.recording=None; self.trials=[]; self.model=None; self.report=None
        self.activity='unknown'; self.margin=None; self.message='Keep the sensing area quiet.'

    def lost(self,reason):
        self.error=reason; self.sample=None; self.previous=None; self.rows.clear(); self.recent.clear()
        self.hold_until=0; self.activity='unknown'; self.margin=None; self.votes.clear(); self.score=None; self.last_feature=None
        self.message='Signal lost; calibration and training cleared. Recalibrate when readings return.'
        self.recording=None
        if self.cal_start is not None:
            self.cal_start=None; self.baseline=[]; self.threshold=None
        # Recalibrate after a data discontinuity; old features may no longer apply.
        self.threshold=None; self.model=None; self.report=None; self.trials=[]

    def start_trial(self,label,now):
        if self.mode!='csi': raise ValueError('Activity training requires live CSI; RSSI only detects disturbances.')
        if label not in LABELS: raise ValueError('Unknown activity.')
        if self.threshold is None or self.error: raise ValueError('Calibrate first.')
        if self.recording: raise ValueError('A trial is already running.')
        if len(self.trials)>=42: raise ValueError('Trial limit reached. Reset training to start over.')
        self.recording={'label':label,'start':now+5,'end':now+20,'next':now+8,'features':[]}
        self.model=None; self.report=None; self.message='Prepare for the labelled trial.'
        self.votes.clear(); self.activity='unknown'

    def reset(self):
        self.recording=None; self.trials=[]; self.model=None; self.report=None; self.activity='unknown'; self.votes.clear(); self.margin=None
        self.message='Training cleared.'

    def fit(self):
        if self.recording: raise ValueError('Finish the current trial first.')
        self.model,self.report=train(self.trials); self.votes.clear(); self.activity='unknown'; self.margin=None
        self.message='Experimental model ready.' if self.model else 'Validation failed. Collect better independent trials.'

    def feed(self,s,now):
        if self.key is not None and self.key!=s.key:
            self.lost('Radio link or frame format changed. Recalibrate.'); self.message='Link changed. Recalibrate.'
        if self.last_t is not None and now-self.last_t>max(2.0, self.duration/10):
            self.lost('Sample gap. Recalibrate.'); self.message='Signal gap. Recalibrate.'
        self.key=s.key; self.error=None; self.sample=s; self.last_t=now
        delta=None
        if self.previous is not None and len(self.previous)==len(s.vector):
            delta=st.median(abs(a-b) for a,b in zip(self.previous,s.vector))
        self.previous=list(s.vector); self.score=delta
        if delta is not None:
            # Packet-level energy retains information that batch medians discard.
            energy=max(delta,quantile(s.packet_changes,.75)) if s.packet_changes else delta
            self.score=energy; self.rows.append((now,delta,s.packet_changes))
            self.history.append({'t':round(now,3),'signal':round(s.signal,3),'motion':round(energy,3)})
        if self.cal_start is not None:
            if now>=self.cal_start+1 and self.score is not None: self.baseline.append(self.score)
            if now>=self.cal_start+self.duration:
                if len(self.baseline)>=12:
                    self.threshold=max(s.floor,1.6*quantile(self.baseline,.95)+.2*s.floor)
                    self.message='Calibration complete. Test with known movement.'
                else: self.message='Too few readings. Try again with a stable link.'
                self.cal_start=None; self.rows.clear(); self.recent.clear()
            return
        if self.threshold is None: return
        if self.score is not None:
            self.recent.append(self.score>self.threshold)
            if len(self.recent)>=3 and sum(self.recent)>=3:
                self.hold_until=now+2.5
        rows=[r for r in self.rows if r[0]>=now-WINDOW]
        f=features(rows) if self.mode=='csi' else None
        self.last_feature=f
        if self.recording:
            r=self.recording
            if now>=r['next'] and now<=r['end']:
                if f is not None and rows[0][0]>=r['start']:
                    r['features'].append(f)
                r['next']=now+WINDOW
            if now>=r['end']:
                if len(r['features'])>=3:
                    self.trials.append({'label':r['label'],'features':r['features']})
                    self.message='Trial saved in memory. Repeat independently.'
                else: self.message='Trial discarded: insufficient fresh CSI samples.'
                self.recording=None
            return
        if self.model and now-self.last_prediction>=.6:
            self.last_prediction=now
            pred,margin=self.model.predict(f) if f is not None else ('unknown',0)
            self.votes.append(pred)
            self.activity=pred if len(self.votes)==3 and all(x==pred for x in self.votes) else 'unknown'
            self.margin=margin if self.activity!='unknown' else None

    def state(self,now):
        age=None if self.last_t is None else max(0,now-self.last_t)
        ready=self.sample is not None and not self.error and age is not None and age<2
        active=ready and self.threshold is not None and now<self.hold_until
        prediction=self.activity if ready and self.model and not self.recording else 'unknown'
        # Never turn an empty-room result into a detected human or assert absence.
        pose=prediction if prediction not in ('empty','unknown') else 'motion' if active else 'none'
        status='RF activity' if active else 'No RF activity detected'
        if not ready: status='No fresh radio data'; pose='none'
        elif self.cal_start is not None: status='Preparing calibration' if now<self.cal_start else 'Calibrating'; pose='none'
        elif self.threshold is None: status='Calibration required'; pose='none'
        elif self.recording: status='Recording labelled trial'; pose='none'
        elif prediction not in ('unknown','empty'): status='Estimated activity'
        cal=None if self.cal_start is None else max(0,math.ceil((self.cal_start if now<self.cal_start else self.cal_start+self.duration)-now))
        r=self.recording
        rec=None if r is None else {'label':r['label'],'phase':'prepare' if now<r['start'] else 'record','remaining':max(0,math.ceil((r['start'] if now<r['start'] else r['end'])-now))}
        return {'mode':self.mode,'status':status,'pose':pose,'prediction':prediction,'margin':self.margin if prediction!='unknown' else None,'signal':self.sample.signal if ready else None,'unit':self.sample.unit if ready else '', 'detail':self.sample.detail if ready else 'Waiting for sensor','motion':self.score if ready else None,'threshold':self.threshold,'age':age,'calibration':cal,'error':self.error,'message':self.message,'history':list(self.history),'vector':self.sample.vector if ready and self.mode=='csi' else [],'recording':rec,'counts':dict(Counter(t['label'] for t in self.trials)),'model':self.model is not None,'report':self.report,'feature_ready':self.last_feature is not None and ready,'can_calibrate':ready,'packet_count':self.sample.frames if ready else 0}
