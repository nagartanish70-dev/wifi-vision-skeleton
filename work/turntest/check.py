from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'pattern/check.py').read_text().split('for path in')[0])
src=(Path(__file__).resolve().parents[1]/'coverage/check.js').read_text().split('b.ready=true;')[0]
src+="""
ui.update(data);
assert.equal(els.turnStart.disabled,false);
assert.equal(els.turnRun.hidden,true);
let walk={...w,running:true,id:'fixture',direction:'down',turn_times:[],phase:'still',seconds:15};
const refresh=()=>ui.update({...data,walk:{...walk}});
let calls=[];
global.fetch=async (url,opt)=>{
 const body=JSON.parse(opt.body);calls.push(body);
 if(url.endsWith('/start'))assert.equal(body.kind,'turns');
 else if(url.endsWith('/mark')){
  assert.equal(body.turn,walk.turn_times.length+2);
  assert.equal(body.id,walk.id);
  walk={...walk,turn_times:[...walk.turn_times,body.skip?null:body.turn*2]};
 }else{
  assert.equal(body.arrival,'router');
  walk={...w,turn_report:{stamp:'fixture',arrived:true,marks:[0,4,null,8,20],baseline:{rate:0},legs:[{seconds:4,rate:20},null,null,{seconds:12,rate:29}],rise:7,burst:16,gaps:0}};
 }
 return {ok:true,json:async()=>({...walk})};
};
(async()=>{
 await els.turnStart.onclick();
 assert.equal(els.turnRun.hidden,false);
 assert.equal(els.turnActions.hidden,true);
 assert.match(els.turnCue.textContent,/Stay still at 1/);
 walk.phase='walk';walk.seconds=1;refresh();
 assert.equal(els.turnMark.textContent,'Mark 2');
 await els.turnMark.onclick();
 assert.equal(els.turnMark.textContent,'Mark 3');
 ui.offline();assert(els.turnMark.disabled);refresh();
 assert(!els.turnMark.disabled);assert.equal(els.turnMark.textContent,'Mark 3');
 await els.turnSkip.onclick();
 assert.equal(els.turnMark.textContent,'Mark 4');
 assert.match(els.turnTrack.textContent,/Skipped/);
 await els.turnMark.onclick();
 assert.equal(els.turnActions.style.visibility,'hidden');
 assert.equal(els.turnSave.hidden,false);
 await els.turnSave.onclick();
 assert.equal(els.turnReport.hidden,false);
 assert.match(els.turnEvents.textContent,/Burst 16.0 s .4 → Router./);
 assert.equal(els.turnRun.hidden,true);
 assert.equal(calls.length,5);
 console.log('Simulated turn walk, skipped mark, reconnect, arrival and result display passed');
})().catch(e=>{console.error(e);process.exitCode=1});
"""
s=json.load(get(pc+'/api/room'))
assert not s['walk']['running']
subprocess.run(['node','-e',src],input=json.dumps(s),text=True,check=True)
