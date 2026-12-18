'use strict';
const el=id=>document.getElementById(id);
let mode='idle',index=-1,deadline=0,latest=null,answers=[],timer,seq=0;
const running=()=>mode==='run';
function cue(text){if(el('cue').textContent!==text)el('cue').textContent=text}
function controls(){
 el('start').hidden=running();
 el('start').disabled=!latest;
 el('stop').hidden=!running()&&mode!=='paused';
 el('clock').hidden=el('bar').hidden=!running();
 el('report').hidden=mode!=='done';
}
function beginStep(i,now){
 index=i;
 const stand=i%2===1;
 const prep=i<0;
 deadline=now+(prep?5000:9000);
 document.body.dataset.step=stand?'stand':'sit';
 el('phase').textContent=prep?'GET READY':'ROUND '+(1+Math.floor(i/2))+' OF 4';
 cue(prep?'GET SEATED':stand?'STAND UP':'SIT DOWN');
 el('hint').textContent=prep?'Sit in your chair and face the screen.':stand?'Stay standing beside the chair.':'Stay seated in your chair.';
 el('next').textContent=i===7?'Last step · Results next':stand?'Next · Sit down':prep?'First step · Stay seated':'Next · Stand up';
}
function pause(reason){
 if(!running())return;
 mode='paused';cue('Paused');
 el('hint').textContent=reason;
 el('next').textContent='Resume to repeat this step from the beginning.';
 el('start').textContent='Resume';controls();
}
function finish(){
 mode='done';document.body.dataset.step='done';
 el('phase').textContent='4 ROUNDS COMPLETE';cue('All done');
 const right=answers.filter((x,i)=>x===(i%2?'Standing':'Sitting')).length;
 const unknown=answers.filter(x=>x==='Uncertain').length;
 el('hint').textContent=right+' correct · '+unknown+' uncertain · '+(8-right-unknown)+' wrong';
 el('next').textContent='Final Wi-Fi estimate for each instruction';
 const body=el('results');body.replaceChildren();
 for(let n=0;n<4;n++){
  const row=body.insertRow();row.insertCell().textContent=n+1;
  for(let j=0;j<2;j++){
   const v=answers[2*n+j],cell=row.insertCell();
   cell.textContent=v;
   cell.dataset.ok=v==='Uncertain'?'unknown':v===(j?'Standing':'Sitting')?'yes':'no';
  }
 }
 el('start').textContent='Test again';controls();
}
function tick(){
 if(!running())return;
 const now=performance.now();
 if(document.hidden||!latest||now-latest.at>1100||now-deadline>600){
  pause('Keep the test visible and wait for live Wi-Fi.');return;
 }
 if(now>=deadline){
  if(index>=0)answers.push(latest.pose);
  if(index===7){finish();return}
  beginStep(index+1,now);
 }
 el('clock').textContent=Math.ceil((deadline-now)/1000)+'s';
 el('bar').value=(deadline-now)/(index<0?5000:9000);
}
el('start').onclick=()=>{
 if(!latest||running())return;
 if(mode!=='paused'){answers=[];index=-1}
 mode='run';beginStep(index,performance.now());controls();tick();
};
el('stop').onclick=()=>{
 mode='idle';answers=[];cue('Test stopped');el('phase').textContent='SILENT CHAIR TEST';
 el('hint').textContent='Sit down before starting again.';
 el('next').textContent='Four rounds of 9 seconds sitting and 9 seconds standing.';
 el('start').textContent='Start silent test';controls();
};
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause('The test tab was hidden.')});
async function poll(){
 try{
  const response=await fetch('/api/room',{cache:'no-store',signal:AbortSignal.timeout(1000)});
  if(!response.ok)throw Error();
  const data=await response.json(),c=data.chair;
  const reason=data.test?.running?'Finish the walking test first.':!c?.trained?'Chair model unavailable.':!c.ready||data.error?'Waiting for Wi-Fi…':'';
  latest=reason?null:{at:performance.now(),pose:c.posture};
  el('link').textContent=reason||'Live Wi-Fi · Chair model ready';
 }catch{latest=null;el('link').textContent='Reconnecting to the sensor…'}
 if(!latest)pause('Waiting for the chair sensor.');
 controls();setTimeout(poll,220);
}
setInterval(tick,60);poll();
