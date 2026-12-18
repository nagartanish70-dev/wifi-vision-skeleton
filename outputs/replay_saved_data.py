"""Read the matching local snapshot. Write new replay metrics in the working directory."""
import json,csv,sys,io,hashlib,zipfile,statistics as st,collections as co,math
from pathlib import Path
from datetime import datetime
out=Path(__file__).resolve().parent
archive=out/'WiFi-backup-20261217-012152.zip'
if hashlib.sha256(archive.read_bytes()).hexdigest()!='5e7a320abed35e91629f7d62face9422127cc9ddb5531e5ed91fe53455e4721a':
    raise ValueError('Backup checksum mismatch')
sys.path.insert(0,str(archive.resolve())+'/outputs/WiFi_Vision_Skeleton')
from room import RoomMonitor,WalkTest,Sample
from chair_lab import PatternMonitor,describe,NAMES
from hand_combined import extract,fit,classify,combine,HandTracker
from hand import train
from chair import train as train_seat
z=zipfile.ZipFile(archive)
for line in z.read('SHA256SUMS').decode().splitlines():
 h,name=line.split('  ',1)
 assert hashlib.sha256(z.read(name)).hexdigest()==h
data={}
for f in z.namelist():
 if f.endswith('.json'):data[f]=json.loads(z.read(f))
 elif f.endswith('.jsonl'):data[f]=[json.loads(t) for t in z.read(f).splitlines()]
 elif f.endswith('.csv'):data[f]=list(csv.DictReader(io.StringIO(z.read(f).decode())))
def d(name):return data['outputs/'+name+'.json']
def w(name):return data['work/'+name]
def dist(x):
 return [min(x),st.median(x),max(x)]
def summarize(a,b):
 return dict(co.Counter('correct' if x==y else 'unknown' if y in ('Uncertain','unknown') else 'wrong' for x,y in zip(a,b)))
def feed(m,row):
 t,r,a,b=row
 m.feed(Sample([r],r,'dBm','replay','local',2,instant_signal=r,average_signal=a,beacon_signal=b),t)
def walk(rows):
 m=RoomMonitor();m.test=WalkTest(0)
 for r in rows:feed(m,r)
 return m.test.state(rows[-1][0])
def continuous(rows):
 m=RoomMonitor();m.model=(0,5)
 hits=[]
 for r in rows:
    feed(m,r)
    if m.last_alert==r[0]:hits.append(round(r[0],2))
 return hits
a={}
def add(k,v):
 a[k]=v;print(k,v)
for f in ['room-trial','room-test-new-position']:
 rows=d(f)['samples']
 q=walk(rows)
 add(f,[q['stage'],q['method'],q['cutoff'],q['hits'],q['false_alerts'],q['supported_peaks'],continuous(rows)])
add('new_position_thresholds',{n:[sum(v>=n for v in q['supported_peaks'][5::2]),sum(v>=n for v in q['supported_peaks'][4::2])] for n in [3,4,5,6,7]})
add('drop_prior_fresh',[(z[1],z[2]) for z in w('fresh-trial-1797444321.jsonl')[:-1] if z[-1]])
for name in ('still','movement'):
 r=w('comparison-'+name+'.json')
 add('comparison-'+name,[len(r['polls']),r['end']-r['start'],*[dist([v[k] for v in r['polls']]) for k in ['instant_signal','average_signal','beacon_signal','motion','shift_score']]])
for f in ['accuracy.jsonl','speed.jsonl','chair-initial.jsonl','room-post.jsonl']:
 raw=w(f);rows=[]
 for x in raw:
    if not rows or x[0]-rows[-1][0]>.25:rows.append(x)
 add(f,[len(rows),dist([v[1] for v in rows]),len(continuous(rows))])
for fname in ['room-rssi-before.json','reliability-replay.json','movement-replay.json','disturbance-investigation-state.json','managed-rssi-sources.json']:
 v=w(fname);v=v['history'] if type(v)==dict else v
 add(fname,[len(v),dist([x.get('signal',x.get('instant')) for x in v])])
for f,rows in data.items():
 if f.endswith('.csv'):
    add(f,[len(rows),dict(co.Counter(v['trigger'] for v in rows)),dict(co.Counter(v['sensor'] for v in rows)),dist([float(v['signal']) for v in rows])])
    if 'timestamp_utc' in rows[0]:
        tt=[datetime.fromisoformat(v['timestamp_utc']) for v in rows]
        add('RF span',[str(tt[0]),str(tt[-1]),len(set(tt)),sum(i>j for i,j in zip(tt,tt[1:]))])
        add('RF thresholds',dict(co.Counter((v['variation_threshold']+' / '+v['shift_threshold']) for v in rows)))
        for k in ('Variation','Sustained shift','Both'):
            subset=[v for v in rows if v['trigger']==k]
            add(k,[dist([float(v[key]) for v in subset if v[key]]) for key in ('variation_peak','shift_peak')])
p=d('chair-pattern-1797447903');b=d('chair-pairs-1797449485');e=d('chair-empty-1797448233')
r=d('chair-live-1797449485')
assert b['blocks']==[[[t-start,*v] for t,v,*_ in r['rows'] if v and start<=t<start+9] for start in r['bounds']]
assert d('room-trial')==w('retest.json') and d('chair-test')==w('chair-test.json')
assert [a['samples'] for a in d('chair-training')['recordings']]==[d('chair-retest-'+str(n))['samples'] for n in (1797446398,1797447093)]
def monitor():
 m=PatternMonitor(p,e);m.add_pairs(p,b);return m
e=dict(e,blocks=[[[r[0]-4*i,*r[1:]] for r in bl] for i,bl in enumerate(e['blocks'])])
def seq(rec):
 return rec['blocks']
for label,rec in [('pattern',p),('pairs',b),('away',e)]:
 add(label+' rows',sum(map(len,seq(rec))))
for f,rec in data.items():
 if 'chair-accuracy-' in f:
    y=rec['summary']; add(f,[sum(z['target']==z['final'] for z in y),sum(z['final']=='Uncertain' for z in y),*[round(sum(z[k] for z in y),2) for k in ['correct','wrong','uncertain']]])
 if 'chair-solo-' in f:add(f,[rec['seconds'],dist([row[4] for row in rec['rows']])])
labels=p['labels']+b['labels']; blocks=seq(p)+seq(b)
def evaluate(mode):
 counts=co.Counter();times=co.Counter();answers=[]
 for i,(k,block) in enumerate(zip(labels,blocks)):
    m=monitor()
    if mode=='session':m.examples=m.examples[12:] if i<12 else m.examples[:12]
    if mode=='pair':del m.examples[i//2*2:i//2*2+2]
    if mode!='fit':m.occupied_levels=[st.median(x[:9:3]) for _,x in m.examples]
    end=8 if i<12 else 9
    for row,next_t in zip(block,[x[0] for x in block[1:]]+[end]):
        m.feed(row[0],row[1:4]);guess,reason=m.guess(row[0])
        times['correct' if guess==NAMES[k] else 'unknown' if guess=='Uncertain' else 'wrong']+=max(0,next_t-max(end-4,row[0]))
    guess=m.guess(end)[0]
    counts[NAMES[k]+' to '+guess]+=1
    answers.append(guess)
 return [dict(counts),{k:round(v,2) for k,v in times.items()},answers]
for mode in ('pair','session','fit'):add(mode,evaluate(mode))
for l in [0,1]:
 v=[x for k,x in monitor().examples if k==l]
 add(NAMES[l],[[round(k,2) for k in dist([x[j] for x in v])] for j in [0,3,6,7,9]])
add('empty_level',[describe(x)[0] for x in seq(e)])
m=monitor();unseen=sum(d('chair-empty-1797448233')['blocks'][8:],[])
for row in unseen:m.feed(row[0],row[1:4])
add('empty_final',m.guess(unseen[-1][0]))
for ds in [p,b]:
 print('medians',[(k,describe([r for r in v if r[0]>=(4 if ds==p else 5)])[0]) for k,v in zip(ds['labels'],ds['blocks'])])
add('empty_holdout',[(len(bl),describe(bl)[0]) for bl in e['blocks'][8:]])
for name in ('chair-test','chair-retest-1797446398','chair-retest-1797447093','chair-retest-1797447356','chair-latest'):
 rec=d(name)
 add(name,[f[0] for f in train_seat(rec['samples'])[1]])
 if 'predictions' in rec:add('audio_retest',[k[1] for k in rec['predictions'][17::18]])
add('still chair alerts',[(f,continuous(d(f)['samples'])) for f in ('chair-test','chair-retest-1797446398')])
rr=[d('hand-1797450138'),d('hand-1797450266')]
combined=combine(rr)
def run(rec,model,seconds):
 m=monitor();tr=HandTracker(model);calls=[];n=0
 for i,(k,block) in enumerate(zip(rec['labels'],rec['blocks'])):
    seen=[]
    for row in block:
        t=i*seconds+row[0]
        m.feed(t,row[1:4]);tr.update(m)
        if tr.state(t,dict(posture=m.guess(t)[0],ready=True))=='right':
            seen.append(round(row[0],2));n+=1
    if seen:calls.append((i,k,min(seen),max(seen)))
 return calls,n
for i,rec in enumerate(rr):
 model=dict(fit(extract(rr[1-i])),passed=True)
 add('hand'+str(i),[sum(map(len,rec['blocks'])),train(rec)['predictions'],dict(co.Counter(k+' '+classify(model,x) for k,x in extract(rec))),run(rec,model,[6,3][i]),run(rec,combined,[6,3][i])])
for rec,t in [(p,8),(b,9),(dict(e,labels=['away']*12),4)]:add('hand_in_'+str(t),run(rec,combined,t))
# Does empty-chair rejection also suppress a prompted person?
for rec,t in [(p,8),(b,9),(dict(e,labels=['away']*12),4),*zip(rr,[6,3])]:
 m=monitor();c=co.Counter()
 for i,block in enumerate(rec['blocks']):
    for row in block:
        x=i*t+row[0];m.feed(x,row[1:4]);c[m.guess(x)[1]]+=1
 add('signals_'+str(t),dict(c))
def timeline(ds,end):
 m=monitor()
 records=[]
 for i,bl in enumerate(ds['blocks']):
    for row in bl:
        t=row[0]+i*end;m.feed(t,row[1:4])
        if row[0]>=end-2 and row==bl[-1]:
            records.append(m.guess(t)[0])
 return records
for i,(rec,seconds) in enumerate(zip(rr,[6,3])):
 observed=timeline(rec,seconds)
 add('seated_hand_session'+str(i),dict(co.Counter(observed)))
 add('seated_hand_actions'+str(i),dict(co.Counter(k+' '+v for k,v in zip(rec['labels'],observed))))
from math import sqrt
from chair_lab import SCALES
def transfer(indices):
 counts=co.Counter()
 for i,(k,block) in enumerate(zip(labels,blocks)):
    m=monitor()
    tr=m.examples[12:] if i<12 else m.examples[:12]
    v=m.examples[i][1]
    def distance(x):
        return sqrt(st.mean(min(4,((v[j]-x[j])/SCALES[j])**2) for j in indices))
    da,db=[min(distance(x) for l,x in tr if l==target) for target in (0,1)]
    g=2 if abs(da-db)<.1 or min(da,db)>1.2 else int(db<da)
    counts['correct' if g==k else 'uncertain' if g==2 else 'wrong']+=1
 return dict(counts)
for k,idx in [('levels',[0,3,6]),('variation',[1,2,4,5,7,8,9,10]),('full',range(11))]:
 add('features_'+k,transfer(idx))
for i,record in enumerate((p,b)):
 add('per_session'+str(i),{name:[st.median([x[j] for label,x in monitor().examples[(12 if i else 0):(20 if i else 12)] if label==k]) for j in [0,3,6,7]] for k,name in enumerate(NAMES)})
for f in ['room-trial','room-test-new-position']:
 rows=d(f)['samples']
 m=RoomMonitor();m.model=(0,5);events=[]
 for r0 in rows:
    feed(m,r0)
    if m.last_alert==r0[0]:events.append((round(r0[0],2),'prep' if r0[0]<8 else 'walk' if ((r0[0]-8)//9)%2 else 'still'))
 add(f+'_event',events)
for s in (0,1):
 rows=[x for x in rr[s]['blocks']]
 add('hand_gap'+str(s),max(t[0]-r[0] for b0 in rows for r,t in zip(b0,b0[1:])))
add('replay_excluded',len(data['outputs/WiFi_Vision_Skeleton/wifi-disturbances-replay.csv']))
add('links',len(set(rec['link'] for rec in data.values() if isinstance(rec,dict) and 'link' in rec)))
add('chair_replay_check',d('chair-latest')['answers']==[o['final'] for o in d('chair-accuracy-1797449485')['summary']])
trials=monitor().examples
simple=[]
for index in range(11):
 predicted=[]
 for train_set,target in [(trials[12:],trials[:12]),(trials[:12],trials[12:])]:
    centers=[st.median([v[index] for l,v in train_set if l==c]) for c in (0,1)]
    for l,v in target:
        u,o=[abs(v[index]-c) for c in centers]
        predicted.append('Uncertain' if abs(u-o)<1e-8 else NAMES[int(o<u)])
 simple.append((index,summarize([NAMES[l] for l in labels],predicted)))
add('exploratory',simple)
for f in ('chair-test','chair-retest-1797446398','chair-retest-1797447093','chair-retest-1797447356','chair-latest'):
 rec=d(f)
 peaks=[]
 for j in range(8):
    vals=[r[3] for r in rec['samples'] if 9*j+4<=r[0]<9*j+9]
    peaks.append(max(vals)-min(vals))
 add('beacon_range_'+f,peaks)
for label,rec,end in [('pattern',p,8),('pairs',b,9),('hold',rr[0],6),('paired',rr[1],3)]:
 add('windows_'+label,[[lab,*[round(x,2) for x in describe([v for v in bl if v[0]>=end-4])]] if end>=4 else [lab] for lab,bl in zip(rec['labels'],rec['blocks'])])

with Path('audit-metrics.json').open('x') as file:
 json.dump(a,file,indent=2)
