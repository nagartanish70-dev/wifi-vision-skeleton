import hashlib
from pathlib import Path
paths=Path(__file__).with_name('history.sha256').read_text().splitlines()
for line in paths:
 expected,f=line.split('  ',1)
 data=Path(f).read_bytes()
 if f.endswith('room-alerts.jsonl'):
  h=hashlib.sha256()
  for n,entry in enumerate(data.splitlines(True),1):
   h.update(entry)
   if h.hexdigest()==expected:
    print('Original room log intact through line',n)
    break
  else:raise ValueError('Original log changed')
 else: assert hashlib.sha256(data).hexdigest()==expected,f
print(len(paths)-1,'history files identical')
