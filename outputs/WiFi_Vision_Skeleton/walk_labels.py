"""Resolve reported destinations separately from radio measurements and guesses."""
import hashlib
import json


def direction(data):
    if data.get('label')=='pc-control':
        return None
    return 'down' if data.get('direction')=='down' or data.get('label')=='downstairs' else 'up'


def load_record(path):
    raw=path.read_bytes()
    data=json.loads(raw)
    if direction(data) is None:
        return data
    side=path.with_name('reported-'+path.name)
    if not side.is_file():
        return data
    report=json.loads(side.read_text())
    if (report.get('schema')!='walk-label-v1' or report.get('source')!=path.name or
            report.get('sha256')!=hashlib.sha256(raw).hexdigest() or
            report.get('direction') not in ('up','down')):
        raise ValueError('Invalid walk label or recording checksum')
    actual=report['direction']
    return dict(data,selected_direction=data.get('selected_direction',direction(data)),
                direction=actual,label='downstairs' if actual=='down' else 'user-timed',
                label_source='reported')


def guided(folder,link,travel):
    paths=[*folder.glob('guided-stair-*.json'),*folder.glob('guided-descent-*.json')]
    for path in sorted(paths,key=lambda p:p.stem.rsplit('-',1)[-1]):
        data=load_record(path)
        if data.get('link')==link and direction(data)==travel:
            yield data
