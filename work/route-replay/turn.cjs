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
 assert.equal(els.turnLegs.children.length,5);
 assert.match(els.turnNote.textContent,/estimated halfway/);
 const rows=els.turnRows.children.map(tr=>tr.children.map(cell=>cell.textContent));
 assert.equal(els.turnCompare.hidden,false);
 assert.deepEqual(rows[1],['Live burst','None','13.16 s']);
 assert.deepEqual(rows[2],['Replay warning','11.86 s','4.90 s']);
 assert.deepEqual(rows[3],['Replay burst','23.87 s','13.16 s']);
 assert.deepEqual(rows[4],['1 ↔ 2','2%','0%']);
 assert.deepEqual(rows[8],['≈5 ↔ 6','36%','33%']);
 const pair=w.turn_comparison;
 w.turn_comparison={up:pair.up};ui.update(data);
 assert.equal(els.turnRows.children[1].children[1].textContent,'—');
 w.turn_comparison=pair;ui.update(data);
 console.log('PASS: live and replay separated, section order, missing direction, zero rates');
 const r=w.turn_report;
 w.turn_report={...r,direction:'up',points:[6,5,4,3,2,1],point_times:[0,5,10,14,19,26],first_short:5};
 ui.update(data);
 assert.match(els.turnEvents.textContent,/≈5 → 4/);
 assert.doesNotMatch(els.turnEvents.textContent,/near tap 5/);
 assert.equal(els.turnLegs.children[0].children[0],'6 → ≈5');
 w.turn_report=r;
 console.log('PASS: six points, two stair sections, no false tap at midpoint');
 assert.match(els.wcHint.textContent,/Adapter readings/);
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
