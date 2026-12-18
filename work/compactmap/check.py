import sys,json,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here.parent/'pattern/check.py').read_text().split('for path in')[0])
s=json.load(get(pc+'/api/room'))
assert not s['walk']['running']
if 'entry' not in s['walk']['coverage']['points']:
 sys.path.insert(0,'.')
 from short_motion import Coverage
 data=here.parent.parent/'outputs/history'
 reference=json.loads(next(data.glob('spot-check-*.json')).read_text())
 s['walk']['coverage']=Coverage(data,reference['link']).state()
points=s['walk']['coverage']['points']
print('Spots',list(points),'archived',s['walk']['coverage']['legacy'])
s['walk']['compare']['passage'].update(early=False,rising=False,active=False,quiet=False)
s['walk']['compare']['passage']['short']['active']=False
source=(here.parent/'coverage/check.js').read_text().split("assert.equal(els.wcProgress")[0]
source+="""
assert.equal(els.wcProgress.textContent,Object.values(w.coverage.points).filter(x=>x.attempts).length+' of 8 tested · Manual locations');
assert.match(els.wcLegacy.textContent,/Landing/);
assert.equal(els.wcPins.visibility,'hidden');els.wcCoverage.open=true;els.wcCoverage.ontoggle();assert.equal(els.pin_hall.dataset.selected,'true');
b.short.active=false;ui.update(data);
els.wcToRouter.onclick();assert.equal(els.wcTurn4.textContent,'4');assert.equal(els.wcPins.visibility,'hidden');
els.wcToPC.onclick();assert.equal(els.wcTurn4.textContent,'1');assert.equal(els.wcPins.visibility,'hidden');
els.spot_door.onclick();assert.equal(els.wcPins.visibility,'visible');
let scrolls=[],calls=[];
els.walkPanel.scrollIntoView=()=>scrolls.push('cue');
els.wcCoverage.scrollIntoView=()=>scrolls.push('results');
global.fetch=async (url,opt)=>{
 let body=JSON.parse(opt.body);calls.push(body.kind);
 return {ok:true,json:async()=>({...w,running:true,spot:body.kind.slice(5),phase:'spot-still',seconds:8})};
};
(async()=>{
const order=['door','hall','entry','rail','plants','flat','base','router'];
for(const [i,key] of order.entries()){
 assert.equal(els['pin_'+key].dataset.selected,'true');
 assert.equal(els.spotGuide.textContent[0],String.fromCharCode(65+i));
 assert.equal(els.wcSpotNext.hidden,key==='router');
 assert.equal(calls.length,i);
 assert.equal(els.wcSpotStart.disabled,false);
 await els.wcSpotStart.onclick();
 assert.equal(calls.at(-1),'spot-'+key);
 assert.equal(scrolls.at(-1),'cue');
 const prev=els.walkHead.textContent;els.pin_router.onclick();assert.equal(els.walkHead.textContent,prev);
 for(const [phase,msg] of [['spot-still','Stay still'],['spot-move','Move here'],['spot-finish','Stop and hold still']]){
  ui.update({...data,walk:{...w,spot:key,running:true,phase,seconds:3}});
  assert.equal(els.walkCue.textContent,msg+' · 3 s');assert(els.atPC.hidden);assert(els.wcCoverage.hidden);
 }
 ui.update(data);assert.equal(scrolls.at(-1),'results');
 els.wcSpotNext.onclick();
}
els.spot_flat.onclick();assert.equal(els.wcSpotStart.textContent,'Test flat stretch · 20 s');
assert.equal(calls.length,8);
els.wcCoverage.open=false;els.wcCoverage.ontoggle();assert.equal(els.wcPins.visibility,'hidden');ui.offline();assert.equal(els.wcSpotStart.disabled,true);
console.log('All eight selections, simulated starts, countdowns, scrolling, Next and offline state passed');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
subprocess.run(['node','-e',source],input=json.dumps(s),text=True,check=True)
