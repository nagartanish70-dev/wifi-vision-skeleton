exec(open('../../work/pattern/check.py').read().split('for path in')[0])
import json,subprocess
s=json.load(get(pc+'/api/room'))
assert not s['walk']['running']
s['walk']['compare']['passage'].update(early=False,rising=False,active=False,quiet=False)
s['walk']['compare']['passage']['short']['active']=False
source=open('../../work/coverage/check.js').read().replace("'0 of 6 tested · Manual locations'","'2 of 6 tested · Manual locations'")
source=source.replace("els.spot_landing.onclick();","""b.short.active=false;ui.update(data);
assert.equal(els.wcChosenPoint.visibility,'visible');
assert.equal(els.wcChosenPoint.transform,'translate(302 131)');
assert.equal(els.wcSpotStart.textContent,'Test terrace path · 20 s');
els.wcToPC.onclick();assert.equal(els.wcChosenPoint.visibility,'hidden');
els.spot_landing.onclick();
assert.equal(els.wcChosenPoint.transform,'translate(164 131)');""")
subprocess.run(['node','-e',source],input=json.dumps(s),text=True,check=True)
