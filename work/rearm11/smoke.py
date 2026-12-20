import urllib.request as u,json,subprocess,sys
from pathlib import Path
def get(addr):return u.build_opener(u.ProxyHandler({})).open(addr,timeout=4).read()
pc='http://127.0.0.1:8765'
links=[pc]+sys.argv[1:]
for base in links:
 room=json.loads(get(base+('/api/room' if base==pc else '/signal')))
 assert not room['walk']['running']
 p=room['walk']['compare']['passage']
 print(p['method'],p['count'],p['ready'],p['rate'],room['walk']['compare']['total'])
 for suffix in (['/','/details'] if base==pc else ['','/room']):
  html=get(base+suffix)
  assert html.index(b'id="wcOverview"') < html.index(b'id="wcVisual"')
  assert b'id="wcRecentLog"' in html and b'wcJump' in html
  assert b'Start at router' in html and b'Outside room' in html and b'wcSound' in html
 subprocess.run(['node',Path(__file__).with_name('turn.cjs')],input=json.dumps(room).encode(),check=True)
