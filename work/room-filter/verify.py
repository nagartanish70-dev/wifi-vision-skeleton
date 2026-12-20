import urllib.request as u,subprocess as sp,json,re,sys
from pathlib import Path
pc='http://127.0.0.1:8765'
def get(url):return u.build_opener(u.ProxyHandler({})).open(url,timeout=4).read()
room=json.loads(get(pc+'/api/room'))
w=room['walk']
b=w['compare']['passage']
print('Ready, connected, running walk, logged bursts, short changes, historical tests',room['ready'],room['link_match'],w['running'],b['count'],b['short']['count'],w['compare']['total'],flush=True)
sp.run(['node',Path(__file__).with_name('check.cjs')],input=json.dumps(room).encode(),check=True)
for url in [pc+'/',pc+'/details']+([sys.argv[1],sys.argv[1]+'/room'] if len(sys.argv)>1 else []):
 html=get(url).decode()
 assert 'stairUI.burstActive' in html and 'stairUI.activity' not in html
 scripts=re.findall(r'<script>(.*?)</script>',html,re.S)
 assert len(scripts)>=2
 for code in scripts:sp.run(['node','--check'],input=code.encode(),check=True)
 print('verified page',len(html),len(scripts))
