'use strict';
function showChair(room){
 const c=room?.chair, box=document.getElementById('chairBox');
 box.hidden=!c;
 if(!c) return null;
 const paused=room.test?.running || room.error || !c.ready || !c.trained;
 const guess=paused?'Uncertain':c.posture;
 const label=document.getElementById('chairGuess');
 const title=guess==='Uncertain'?'Uncertain':'Likely '+guess.toLowerCase();
 if(label.textContent!==title)label.textContent=title;
 label.style.color=guess==='Uncertain'?'#ffce8b':'#72e4cd';
 const reason=!c.trained?'Training inconclusive.':paused?'Waiting for this chair’s Wi-Fi setup.':
   c.reason==='flat'?'Flat signal · Sitting and standing have produced identical readings.':
   c.reason==='checking'?(guess==='Uncertain'?'Waiting for a stable estimate.':'Checking a change · showing the last stable estimate.'):
   c.cutoff==null?'Hold position for about 6 seconds.':
   c.change==null?'Gathering signal readings…':
   c.change>3?'Large change detected. Hold still for five seconds.':
   (c.seconds||5)+'-second variation '+c.change.toFixed(2)+' dB · '+(guess==='Uncertain'?'Between the two patterns.':'Estimate only. An empty chair can also match.');
 document.getElementById('chairNote').textContent=reason;
 return guess==='Sitting'?'sitting':guess==='Standing'?'still':null;
}

const byId = id => document.getElementById(id);
let latest, audio, lastPhase, lastCount, busy = false;
const fixed = n => Number.isFinite(n) ? n.toFixed(1) : '—';
function beep(high) {
 if (!byId('sound').checked || !audio) return;
 const note = audio.createOscillator(), volume = audio.createGain();
 note.frequency.value = high ? 820 : 370;
 volume.gain.setValueAtTime(.08, audio.currentTime);
 volume.gain.exponentialRampToValueAtTime(.001, audio.currentTime + .35);
 note.connect(volume).connect(audio.destination);
 note.start();
 note.stop(audio.currentTime + .36);
}
byId('sound').onchange = async () => {
 if (!byId('sound').checked) return;
 try {
  audio ??= new AudioContext();
  await audio.resume();
  beep(true);
 } catch {
  byId('sound').checked = false;
  byId('fail').textContent = 'Sound unavailable. Follow the on-screen prompts.';
 }
};
function plot(s) {
 const c=byId('plot'), w=c.clientWidth, h=c.clientHeight, scale=Math.min(2,devicePixelRatio);
 c.width=w*scale;
 c.height=h*scale;
 const ctx=c.getContext('2d');
 ctx.scale(scale,scale);
 const peak=Math.max(4,s.threshold || 0,...s.history.map(pair=>pair[1] || 0));
 const y=value=>h-6-(h-16)*value/peak;
 ctx.strokeStyle='#284049';
 for(let i=0;i<=4;i++){
  ctx.beginPath();
  ctx.moveTo(0,y(i*peak/4));
  ctx.lineTo(w,y(i*peak/4));
  ctx.stroke();
 }
 if(Number.isFinite(s.threshold)){
  ctx.strokeStyle='#ffca83';
  ctx.setLineDash([5,5]);
  ctx.beginPath();
  ctx.moveTo(0,y(s.threshold));
  ctx.lineTo(w,y(s.threshold));
  ctx.stroke();
 }
 ctx.setLineDash([]);
 ctx.lineWidth=2;
 ctx.strokeStyle='#68e6c6';
 ctx.beginPath();
 let connected=false;
 for(const [age,value] of s.history){
  if(value===null){ connected=false; continue; }
  const x=w*(1-age/60);
  if(connected) ctx.lineTo(x,y(value));
  else ctx.moveTo(x,y(value));
  connected=true;
 }
 ctx.stroke();
}
function ageText(seconds) {
 if (seconds<60) return seconds+'s ago';
 if (seconds<3600) return Math.floor(seconds/60)+'m ago';
 return Math.floor(seconds/3600)+'h ago';
}
function render(s){
 latest=s;showChair(s);
 const t=s.test, running=Boolean(t?.running), walking=t?.stage==='walk';
 const phase=running ? t.stage+t.round : 'idle';
 if (lastPhase && phase!==lastPhase && running && t.stage!=='prepare') beep(walking);
 if (!running && s.trained && lastCount!=null && s.count>lastCount) beep(true);
 lastPhase=phase;
 lastCount=s.count;
 const ready=s.ready && !s.error;
 const monitor=s.trained?'Room pattern':'Signal monitor';
 let title=s.active?(s.trained?'Possible movement':'Signal changed'):'Quiet signal';
 let hint=s.trained?'Watching for changes like the ones recorded during your walks.':'Test the spot you care about. Stand still on the low tone and walk back and forth on the high tone.';
 let tag=monitor;
 if (!ready || s.threshold===null) title='Learning baseline';
 if (ready && s.threshold===null) hint='Keep the area quiet for 20 seconds, or start the guided test now.';
 if (ready && s.threshold!==null && !s.trained && !byId('sound').checked) hint='Choose a spot to test. Follow the still and walking prompts, or enable sound cues to hear each change.';
 const drop=s.quiet!=null;
 if(drop && ready){
  tag=s.adjusted?'Experimental · Adjusted reference':'Experimental · Signal drop';
  title=s.active?'Possible movement':s.armed?'Watching for movement':'Waiting for reference';
  hint=s.active?'The Wi-Fi signal weakened like it did during the walks. Interference can also cause this.':
   s.armed?'Watching for a sustained drop. Allow up to eight seconds for the signal average to respond.':
   'Alerts resume when the eight-second average returns to '+fixed(s.quiet)+' dBm or stronger. Small shifts can adjust after 30 seconds.';
 }
 if (running){
  tag=t.stage==='prepare'?'Room test':(t.round<=t.learn_rounds?'Learning':'Checking')+' · Round '+t.round+' of '+t.rounds;
  title=t.stage==='prepare'?'Get ready':walking?'Walk now':'Stay still';
  hint=t.stage==='prepare'?'Go to your crossing point. Keep this tab visible.':walking?'Walk back and forth across the same spot until the countdown ends.':'Hold your position until the walk prompt.';
 }
 if(s.error){ title='Signal lost'; hint=s.error; }
 byId('hero').className=running?'running '+(walking?'walk':'hold'):s.active?'walk':'';
 byId('tag').textContent=tag;
 byId('link').textContent=ready?'Live Wi-Fi':s.error?'Disconnected':'Waiting for samples';
 if(byId('status').textContent!==title) byId('status').textContent=title;
 byId('instruction').textContent=hint;
 byId('progress').hidden=!running;
 byId('progress').value=t?.progress || 0;
 byId('clock').hidden=!running;
 byId('clock').textContent=running?t.remaining+'s':'';
 byId('duration').hidden=running;
 byId('action').textContent=running?'Stop test':t?'Test again':'Test this room';
 byId('action').disabled=busy || (!ready && !running);
 const feedback={
  passed:(t?.replayed?'Recorded test replay · ':'Room test · ')+'2/2 check walks triggered alerts. 0/2 still periods triggered alerts.'+(t?.replayed?' A fresh test is needed to verify live accuracy.':''),
  failed:'Check walks with alerts: '+t?.hits+'/2. Still periods with alerts: '+t?.false_alerts+'/2. Try another crossing point.',
  overlap:'The first two walks looked too similar to the still periods. Try crossing between the PC and router.',
  incomplete:'Too few signal samples. Check the connection and repeat.',
  stopped:'Test stopped.'
 };
 const message=feedback[t?.stage] || '';
 byId('result').hidden=!message;
 byId('result').textContent=message;
 const showReport=t?.means?.length===8 && t.means.every(Number.isFinite);
 byId('report').hidden=!showReport;
 byId('save').hidden=!showReport || t.replayed;
 if(showReport && byId('rounds').dataset.values!==JSON.stringify(t.means)){
  byId('rounds').dataset.values=JSON.stringify(t.means);
  byId('rounds').replaceChildren(...[0,2,4,6].map(i=>{
   const row=document.createElement('tr'), a=t.means[i], b=t.means[i+1];
   for(const text of [(i/2+1)+(i<4?' · Learn':' · Check'),fixed(a),fixed(b),fixed(a-b)]){
    const cell=document.createElement('td');cell.textContent=text;row.append(cell);
   }
   return row;
  }));
 }
 byId('metric').textContent=drop?'Signal drop':s.channel==='Repeated changes'?'Mean signal change':'Signal variation';
 byId('score').textContent=fixed(s.score)+' '+s.unit;
 byId('limit').textContent=s.threshold===null?'Learning baseline':(drop?'Min drop ':'Threshold ')+fixed(s.threshold)+' '+s.unit;
 const guarded=s.trained && s.channel==='Instant' && 'confirmed' in s;
 byId('rule').hidden=!drop && !guarded;
 if(guarded) byId('rule').textContent='An alert requires a rise and fall in signal strength plus supporting changes in the available averages.';
 if(drop) byId('rule').textContent='Alerts require both a sustained drop and a mean below the learned level.';
 byId('channel').textContent=s.channel+(drop?' · '+fixed(s.level)+' dBm':'');
 byId('eventsTitle').textContent=s.trained?'Possible movements':'Signal changes';
 byId('count').textContent=s.count;
 byId('last').textContent=running?'Alerts paused during the test':s.last===null?'No alerts yet':'Last alert '+ageText(s.last);
 byId('events').replaceChildren(...s.events.slice(0,4).map(([age,score])=>{
  const li=document.createElement('li'), value=document.createElement('span');
  value.textContent=fixed(score)+' '+s.unit;
  li.append(ageText(age),value);
  return li;
 }));
 plot(s);
}
let timer, sequence=0;
async function refresh(){
 const request=++sequence;
 clearTimeout(timer);
 try{
  const r=await fetch('/api/room',{cache:'no-store',signal:AbortSignal.timeout(1800)});
  if(!r.ok) throw Error();
  const data=await r.json();
  if(request===sequence) render(data);
 }catch{
  if(request!==sequence) return;
  showChair(null);byId('status').textContent='Monitor offline';
  byId('instruction').textContent='Waiting for the local Wi-Fi service.';
  byId('link').textContent='Disconnected';
  byId('clock').hidden=true;
  byId('action').disabled=true;
  byId('hero').className='';
 }
 finally{if(request===sequence) timer=setTimeout(refresh,350);}
}
byId('action').onclick=async ()=>{
 if(busy || !latest) return;
 busy=true;
 byId('action').disabled=true;
 byId('fail').textContent='';
 try{
  const path=latest.test?.running?'stop':'start';
  const r=await fetch('/api/room/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:'{}',signal:AbortSignal.timeout(3000)});
  if(!r.ok) throw Error((await r.json()).error);
 }catch(error){byId('fail').textContent=error.message;}
 finally{busy=false;refresh();}
};
refresh();
