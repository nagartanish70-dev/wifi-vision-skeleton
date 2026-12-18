exec(open('../../work/pattern/check.py').read().split('for path in')[0])
import json,subprocess
s=json.load(get(pc+'/api/room'))
assert not s['walk']['running']
s['walk']['compare']['passage'].update(early=False,rising=False,active=False,quiet=False)
s['walk']['compare']['passage']['short']['active']=False
source=open('../../work/coverage/check.js').read().replace("'0 of 6 tested · Manual locations'","'2 of 6 tested · Manual locations'")
source=source.replace("els.spot_landing.onclick();","""b.short.active=false;ui.update(data);
assert.equal(els.wcChosenPoint.visibility,'visible');
assert.equal(els.wcChosenPoint.transform,'translate(428 120)');
assert.equal(els.wcSpotStart.textContent,'Test terrace path · 20 s');
els.wcToPC.onclick();assert.equal(els.wcChosenPoint.visibility,'hidden');
els.spot_landing.onclick();
assert.equal(els.wcChosenPoint.transform,'translate(244 310)');""")
source+="""
w.running=false; w.spot=null; b.short.active=false; b.active=b.early=b.rising=false; ui.update(data);
const turnSequence=()=>[1,2,3].map(i=>[els['wcTurn'+i].textContent,els['wcTurnLabel'+i].textContent]).sort().map(r=>r[1]).join(' ');
els.wcToRouter.onclick();assert.equal(turnSequence(),'Left Left Right');
els.wcToPC.onclick();assert.equal(turnSequence(),'Left Right Right');
for(const [k,pos] of Object.entries({router:'65 310',base:'118 310',stairs:'174 310',landing:'244 310',hall:'428 120',door:'532 178'})){
 els['spot_'+k].onclick();assert.equal(els.wcChosenPoint.transform,'translate('+pos+')');
}
console.log('Both turn orders and six manual spot markers passed');
"""
subprocess.run(['node','-e',source],input=json.dumps(s),text=True,check=True)
