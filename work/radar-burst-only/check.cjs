const fs=require('fs'),assert=require('assert/strict');
const html=fs.readFileSync('walk_controls.html','utf8');
let els={};
for(const m of html.matchAll(/id="(\w+)"/g)){
 els[m[1]]={dataset:{},style:{},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},classList:{toggle(){}},replaceChildren(){},append(){}};
}
const document={getElementById(id){assert(els[id],id);return els[id]},createElement(){return {append(){}}}};
const ui=eval(html.split('<script>')[1].split('</script>')[0]+';stairUI');
const data=JSON.parse(fs.readFileSync(0,'utf8')), w=data.walk, c=w.compare,b=c.passage;
const render=(state,active=false,replay=false)=>{
 ui.update(data);
 assert.equal(ui.burstActive,active);
 assert.equal(els.wcBurst.dataset.state,state);
 assert.equal(els.wcBurst.dataset.replay,String(replay));
};
data.link_match=data.ready=true;data.error=null;
Object.assign(b,{count:0,active:false,rising:false,early:false,quiet:false,resumed:false,gradual:false,ready:true});
b.short.active=false;w.running=false;
render('idle');
assert.equal(els.wcStatus.textContent,'Watching the stairs');
for(const field of ['early','rising','gradual','resumed','short']){
 const target=field==='short'?b.short:b,key=field==='short'?'active':field;
 target[key]=true;
 render('idle');
 assert.match(els.wcHint.textContent,/No new stair burst/);
 assert.equal(els.wcStep3.dataset.mode,'pending');
 target[key]=false;
}
b.active=true;render('idle');
b.count=1;render('hit',true);
assert.match(els.wcTotal.textContent,/1 burst /);
assert.equal(els.wcStep3.dataset.mode,'current');
data.link_match=false;render('off');data.link_match=true;
b.active=false;b.quiet=true;render('quiet');
b.quiet=false;b.ready=false;render('warm');b.ready=true;render('idle');
els.wcToPC.onclick();b.early=true;render('idle');
assert.equal(els.wcPlan.dataset.way,'up');
b.active=true;render('hit',true);assert.equal(els.wcPlan.dataset.way,'');
b.active=false;b.early=false;render('idle');
const r=c.recent.find(x=>!x.pc);
assert(r);r.rise=2;r.passage=[6];r.seconds=15;
let clock=0;global.performance={now:()=>clock};
els.wcReplay.onclick();render('idle',false,true);
clock=1000;b.rising=true;render('rise',false,true);
clock=2500;render('hit',false,true);
b.active=true;render('hit',true,false);
w.running=true;w.phase='walk';w.direction='down';w.elapsed=12;c.test_rising=true;
c.passage_hits=[];render('idle');
c.passage_hits=[11];render('hit',true);
ui.offline();assert.equal(ui.burstActive,false);assert.equal(els.wcBurst.dataset.state,'off');
console.log('PASS: idle, preliminary cues, burst, link loss, settled, warmup, preview, replay, guided walk, offline');
