const fs=require('fs'),assert=require('assert/strict');
const html=fs.readFileSync('walk_controls.html','utf8');
let els={};
for(const m of html.matchAll(/id="(\w+)"/g)){
 els[m[1]]={dataset:{},style:{},setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},classList:{toggle(){}},replaceChildren(){},append(){}};
}
const document={getElementById(id){assert(els[id],id);return els[id]},createElement(){return {append(){}}}};
const ui=eval(html.split('<script>')[1].split('</script>')[0]+';stairUI');
const data=JSON.parse(fs.readFileSync(0,'utf8')), w=data.walk, c=w.compare,b=c.passage;
b.ready=true;
b.trial.current={map_guess:'down'};
for(const [key,stage] of [['early','early'],['rising','rise'],['active','hit'],['quiet','quiet']]){
 b[key]=true;
 ui.update(data);
 assert.equal(els.wcBurst.dataset.state,stage);
 assert.equal(els.wcPlan.dataset.way,'');
 b[key]=false;
}
ui.update(data);
els.wcToPC.onclick();
assert.equal(els.wcPlan.dataset.way,'up');
b.early=true;ui.update(data);assert.equal(els.wcPlan.dataset.way,'');
ui.offline();assert.equal(els.wcBurst.dataset.state,'off');
w.running=true;w.phase='walk';w.direction='down';w.elapsed=12;
ui.update(data);
assert.equal(ui.activity,null);
c.test_early=true;
ui.update(data);
assert(ui.activity.early);
console.log('Live stages, offline, direction suppression, guided and preview checks passed')
