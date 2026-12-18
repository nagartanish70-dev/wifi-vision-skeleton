exec(open('../../work/pattern/check.py').read().split('for path in')[0])
for path in (pc+'/',pc+'/details',phone,phone+'/room'):
 html=get(path).read().decode()
 assert 'wcSteps' in html and 'No arrow' not in html
 subprocess.run(['node','--check'],input='\n'.join(re.findall('<script>(.*?)</script>',html,flags=re.S)),text=True,check=True)
for path in (pc+'/api/room',phone+'/signal'):
 s=json.load(get(path)); c=s['walk']['compare']
 print(s['ready'],s['coverage'],c['passage']['ready'],c['total'],c['passages'][:2])
 assert 'early' in c['passage'] and s['link_match'] and s['ready'] and not s['error']
