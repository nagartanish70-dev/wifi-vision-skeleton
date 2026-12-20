// Run with node test_radar_sound.cjs. Exercise the actual shared dashboard
// script without playing audio or starting a live stair recording.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/walk_controls.html','utf8');
const nodes={};
for(const [,id] of html.matchAll(/id="(\w+)"/g)){
 nodes[id]={dataset:{},style:{},classList:{toggle(){}},append(){},replaceChildren(){},
  setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]}};
}
const document={getElementById:id=>nodes[id],createElement:()=>({append(){}})};
const notes=[];
let ctx,clock=0;
class AudioMock{
 constructor(){ctx=this;this.currentTime=0}
 async resume(){this.state='running'}
 async close(){this.state='closed'}
 createOscillator(){
  let frequency;
  return {frequency:{setValueAtTime(v){frequency=v}},connect:g=>g,
   start(at){notes.push([frequency,at])},stop(){}};
 }
 createGain(){
  return {connect(){},gain:{setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}}};
 }
}
const window={AudioContext:AudioMock};
const ui=vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+';stairUI',
 {document,window,setTimeout,clearTimeout,performance:{now:()=>clock}});
const saved={number:1,seconds:15,rise:2,passage:[6],main:[],relative:[]};
const compare={total:1,recent:[saved],passage_hits:[],main_hits:[],relative_hits:[]};
const data={ready:true,link_match:true,coverage:'ready',walk:{running:false,compare}};
function render(fields={}){
 compare.passage={ready:true,count:0,rate:0,...fields};
 ui.update(data);
}
function expect(...hz){assert.deepEqual(notes.splice(0).map(n=>n[0]),hz)}
const toggle=()=>nodes.wcSound.onclick();
(async()=>{
 render();render({early:true});render();expect();
 await toggle();expect(523);
 assert.equal(nodes.wcSound['aria-checked'],'true');
 render({early:true});render({early:true});render({rising:true});expect(660);
 render({active:true,count:1});render({active:true,count:1});
 assert(notes[1][1]>notes[0][1]);expect(784,1047);
 render({quiet:true});render();expect(392);
 render({gradual:true});render();expect(660,392);
 ui.offline();render({ready:false});render();expect();
 nodes.wcReplay.onclick();clock=1000;render();clock=2500;render();
 assert.equal(nodes.wcBurst.dataset.state,'hit');expect();
 clock=6000;render();expect();
 render({active:true,count:2});expect(784,1047);
 compare.motion={rate:48,active:true};
 const recent={active:true,count:2,cooling:true,age:0};
 render(recent);expect();
 assert.equal(nodes.wcMotionFill.style.width,'48%');
 recent.age=1;
 render(recent);render(recent);expect(660);
 assert(ui.warningActive&&!ui.burstActive);
 compare.motion={rate:0,active:false};
 render(recent);expect(392);
 recent.age=3;
 compare.motion={rate:55,active:true};
 render(recent);expect(660);
 assert.match(nodes.wcTotal.textContent,/2 bursts/);
 ui.offline();assert(nodes.wcMotion.hidden);expect();
 delete compare.motion;
 await toggle();assert.equal(ctx.state,'closed');
 render();render({rising:true});expect();
 delete window.AudioContext;await toggle();
 assert.equal(nodes.wcSound['aria-checked'],'false');
 assert.match(nodes.wcSoundNote.textContent,/unavailable/);
 window.webkitAudioContext=AudioMock;await toggle();expect(523);
 ctx.state='interrupted';ctx.onstatechange();
 assert.equal(nodes.wcSound['aria-checked'],'false');
 render();expect();
 console.log('PASS: color transitions, deduplication, mute, replay, reconnect and interrupted audio');
})().catch(err=>{console.error(err);process.exitCode=1});
