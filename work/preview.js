'use strict';
const $=id=>document.getElementById(id), labels=['empty','still','walking','jumping','running','sitting','stairs'];
const pretty={none:'No avatar',motion:'RF disturbance detected',empty:'Empty-like RF pattern',still:'Standing still',walking:'Walking',jumping:'Jumping',running:'Running',sitting:'Sitting',stairs:'Stair climbing',unknown:'Unknown'};
let pulseUntil=0, previousLevel=null, lastHigh=-Infinity, pose='none', state=null, busy=false, lastFetch=0;const ns='http://www.w3.org/2000/svg';
const edges=[[1,2],[2,3],[2,4],[2,5],[3,6],[6,8],[4,7],[7,9],[5,10],[10,12],[5,11],[11,13]];
const bones=edges.map(()=>{let l=document.createElementNS(ns,'line');$('bones').append(l);return l});const joints=Array.from({length:13},(_,i)=>{let c=document.createElementNS(ns,'circle');c.setAttribute('r',i===4?5:4);$('joints').append(c);return c});
function renderPose(now){requestAnimationFrame(renderPose);const stale=Date.now()-lastFetch>1200;let p=stale?'none':pose;let show=p!=='none';$('skeleton').style.display=show?'block':'none';$('waiting').style.display=show?'none':'block';if(!show)return;
 const t=matchMedia('(prefers-reduced-motion: reduce)').matches?1:now/1000;let b=0,hip=0,swing=0,arm=0,lift=0,spread=0;
 if(p==='walking'){swing=Math.sin(t*6);arm=swing*24;b=2*Math.sin(t*12)}
 if(p==='running'){swing=Math.sin(t*11)*1.3;arm=swing*28;b=-Math.abs(Math.sin(t*11))*10}
 if(p==='jumping'){lift=Math.max(0,Math.sin(t*4.5));b=-lift*32;spread=lift*21;arm=lift*36}
 if(p==='stairs'){swing=Math.sin(t*5.5);arm=swing*17;b=-Math.abs(swing)*8;lift=.35}
 if(p==='sitting'){hip=28;b=13}
 if(p==='motion'||p==='preview'){
  const wave=Math.sin(t*5), extent=p==='preview'?.25:.62;
  swing=wave*extent;arm=swing*26;b=Math.sin(t*10)*extent*4;
 }
 const a=180,y=70+b;let P=[[a,y],[a,y+22],[a,y+36],[a-29,y+43],[a+29,y+43],[a,y+99+hip],[a-38-arm*.5-spread,y+76-Math.abs(arm)*.3],[a+38+arm*.5+spread,y+76-Math.abs(arm)*.3],[a-30-arm-spread,y+109-Math.abs(arm)*2],[a+30+arm+spread,y+109-Math.abs(arm)*2],[a-20+swing*20-spread,y+143+hip-(p==='stairs'?Math.max(0,swing)*22:0)],[a+20-swing*20+spread,y+143+hip-(p==='stairs'?Math.max(0,-swing)*22:0)],[a-21+swing*38-spread,y+190-(p==='jumping'?lift*11:0)],[a+21-swing*38+spread,y+190-(p==='jumping'?lift*11:0)]];
 if(p==='sitting'){P[10]=[a-45,y+144];P[11]=[a+45,y+144];P[12]=[a-50,y+188];P[13]=[a+50,y+188];P[8]=[a-36,y+136];P[9]=[a+36,y+136]}
 bones.forEach((line,i)=>{const [u,v]=edges[i];line.setAttribute('x1',P[u][0]);line.setAttribute('y1',P[u][1]);line.setAttribute('x2',P[v][0]);line.setAttribute('y2',P[v][1])});joints.forEach((c,i)=>{c.setAttribute('cx',P[i+1][0]);c.setAttribute('cy',P[i+1][1])});$('head').setAttribute('cx',a);$('head').setAttribute('cy',y);
}
requestAnimationFrame(renderPose);
function graph(id,values,color,cut=null,rangeId=null){const c=$(id),rect=c.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1),w=Math.max(1,rect.width),h=Math.max(1,rect.height);c.width=Math.round(w*d);c.height=Math.round(h*d);const x=c.getContext('2d');x.scale(d,d);x.clearRect(0,0,w,h);x.strokeStyle='#253746';x.lineWidth=1;for(let i=1;i<4;i++){x.beginPath();x.moveTo(0,h*i/4);x.lineTo(w,h*i/4);x.stroke()}
 const data=values.filter(v=>Number.isFinite(v));if(!data.length){x.fillStyle='#93a9ba';x.font='12px system-ui';x.fillText('No data',12,20);if(rangeId)$(rangeId).textContent='—';return}let lo=Math.min(...data),hi=Math.max(...data);if(Number.isFinite(cut)){lo=Math.min(lo,cut);hi=Math.max(hi,cut)}if(hi-lo<.25){lo-=.125;hi+=.125}const dy=(v)=>8+(hi-v)/(hi-lo)*(h-16);if(rangeId)$(rangeId).textContent=`${lo.toFixed(1)} to ${hi.toFixed(1)}`;
 if(Number.isFinite(cut)){x.strokeStyle='#e5ad6b';x.setLineDash([4,4]);x.beginPath();x.moveTo(0,dy(cut));x.lineTo(w,dy(cut));x.stroke();x.setLineDash([])}x.strokeStyle=color;x.lineWidth=1.7;x.beginPath();let started=false;values.forEach((v,i)=>{if(!Number.isFinite(v)){started=false;return}const px=8+i*(w-16)/Math.max(1,values.length-1);if(!started){x.moveTo(px,dy(v));started=true}else x.lineTo(px,dy(v))});x.stroke();if(data.length===1){x.fillStyle=color;x.fillRect(7,dy(data[0])-2,4,4)}
}
const num=v=>Number.isFinite(v)?v.toFixed(2):'—';
function updateDisturbances(s) {
 const calibrated = s.threshold !== null && Number.isInteger(s.disturbance_count);
 $('disturbanceCount').textContent = calibrated ? s.disturbance_count : '—';
 const summary = $('disturbances');
 const last = s.last_disturbance_age;
 if (s.mode === 'demo') {
  summary.textContent = 'Simulated data';
 } else if (!calibrated) {
  summary.textContent = s.calibration === null ? 'Calibrate to start counting.' : s.status + '…';
 } else if (!Number.isFinite(last)) {
  summary.textContent = 'No disturbances detected yet';
 } else {
  const elapsed = last < 60 ? Math.floor(last) + 's' : Math.floor(last / 60) + 'm';
  summary.textContent = 'Last detected ' + elapsed + ' ago';
 }
}
const rangeInstructions={
 prepare:'Get in position and stay still.',
 quiet:'Stay still.',
 ready:'Get ready to cross. Stay still until the walk prompt.',
 walk:'Walk across the marked point, then stop.',
 settle:'Stay still while the signal settles.',
 complete:'Range test complete.',
 interrupted:'Range test stopped. Start a new test for a complete result.'
};
function rangeControls(s) {
 const test = s.range_test;
 const running = test && test.phase !== 'complete' && test.phase !== 'interrupted';
 $('rangePanel').hidden = s.mode !== 'rssi';
 $('profileControls').hidden = s.mode !== 'rssi';
 $('rssiProfile').value = s.rssi_profile || 'sensitive';
 $('rssiProfile').disabled = busy || Boolean(running) || s.calibration !== null;
 $('startRange').disabled = busy || !s.can_calibrate || s.threshold === null || running;
 $('stopRange').disabled = busy || !running;
 $('rangeDistance').disabled = Boolean(running);
 $('rangeResult').hidden = !test;
 $('rangeExport').hidden = !test || Boolean(running) || !test.samples;
 if (!test) return;
 const phase = rangeInstructions[test.phase];
 if ($('rangePhase').textContent !== phase) $('rangePhase').textContent = phase;
 $('rangeTime').textContent = running ? 'Round ' + test.round + ' of ' + test.rounds + ' · ' + test.remaining + 's' : '';
 $('rangeSummary').textContent = test.phase === 'complete'
  ? test.distance + ' m from router · ' + test.walk_hits + '/' + test.rounds + ' walking rounds detected · ' + test.quiet_alerts + '/' + test.rounds + ' quiet rounds with alerts'
  : '';
}
function updateRadioActivity(s) {
 const activity = $('rxActivity');
 const inputs = $('rssiInputs');
 const signalReadings = [['Instant',s.instant_signal],['Driver average',s.average_signal],['Beacon average',s.beacon_signal]];
 const available = signalReadings.filter(([,value])=>Number.isFinite(value));
 inputs.hidden = s.mode !== 'rssi' || available.length < 2;
 if (!inputs.hidden) inputs.textContent = available.map(([label,value])=>label+' '+num(value)+' dBm').join(' · ');
 const newest = s.history.at(-1);
 const recent = newest ? s.history.filter(row => row.t >= newest.t - 10) : [];
 const counted = recent.filter(row => typeof row.rx_advanced === 'boolean');
 activity.hidden = s.mode !== 'rssi' || counted.length < 2;
 if (!activity.hidden) {
  const received = counted.filter(row => row.rx_advanced).length;
  activity.textContent = 'RX packets increased in ' + received + ' of ' + counted.length + ' polls over the last 10s';
 }
}
function updateEventLog(s) {
 const log = $('disturbanceLog');
 log.hidden = s.mode === 'demo';
 const events = s.disturbances || [];
 $('logStatus').textContent = s.disturbance_log_error || (events.length
  ? 'Recent alerts. Peaks are from the readings used to confirm each alert.'
  : 'Waiting for the first disturbance since logging started.');
 $('eventRows').replaceChildren(...events.map(event => {
  const row = document.createElement('li');
  const localTime = new Date(event.timestamp_utc).toLocaleTimeString();
  row.textContent = localTime + ' · ' + event.trigger
   + ' · Variation ' + num(event.variation_peak) + ' / ' + num(event.variation_threshold)
   + (Number.isFinite(event.shift_threshold) ? ' · Shift ' + num(event.shift_peak) + ' / ' + num(event.shift_threshold) : '');
  return row;
 }));
}
const recentLevels=[];
function previewSignal(s,room){
 const stamp=s.history?.at(-1)?.t;
 if(!room?.trained || room.channel!=='Instant' || !room.ready || room.error ||
    room.test?.running || !Number.isFinite(stamp) || !Number.isFinite(s.instant_signal) ||
    s.age==null || s.age>=1.2){
   recentLevels.length=0;
   return false;
 }
 const last=recentLevels.at(-1)?.[0];
 if(stamp<last || stamp-last>1.2) recentLevels.length=0;
 if(last!==stamp) recentLevels.push([stamp,s.instant_signal,s.average_signal,s.beacon_signal]);
 while(recentLevels.length && stamp-recentLevels[0][0]>3.05) recentLevels.shift();
 if(recentLevels.length<4 || stamp-recentLevels[0][0]<1.95) return false;
 function width(i){
   const v=recentLevels.map(row=>row[i]);
   if(!v.every(Number.isFinite)) return 0;
   v.sort((a,b)=>a-b);
   return v.at(-2)-v[1];
 }
 return width(1)>=room.threshold && Math.max(width(2),width(3))>=2;
}
function update(s,room){$('roomLink').hidden=s.mode!=='rssi';updateDisturbances(s);rangeControls(s);updateRadioActivity(s);updateEventLog(s);
 const shiftDetail = $('shiftDetail');
 shiftDetail.title = s.rssi_profile === 'strict'
  ? 'Strict: alerts need agreement or strong variation.'
  : 'Sensitive: repeated changes in either reading can trigger an alert.';
 shiftDetail.hidden = s.mode !== 'rssi';
 shiftDetail.textContent = Number.isFinite(s.shift_threshold)
  ? 'Sustained shift ' + num(s.shift_score) + ' dB · threshold ' + num(s.shift_threshold) + ' dB'
  : 'Sustained shift · waiting for a calibrated baseline';
 state=s;pose=s.pose;lastFetch=Date.now();let demo=s.mode==='demo',csi=s.mode==='csi';$('mode').textContent=demo?'DEMO · SYNTHETIC':csi?'LIVE · CSI':'LIVE · RSSI';$('mode').className='pill '+(demo?'mode-demo':'mode-live');$('avatarLabel').textContent=demo?'Synthetic preview':pose==='none'?'No pose inferred':'Illustrative template';$('status').textContent=pose==='none'?s.status:pretty[pose]||s.status;$('dot').className='dot'+(pose==='none'?'':' active');$('sub').textContent=demo?'Synthetic data only':pose==='motion'?'Radio disturbance only · human presence not verified':pose!=='none'?'Experimental classification · not actual joint measurements':s.prediction==='empty'?'Empty-like pattern · does not prove absence':'No reliable activity estimate';$('stageNote').textContent=demo?'SIMULATED AVATAR · NO SENSOR':pose==='none'?'No spatial information is inferred':'TEMPLATE ANIMATION · NOT MEASURED JOINTS';$('signal').textContent=num(s.signal);$('unit').textContent=s.unit||'—';$('motion').textContent=num(s.motion);$('changeMetric').textContent=s.mode==='rssi'?'3.5-second RSSI variation':'Relative variation';$('threshold').textContent=num(s.threshold);$('thresholdNote').textContent=Number.isFinite(s.calibrated_variation)&&s.threshold<s.calibrated_variation?'Room setting · baseline '+num(s.calibrated_variation):'Calibrated';$('age').textContent=s.age===null?'No data':`${s.age.toFixed(1)}s since reading`;$('radioDetail').textContent=s.detail;$('frames').textContent=demo?'synthetic':csi?`${s.packet_count} frames / poll`:'CSI unavailable';$('message').textContent=s.recording?`${pretty[s.recording.label]} · ${s.recording.phase==='prepare'?'Prepare':'Record'} · ${s.recording.remaining}s`:s.calibration!==null?`${s.status} · ${s.calibration}s`:s.message;$('error').textContent=s.error||'';
 const linked=s.mode==='rssi' && room?.trained;
 const preview=previewSignal(s,room);
 $('roomSummary').hidden=!linked;
 const logParent=linked?$('logSlot'):$('roomSummary').parentElement;
 if($('rfBlock').parentElement!==logParent){
  if(linked) logParent.append($('rfBlock'));
  else $('roomSummary').after($('rfBlock'));
 }
 $('skeleton').classList.remove('preview');
 $('liveReading').hidden=s.mode!=='rssi' || !Number.isFinite(s.instant_signal) || s.age===null || s.age>1.2;
 if(!$('liveReading').hidden){
  const level=s.instant_signal;
  if(previousLevel!==level){
   const step=previousLevel===null?0:Math.abs(level-previousLevel);
   $('pulse').style.width=Math.min(100,step*10)+'%';
   previousLevel=level;pulseUntil=performance.now()+350;
  }else if(performance.now()>=pulseUntil) $('pulse').style.width='0';
  $('rawLevel').textContent='Live signal '+num(level)+' '+s.unit+' · '+Math.round(s.age*1000)+' ms old · bar shows raw changes';
 }else previousLevel=null;
 $('visualTitle').textContent=linked?'ROOM ALERT / ILLUSTRATIVE AVATAR':'RF / ACTIVITY VISUALIZATION';
 $('disturbanceLabel').textContent=linked?'Separate RF log · disturbances since calibration':'RF disturbances since calibration';
 if(linked){
  const fresh=room.ready && !room.error && s.age!==null && s.age<1.2;
  const testing=room.test?.running;
  const high=fresh && !testing && room.active && (room.quiet!=null ? room.last===0 : (room.confirmed ?? room.score>=room.threshold));
  if(high) lastHigh=performance.now();
  if(!fresh || testing || !room.active) lastHigh=-Infinity;
  const visible=performance.now()-lastHigh<350;
  pose=visible?'motion':preview?'preview':'none';
  if(pose==='preview') $('skeleton').classList.add('preview');
  $('roomTotal').textContent=room.count;
  $('previewKey').textContent=room.channel==='Instant'?'Orange = checking · Teal = counted alert':'Teal alert';
  $('avatarLabel').textContent=room.channel+' · '+num(room.threshold)+' '+room.unit;
  $('dot').className='dot'+(visible?' active':'');
  $('status').textContent=!fresh?'Waiting for Wi-Fi':testing?'Room test in progress':visible?'Possible movement':preview?'Checking signal change…':room.armed===false?'Waiting for reference':'Watching for movement';
  $('sub').textContent=room.channel+' · '+num(room.score)+' / '+num(room.threshold)+' '+room.unit+' · '+(room.last==null?'No alerts yet':'Last alert '+room.last+'s ago');
  $('stageNote').textContent=visible?'ALERT ANIMATION · NO BODY TRACKING':preview?'CHECKING WI-FI · NOT COUNTED':'WAITING FOR A ROOM ALERT';
  $('changeMetric').textContent='Separate RF log · 3.5 s';
  $('thresholdNote').textContent='Separate RF log';
 }else lastHigh=-Infinity;
 $('calibrate').disabled=busy||!s.can_calibrate||s.calibration!==null||!!s.recording;$('label').disabled=busy||!csi||!!s.recording;$('record').disabled=busy||!csi||s.threshold===null||!!s.recording||!s.feature_ready;$('train').disabled=busy||!csi||!!s.recording||!s.counts.empty||Object.keys(s.counts).length<2;$('reset').disabled=busy||!csi||(!s.recording&&!Object.keys(s.counts).length);$('model').textContent=s.model?'Validated locally':s.report?'Validation not passed':'No model';$('trainInfo').textContent=demo?'Demo does not train or access Wi-Fi. Restart in live mode.':csi?'Three or more independent trials per activity. Use an empty baseline and at least one motion class. 5s preparation + 15s recording.':'RSSI mode detects generic RF changes. Activity labels and training require a compatible CSI capture.';
 $('counts').replaceChildren(...labels.map(l=>{let z=document.createElement('span');z.className='count'+((s.counts[l]||0)>=3?' done':'');z.textContent=`${pretty[l]||l} ${s.counts[l]||0}/3`;return z}));$('report').textContent=s.report?`Held-out trial balanced accuracy: ${(s.report.balanced_accuracy*100).toFixed(1)}% · ${s.report.passed?'threshold passed':'threshold not passed'}\n`+Object.entries(s.report.recall).map(([l,v])=>`${pretty[l]}: ${(v*100).toFixed(0)}% recall`).join(' · ')+'\nLocal trial validation only; not a guarantee of new-room or new-person accuracy.':'';if(s.margin!==null&&s.pose!=='none')$('sub').textContent+=' · separation '+(s.margin*100).toFixed(0)+'% (not probability)';graph('signalChart',s.history.map(h=>h.signal),'#6be7d7',null,'range1');graph('motionChart',s.history.map(h=>h.motion),'#8bb6ff',s.threshold,'range2');graph('csiChart',s.vector,'#a99cf3');
}
async function refresh(){try{let r=await fetch('/api/state',{cache:'no-store',signal:AbortSignal.timeout(1800)});if(!r.ok)throw Error('Sensor service unavailable');const data=await r.json();
let room=null;
if(data.mode==='rssi'){
 const result=await fetch('/api/room',{cache:'no-store',signal:AbortSignal.timeout(900)});
 if(!result.ok)throw Error('Room service unavailable');
 room=await result.json();
}
update(data,room)}catch(e){recentLevels.length=0;pose='none';lastHigh=-Infinity;$('liveReading').hidden=true;$('status').textContent='Local sensor disconnected';$('sub').textContent='No fresh data';$('stageNote').textContent='No fresh data';$('disturbanceCount').textContent='—';$('disturbances').textContent='Detection status unavailable';$('shiftDetail').hidden=true;$('rxActivity').hidden=true;$('rssiInputs').hidden=true;$('dot').className='dot';['calibrate','record','train','reset','label','startRange','stopRange','rssiProfile'].forEach(id=>$(id).disabled=true)}finally{setTimeout(refresh,document.hidden?600:110)}}
async function post(path,body={}){if(busy)return;busy=true;try{const r=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(15000)});const v=await r.json();if(!r.ok)throw Error(v.error||'Request failed');$('error').textContent=''}catch(e){$('error').textContent=e.message;alert(e.message)}finally{busy=false}}
$('calibrate').onclick=()=>{if(!state||!Object.keys(state.counts).length||confirm('Recalibration clears all training. Continue?'))post('calibrate')};$('record').onclick=()=>post('trial',{label:$('label').value});$('train').onclick=()=>post('train');$('reset').onclick=()=>{if(confirm('Clear recorded training trials?'))post('reset')};$('startRange').onclick=()=>{
 const distance=$('rangeDistance');
 if (!distance.reportValidity()) {
  distance.focus();
  return;
 }
 post('range-test',{distance:distance.valueAsNumber});
};
$('stopRange').onclick=()=>post('stop-range-test');
$('rssiProfile').onchange=()=>post('rssi-profile',{profile:$('rssiProfile').value});
refresh();
