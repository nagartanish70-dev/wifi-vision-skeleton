from study import *
import subprocess,tempfile,os,io,csv
os.umask(0o077)
p=out/'Staircase-replay-kit.zip'
items={}
def put(k,v):items[k]=v if isinstance(v,bytes) else v.encode()
for name in ['Staircase-investigation.html','Staircase-partial-driver.csv','Stair-walks-3.zip']:
 put('outputs/'+name,(out/name).read_bytes())
for n in ['route_match.py','chair.py']:put('outputs/WiFi_Vision_Skeleton/'+n,(app/n).read_bytes())
for f in paths+sorted((out/'history').glob('unlabelled*.json')):
 put('outputs/history/'+f.name,f.read_bytes())
for f in (out/'history').glob('walk-followup*.json'):
 put('outputs/history/'+f.name,json.dumps(dict(driver_history=read(f)['driver_history'])))
put('work/stairs-review/current.json',json.dumps(dict(history=read(root.parent/'stairs-review/current.json')['history'])))
a=read(root/'first.json')
put('work/stair-audit/first.json',json.dumps(dict(t=a['t'],state={k:a['state'][k] for k in ['age','history']})))
for pattern in ('counters-*.json','ambient-*.json','study.py','publish.py'):
 for f in root.glob(pattern):put('work/stair-audit/'+f.name,f.read_bytes())
put('README.txt','''Staircase investigation | 17 December 2026 | local times IST
Open outputs/Staircase-investigation.html in a browser to read the report.
The CSV contains the partial driver history. There is no synchronized fourth beacon trace.

Reproduce with standard-library Python 3.11+ from the extracted directory
  cd work/stair-audit
  python3 -B study.py
  python3 -B publish.py
The second command regenerates the report and CSV in the extracted outputs directory.
Neither script contacts the network or changes the running app.

Guide to the files
  outputs/history/stairs-*    Three original complete guided walks, unchanged
  outputs/Stair-walks-3.zip   Backup checked by study.py
  outputs/history/unlabelled* Two previous comparison traces
  work/stair-audit/ambient*   Five successive one-minute unguided samples
  work/stair-audit/counters*  Three one-minute station checks, partly overlapping ambient
  work/stair-audit/first.json Driver series only with snapshot time and age
  work/stairs-review/current.json and walk-followup* contain earlier driver series for context
  outputs/WiFi_Vision_Skeleton contains only the replay dependencies

Times in rows are elapsed seconds. Instant, driver-average and beacon-average signal fields are dBm.
Counter files append rx packets, beacon rx, tx packets and beacon loss counters in that order.
The link identifier is a hash. This private archive contains timing and local radio readings.
The report includes editorial findings specific to this evidence. Use it with these files only.
''')
with tempfile.TemporaryDirectory(dir=root) as td:
 target=Path(td)
 for k,v in items.items():
  f=target/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(v)
 where=target/'work/stair-audit'
 results=subprocess.check_output([sys.executable,'-B','study.py'],cwd=where)
 put('study-results.txt',results)
 subprocess.run([sys.executable,'-B','publish.py'],cwd=where,check=True)
 for k in ['outputs/Staircase-investigation.html','outputs/Staircase-partial-driver.csv']:
  assert (target/k).read_bytes()==items[k]
put('checksums.sha256',''.join(f'{hashlib.sha256(v).hexdigest()}  {k}\n' for k,v in items.items()))
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for k,v in items.items():z.writestr(k,v)
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 print('replayed and regenerated, archive verified',len(z.namelist()),p.stat().st_size)
d=(out/'Staircase-investigation.html').read_text()
assert d.count('<svg ')==5 and d.count('<table>')==3
subprocess.run(['node','--check'],input=d.split('<script>')[1].split('</script>')[0],text=True,check=True)
assert len(list(csv.reader(io.StringIO((out/'Staircase-partial-driver.csv').read_text()))))==241
