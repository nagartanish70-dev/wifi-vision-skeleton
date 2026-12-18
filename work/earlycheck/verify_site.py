import time
exec(open('../../work/pattern/check.py').read().split('for path in')[0])
src=open('../../work/coverage/check.js').read().split('b.ready=true;')[0]
src+="""
ui.update(data);
assert.match(els.turnEvents.textContent,/First short signal .*11.0 s .*near tap 3/);
assert.match(els.turnEvents.textContent,/Gradual rise .*21.7 s/);
assert.match(els.wcGradualTotal.textContent,/outside tests/);
console.log(els.turnEvents.textContent,els.wcGradualTotal.textContent);
c.gradual_log=[{stamp:'test',rates:[0,18,43],guided:false}];
c.free_seconds=122;c.free_count=1;
ui.update(data);
assert.match(els.wcGradualTotal.textContent,/1 in 2m 2s/);
assert.match(els.wcGradualList.textContent,/0% → 18% → 43% · Outside tests/);
w.running=true;w.phase='walk';w.elapsed=1;b.short.active=true;
b.early=b.active=b.rising=b.gradual=false;c.first_short=null;
ui.update(data);assert.equal(ui.activity,null);
c.first_short=4;w.elapsed=4;ui.update(data);assert(ui.activity.quick);
"""
for page in [phone,phone+'/room',pc+'/',pc+'/details']:
 assert 'Gradual rises outside tests' in get(page).read().decode()
for url in [pc+'/api/room',phone+'/signal']:
 for _ in range(40):
  s=json.load(get(url))
  if s['walk']['compare']['passage']['ready'] and s['walk']['compare']['free_seconds']>0 and s['coverage']=='ready':break
  time.sleep(.4)
 else:raise RuntimeError('check signal')
 assert s['link_match'] and s['ready'] and not s['error']
 subprocess.run(['node','-e',src],input=json.dumps(s),text=True,check=True)
