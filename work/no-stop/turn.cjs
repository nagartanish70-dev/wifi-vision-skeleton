const fs=require('fs'),assert=require('assert/strict');
const html=fs.readFileSync('walk_controls.html','utf8');
let els={};
for(const m of html.matchAll(/id="(\w+)"/g)){
 els[m[1]]={dataset:{},style:{},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},classList:{toggle(){}},replaceChildren(){this.children=[]},append(child){this.children.push(child)}};
}
const document={getElementById(id){assert(els[id],id);return els[id]},createElement(){return {children:[],append(...x){this.children.push(...x)}}}};
const ui=eval(html.split('<script>')[1].split('</script>')[0]+';stairUI');
const data=JSON.parse(fs.readFileSync(0,'utf8')), w=data.walk, c=w.compare,b=c.passage;
let calls=[];
global.fetch=async (url,options)=>{
 const body=JSON.parse(options.body);calls.push(body);
 return {ok:true,json:async()=>w}
};
(async()=>{
 data.ready=data.link_match=true;
 Object.assign(b,{ready:true,rising:false,early:false,active:false,gradual:false,resumed:false,rate:0});
 c.route_cue='driver';ui.update(data);
 assert.equal(ui.warningActive,true);
 assert.equal(els.wcVersion.textContent,'V10');
 assert.equal(els.wcRecentLog.children.length,3);
 assert.equal(els.wcRecentLog.children[0].children[0].textContent,c.passages[0].stamp);
 let jumped=false;els.turnPanel.scrollIntoView=()=>jumped=true;
 els.wcJump.onclick();assert(jumped);
 c.passages=[{stamp:'Now',duration:8,peak:42,followup:true}];
 b.active=true;b.count=2;ui.update(data);
 assert.equal(els.wcStatus.textContent,'Second burst detected');
 assert.match(els.wcRecentLog.children[0].children[2].textContent,/Second burst/);
 b.active=false;
 console.log('PASS live status, 3 alerts, jump button and second burst');
 c.route_cue=null;ui.update(data);
 await els.turnUp.onclick();
 assert.equal(calls[0].kind,'turns-up');
 Object.assign(w,{running:true,turn_times:[],direction:'up',phase:'still',seconds:15});
 ui.update(data);
 assert.match(els.turnCue.textContent,/Router/);
 Object.assign(w,{phase:'walk',elapsed:4});
 for (const n of [4,3,2]){
   ui.update(data);
   assert.equal(els.turnMark.textContent,'Mark '+n);
   await els.turnMark.onclick();assert.equal(calls.at(-1).turn,n);
   w.turn_times.push(10+4*w.turn_times.length);
 }
 ui.update(data);assert.equal(els.turnActions.hidden,true);
 assert.equal(els.turnSave.textContent,'Outside room · Save');
 await els.turnSave.onclick();assert.equal(calls.at(-1).arrival,'door');
 w.direction='down';w.turn_times=[];ui.update(data);
 assert.equal(els.turnMark.textContent,'Mark 2');
 await els.turnSave.onclick();assert.equal(calls.at(-1).arrival,'router');
 console.log('PASS: adapter warning, router start, 4/3/2 markers, door save, reverse');
})().catch(e=>{console.error(e);process.exitCode=1});
