from pathlib import Path
import hashlib,zipfile,datetime,os
os.umask(0o077)
out=Path('outputs')
archive=out/('WiFi-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.zip')
original=Path('/home/USER/Downloads/Telegram Desktop/WiFi_Vision_Skeleton.zip')
paths=[p for p in out.rglob('*') if p.is_file() and p.suffix!='.zip' and '__pycache__' not in p.parts]
paths.extend(p for p in Path('work').rglob('*') if p.suffix in ('.json','.jsonl','.csv','.txt'))
paths.append(original)
def digest(data):return hashlib.sha256(data).hexdigest()
manifest={}
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
 for p in sorted(paths):
    assert not p.is_symlink()
    name=str(p) if p!=original else 'original/'+p.name
    data=p.read_bytes()
    z.writestr(name,data)
    manifest[name]=digest(data)
 z.writestr('SHA256SUMS',''.join(f'{h}  {n}\n' for n,h in manifest.items()))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,h in manifest.items():assert digest(z.read(name))==h
with archive.with_suffix('.sha256').open('x') as f:f.write(f'{digest(archive.read_bytes())}  {archive.name}\n')
archive.chmod(0o400)
print(archive,len(manifest),archive.stat().st_size)
