import json,re,subprocess,urllib.request as u
pc='http://127.0.0.1:8765'
phone=__import__('os').environ['WIFI_VIEW_URL']
get=u.build_opener(u.ProxyHandler({})).open
for path in [pc+'/',pc+'/details',phone,phone+'/room']:
 html=get(path).read().decode()
 assert html.count('id="wcBurst"')==1
 subprocess.run(['node','--check'],input='\n'.join(re.findall('<script>(.*?)</script>',html,flags=re.S)),text=True,check=True)
 print('scripts ok')
for path in (pc+'/api/room',phone+'/signal'):
 s=json.load(get(path))
 c=s['walk']['compare']
 print(s['link_match'],s['coverage'],s['ready'],c['total'],c['passage'],[x['passage'] for x in c['recent']])
 assert c['passage']['method']=='beacon-burst-v2' and not s['error']
