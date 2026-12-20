const fs=require('fs'),assert=require('assert/strict');
const html=fs.readFileSync('walk_controls.html','utf8');
let els={};
for(const m of html.matchAll(/id="(\w+)"/g)){
 els[m[1]]={dataset:{},style:{},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},classList:{toggle(){}},replaceChildren(){},append(){}};
}
const document={getElementById(id){assert(els[id],id);return els[id]},createElement(){return {append(){}}}};
const ui=eval(html.split('<script>')[1].split('</script>')[0]+';stairUI');
const data=JSON.parse(fs.readFileSync(0,'utf8')), w=data.walk, c=w.compare,b=c.passage;
const render=(state,replay=false)=>{
 ui.update(data);
 assert.equal(els.wcBurst.dataset.state,state);
 assert.equal(ui.burstActive,state==='hit'&&!replay);
 assert.equal(ui.warningActive,['early','rise'].includes(state)&&!replay);
 assert.equal(els.wcBurst.dataset.replay,String(replay));
};
data.link_match=data.ready=true;data.error=null;w.running=false;w.error=null;w.phase=null;
if(data.frames){
 let last='',counts=[],orange53=0,miss53=0,warnings=0;
 for(const frame of data.frames){
  Object.assign(b,frame);
  ui.update(data);
  const color=ui.burstActive?'green':ui.warningActive?'orange':'off';
  if(color!==last)console.log(frame.stamp,color,b.rate,b.count);
  if(color==='orange'&&last!==color)warnings++;
  last=color;
  assert.equal(ui.burstActive,!!frame.active);
  assert.equal(els.wcStep3.dataset.mode==='current',!!frame.active);
  assert.equal(parseInt(els.wcTotal.textContent),b.count);
  if(frame.rate===53){if(color==='orange')orange53++;if(color==='off')miss53++}
  if(frame.active&&counts.at(-1)!==b.count)counts.push(b.count);
 }
 console.log('Counted bursts',counts.length,'53% samples orange',orange53,'missed',miss53);
 if(data.stairs){assert.equal(counts.length,data.stairs);assert(warnings>0)}
 else {assert.equal(counts.length,0);assert.equal(warnings,0)}
 process.exit(0);
}
Object.assign(b,{count:0,rate:5,active:false,rising:false,early:false,quiet:false,resumed:false,gradual:false,ready:true});
b.short.active=false;
render('idle');
for(const field of ['early','rising','gradual','resumed']){
 b[field]=true;
 render(field==='rising'?'rise':'early');
 assert.match(els.wcHint.textContent,/No new burst counted/);
 assert.equal(els.wcStep3.dataset.mode,'pending');
 b[field]=false;
}
b.short.active=true;b.age=7;b.short.age=0;b.count=1;b.cooling=true;b.rate=29;
c.elevated=true;render('early');assert.match(els.wcHint.textContent,/Fresh activity/);
c.elevated=false;render('idle');b.count=0;b.age=null;delete c.elevated;
b.short.active=true;render('idle');b.rate=50;render('idle');b.count=1;b.age=7;b.short.age=3;b.cooling=true;render('idle');b.age=19;b.short.age=0;b.rate=35;b.cooling=false;render('idle');b.cooling=true;b.supported=false;render('idle');b.supported=true;render('early');b.rate=53;render('early');
b.ready=false;render('warm');b.ready=true;
b.active=true;b.count=1;render('hit');
data.link_match=false;render('off');data.link_match=true;
b.short.active=false;b.active=false;b.quiet=true;render('quiet');b.quiet=false;render('idle');
els.wcToPC.onclick();assert.equal(els.wcPlan.dataset.way,'up');
b.early=true;render('early');assert.equal(els.wcPlan.dataset.way,'');
b.early=false;render('idle');
const r=c.recent.find(x=>!x.pc);r.rise=2;r.passage=[6];r.seconds=15;
let clock=0;global.performance={now:()=>clock};
els.wcReplay.onclick();render('idle',true);clock=1000;render('rise',true);
clock=2500;render('hit',true);b.rising=true;render('rise');
w.running=true;w.phase='walk';w.direction='down';w.elapsed=12;c.test_rising=false;
c.passage_hits=[];render('idle');c.test_rising=true;render('rise');
c.passage_hits=[11];b.active=true;render('hit');
ui.offline();assert.equal(ui.burstActive,false);assert.equal(ui.warningActive,false);assert.equal(els.wcBurst.dataset.state,'off');
console.log('PASS: quiet, early, sustained, cooldown, logged, offline, guided, replay');
