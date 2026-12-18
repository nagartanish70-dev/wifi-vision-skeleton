"""Local, create-only recording files. Readable independently of the live service."""
import hashlib
import json
import os
from pathlib import Path
import time
import uuid


def save_new(path, data):
    """A colliding name gets a new suffix, even for concurrent writers."""
    path=Path(path)
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    payload=data if isinstance(data,bytes) else json.dumps(data,allow_nan=False).encode()
    target=path
    while True:
        try:
            fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            break
        except FileExistsError:
            target=path.with_name(f'{path.stem}-{uuid.uuid4().hex}{path.suffix}')
    with os.fdopen(fd,'wb') as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    return target


def save_report(latest,result):
    """Keep both versions before refreshing the backwards-compatible latest view."""
    folder=latest.parent/'history'
    if latest.exists():
        old=latest.read_bytes()
        name=folder/f'chair-{hashlib.sha256(old).hexdigest()}.json'
        if not name.exists() or name.read_bytes()!=old:
            save_new(name,old)
    payload=json.dumps(result,allow_nan=False).encode()
    name=folder/f'chair-{hashlib.sha256(payload).hexdigest()}.json'
    if not name.exists() or name.read_bytes()!=payload:
        save_new(name,payload)
    tmp=save_new(latest.with_suffix('.tmp'),payload)
    tmp.replace(latest)


class History:
    def __init__(self,folder):
        self.folder=folder
        self.walk=None
        self.range=None
        self.error=None
        self.alert=None
        self.csi=None

    def capture(self,engine,room,now):
        # No periodic raw logging. Save only guided trials and grouped room alerts.
        try:
            test=room.test if room else None
            if test and not test.replayed and test.result and test is not self.walk:
                path=self.folder/f'walk-{time.time_ns()}.json'
                save_new(path,dict(link=getattr(test,'recording_link',None),
                                   samples=test.trace,result=test.state(now)))
                self.walk=test
            trial=engine.range_test
            if trial and not trial.running and trial is not self.range:
                data=trial.csv_data()
                if data:
                    save_new(self.folder/f'range-{time.time_ns()}.csv',data)
                self.range=trial
            if engine.trials and self.csi is not engine.trials[-1]:
                save_new(self.folder/f'csi-{time.time_ns()}.json',engine.trials[-1])
                self.csi=engine.trials[-1]
            if room and room.last_alert is not None and room.last_alert!=self.alert:
                event=dict(time_ns=time.time_ns(),channel=room.state(now)['channel'],
                           score=room.last_score,threshold=room.state(now)['threshold'])
                self.folder.mkdir(mode=0o700,parents=True,exist_ok=True)
                with (self.folder/'room-alerts.jsonl').open('a') as stream:
                    stream.write(json.dumps(event)+'\n')
                self.alert=room.last_alert
        except (OSError,ValueError,TypeError) as exc:
            self.error=f'History write failed: {exc}'
            print(self.error,flush=True)
