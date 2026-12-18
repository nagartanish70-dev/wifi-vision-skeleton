import time
exec(open('../../work/pattern/check.py').read().split('for path in')[0])
src=open('../../work/coverage/check.js').read().split('b.ready=true;')[0]
src+="""
ui.update(data);
assert(els.wcAutoLast.textContent.includes('21:03:41'));
b.active=true;b.resumed=true;b.short.active=true;b.count=1;
c.last_resumed={stamp:'Test',after_seconds:5.57,guided:false};
ui.update(data);
assert.equal(els.wcStatus.textContent,'Activity resumed');
assert.equal(ui.activity.hit,false);
assert.match(els.wcTotal.textContent,/1 burst/);
assert.match(els.wcResumed.textContent,/5.6 s after a burst/);
b.active=false;b.resumed=false;b.short.active=false;
ui.update(data);
assert.equal(ui.activity,null);
ui.offline();assert.equal(els.wcBurst.dataset.state,'off');
console.log('Advisory, single count, history and reset passed.');
"""
for page in (phone,phone+'/room',pc+'/',pc+'/details'):
 assert 'Activity resumed' in get(page).read().decode()
for url in [pc+'/api/room',phone+'/signal']:
 for _ in range(50):
  s=json.load(get(url))
  if s['walk']['compare']['passage']['ready'] and s['coverage']=='ready':break
  time.sleep(.4)
 else:raise RuntimeError('check signal')
 assert s['link_match'] and s['ready'] and not s['error']
 print(s['walk']['compare']['passages'][0])
 subprocess.run(['node','-e',src],input=json.dumps(s),text=True,check=True)
