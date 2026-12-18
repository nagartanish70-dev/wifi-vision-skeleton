const assert=require('assert/strict'),fs=require('fs'),vm=require('vm');
let time=0;
const elements={};
function get(id){return elements[id]??={replaceChildren(){},insertRow(){return {insertCell(){return {dataset:{}}}}}}}
const ctx=vm.createContext({performance:{now:()=>time},document:{getElementById:get,body:{dataset:{}},addEventListener(){},hidden:false}});
const run=code=>vm.runInContext(code,ctx);
run(fs.readFileSync('work/silent.js','utf8').split('setInterval(tick')[0]);
function advance(t,pose='Uncertain'){time=t;run('latest={at:performance.now(),pose:"'+pose+'"};tick()')}
advance(0);get('start').onclick();assert.equal(get('cue').textContent,'GET SEATED');
advance(5000);
for(let i=0;i<8;i++){
 assert.equal(get('cue').textContent,i%2?'STAND UP':'SIT DOWN');
 advance(5000+9000*(1+i),i===0?'Uncertain':i===2?'Standing':i%2?'Standing':'Sitting');
}
assert.equal(get('hint').textContent,'6 correct · 1 uncertain · 1 wrong');
get('start').onclick();advance(82000);ctx.document.hidden=true;advance(84000);assert.equal(run('mode'),'paused');ctx.document.hidden=false;get('start').onclick();assert.equal(get('clock').textContent,'9s');
get('stop').onclick();assert.equal(run('mode'),'idle');console.log('Eight prompts, score, pause, resume, stop passed')
