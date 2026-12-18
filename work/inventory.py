import json,zipfile,csv,hashlib,io
from pathlib import Path
z=zipfile.ZipFile('outputs/WiFi-backup-20261217-012152.zip')
def notes(name):
 if name.startswith("chair-accuracy"):return 'Historical prompts','Score trace • same session as matching timestamped retest or live file'
 if name.startswith("chair-solo"):return 'Single posture','Dashboard predictions and five-second signal medians only'
 if name.startswith('chair-retest'):return 'Chair retest','Guided posture data • older sampling rate'
 if name.startswith('hand-'):return 'Seated hands','Rest, left and right prompts • original training split stored'
 if name.startswith('chair-empty'):return 'Empty path','48 seconds • first 32 reference, final 16 reserved'
 if name.startswith('chair-live'):return 'Chair source','High-rate stream for 1797449485 • includes prompt boundaries'
 if name.startswith('chair-pairs'):return 'Derived posture','Eight holds extracted from chair-live • same readings'
 if name.startswith('chair-pattern'):return 'Chair source','Twelve high-rate holds • original first six training, current all twelve'
 if name.startswith('before-') or name.startswith('pre-delay') or name.startswith('room-before'):return 'Snapshot','Room state or cached walk result • exclude as new trial'
 if name.startswith('comparison'):return 'Short comparison','Repeated polls • unverified motion labels'
 if name.startswith('moved-router'):return 'Walking','Earlier moved-router summary • overlap'
 if name.startswith('fresh-trial'):return 'Walking','Fresh check of old drop profile • includes final summary'
 return {
 'room-test-new-position.json':('Walking','Active room calibration • new position'),
 'room-trial.json':('Walking','Earlier position • reconstructed from room-retest'),
 'room-live.jsonl':('Walking','Stopped early • exclude from estimates'),
 'room-retest.jsonl':('Walking','Poll source • same run as room-trial'),
 'room-post.jsonl':('Unlabelled','After walking • repeated polls'),
 'retest.json':('Derived walking','Same samples as room-trial'),
 'chair-latest.json':('Chair summary','Last five seconds and timeline • same session as 1797449485'),
 'chair-training.json':('Derived posture','Two retests already present individually • do not recount'),
 'chair-test.json':('Seated and standing','Original 72-second session • mirrored in work and outputs'),
 'wifi-disturbances.csv':('Live RF log','Threshold events • no reliable activity labels'),
 'wifi-disturbances-replay.csv':('Offline RF replay','Exclude from live counts'),
 'visual-input.json':('UI snapshot','Dashboard fixture • no additional labels'),
 'before.txt':('Offline replay','Simulated joins • exclude from accuracy estimates'),
 'disturbance-investigation-state.json':('RF snapshot','Rolling sensor history • no verified positions'),
 'live-movement-baseline.json':('RF snapshot','Short summary • also embedded in movement-replay'),
 }.get(name,('Unlabelled','Signal or replay history • no independent prompt labels'))
with open('outputs/Recording-inventory.csv','x',newline='') as o:
 w=csv.writer(o);w.writerow(['Path inside backup','Category','Records','Unit','Use and overlap','Bytes','SHA256'])
 for path in z.namelist():
    if not path.endswith(('.json','.csv','.jsonl','.txt')):continue
    raw=z.read(path)
    if path.endswith('.json'):
        r=json.loads(raw)
        if type(r)==list:n,unit=len(r),'entries'
        else:
            n,unit=1,'summary'
            for k in ('blocks','holds','recordings','samples','rows','history','polls','peaks'):
                if k in r:
                    n,unit=len(r[k]),k
                    if k in ('blocks','holds'):n,unit=sum(map(len,r[k])),'rows across '+str(n)+' '+k
                    break
    else:n,unit=len(raw.splitlines())-int(path.endswith('.csv')),'rows'
    group,note=notes(Path(path).name)
    w.writerow([path,group,n,unit,note,len(raw),hashlib.sha256(raw).hexdigest()])
