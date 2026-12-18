<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>WiFi Vision / Skeleton</title>
<style>
:root{color-scheme:dark;--bg:#091018;--panel:#101b27;--line:#273849;--txt:#e6edf5;--muted:#9aaebe;--cyan:#6be7d7;--amber:#ffd08a}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.55 system-ui,sans-serif}main{max-width:1320px;margin:auto;padding:26px 22px 40px}header{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:20px}.brand{display:flex;gap:12px;align-items:center}.logo{width:40px;height:40px;border:1px solid #36796e;border-radius:12px;display:grid;place-items:center;color:var(--cyan);background:#102d30;font-size:25px}h1,h2,h3,p{margin:0}h1{font-size:22px;letter-spacing:-.6px}h2{font-size:16px;font-weight:650}h3{font-size:13px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted)}.muted,small{color:var(--muted)}.pill{border:1px solid var(--line);border-radius:99px;padding:5px 12px;font-weight:650;font-size:12px;white-space:nowrap}.mode-demo{color:var(--amber);border-color:#6a5233}.mode-live{color:var(--cyan);border-color:#34635c}.notice{padding:12px 14px;border:1px solid var(--line);border-radius:10px;margin-bottom:18px;color:var(--muted);background:#0f1923}.notice strong{color:var(--txt)}.layout{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,1fr);gap:16px}.panel{border:1px solid var(--line);background:var(--panel);border-radius:15px;min-width:0;padding:18px}.panel-head{display:flex;justify-content:space-between;gap:12px;align-items:center;margin-bottom:12px}.stage{height:335px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 45%,#122e39,#0a141d 70%);border:1px solid #213748;border-radius:12px}.stage svg{width:100%;height:100%;display:block}.stage .overlay{position:absolute;left:13px;top:12px;font:11px ui-monospace,monospace;letter-spacing:.06em;color:#9cb6c5}.stage .bottom{top:auto;bottom:11px;right:10px;left:10px;text-align:center}.status{margin-top:15px;display:flex;align-items:center;gap:10px}.dot{width:9px;height:9px;border-radius:50%;background:#8294a4}.dot.active{background:var(--cyan);box-shadow:0 0 12px #6be7d788}.big{font-size:24px;line-height:1.25;letter-spacing:-.5px;font-weight:650}.metrics{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin:16px 0 5px}.metric{border:1px solid var(--line);border-radius:10px;padding:10px;min-width:0}.metric b{display:block;font-size:20px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.metric small{font-size:11px}.chart{width:100%;height:120px;display:block;border-radius:8px;background:#0b1520;margin:5px 0 12px}.chartlabel{display:flex;justify-content:space-between;align-items:center;gap:8px}.legend{font-size:11px;color:var(--muted)}.controls{grid-column:1/-1;display:grid;grid-template-columns:1fr 1.25fr;gap:16px}.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}button,select{border:1px solid #3a5266;background:#182a3b;color:var(--txt);border-radius:8px;padding:9px 12px;font:inherit;cursor:pointer}button.primary{background:#79e6d0;color:#0a1c20;border-color:#79e6d0;font-weight:650}button:disabled,select:disabled{opacity:.4;cursor:default}button:focus-visible,select:focus-visible{outline:2px solid var(--cyan);outline-offset:2px}button:not(:disabled):hover{filter:brightness(1.15)}.training-note{margin:8px 0;color:var(--muted)}.countgrid{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}.count{font-size:12px;color:var(--muted);border:1px solid var(--line);padding:4px 8px;border-radius:7px}.count.done{color:var(--cyan);border-color:#37665e}.msg{padding:10px 12px;border-left:2px solid #578e8d;background:#0c1721;margin-top:10px;min-height:42px;color:var(--txt);overflow-wrap:anywhere}.error{color:var(--amber);min-height:0;margin-top:9px}.report{font-size:13px;white-space:pre-wrap;margin-top:10px;color:var(--muted)}footer{font-size:12px;color:var(--muted);margin-top:20px}#skeleton{display:none}#waiting{display:block}#sub{overflow-wrap:anywhere} @media(max-width:850px){main{padding:16px 12px}.layout,.controls{grid-template-columns:1fr}.stage{height:310px}.metrics{gap:5px}.panel{padding:14px}header{align-items:flex-start}.big{font-size:21px}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}

.disturbance-counter{display:flex;align-items:center;gap:16px;margin-bottom:12px;padding:10px 14px;background:#0b2228;border:1px solid #34635c;border-radius:10px}
#disturbanceCount{min-width:1.3em;font-size:40px;line-height:1.1;color:var(--cyan);font-variant-numeric:tabular-nums;text-align:center}
#disturbanceLabel{font-weight:650}
#shiftDetail{margin:0 0 12px}

#profileControls[hidden]{display:none}
#profileControls{align-items:center;margin-bottom:10px}
#rangePanel{border-top:1px solid var(--line);margin-top:16px;padding-top:14px}
#rangePanel .actions{align-items:center}
#rangeDistance{background:#0b1520;color:var(--txt);border:1px solid #3a5266;border-radius:8px;padding:8px;width:7em;font:inherit}
#rangeTime{font-variant-numeric:tabular-nums}
#rangeExport{color:var(--cyan)}

.event-log{margin:0 0 12px;border:1px solid var(--line);border-radius:8px;padding:8px 12px}
.event-log summary{cursor:pointer;font-weight:650}
.event-log ol{margin:8px 0;padding-left:20px}
.event-log li{margin:4px 0}
.event-log a{color:var(--cyan)}
#roomSummary{display:flex;gap:18px;align-items:center;padding:10px 15px;border:1px solid #34635c;background:#0b2228;border-radius:10px}
#roomSummary[hidden],#rfBlock[hidden]{display:none}
#roomTotal{font:600 40px/1.2 system-ui;color:var(--cyan)}
#previewKey{display:block;color:var(--amber)}
#skeleton.preview #bones{stroke:var(--amber)}
#skeleton.preview #head{stroke:var(--amber)}
#skeleton.preview #joints{fill:var(--amber)}
#skeleton.preview{opacity:.72}
#rfBlock{margin-top:12px}
</style></head><body><main>
<header><a id="roomLink" style="color:var(--cyan)" href="/" hidden>← Room monitor</a><div class="brand"><div class="logo" aria-hidden="true">⌁</div><div><h1>WiFi Vision / Skeleton</h1><small>Experimental radio sensing · local workspace</small></div></div><span class="pill" id="mode">Connecting</span></header>
<div id="chairBox" hidden style="border:1px solid #385760;border-radius:14px;padding:14px 18px;margin:14px 0;background:#10232b">
 <div style="font-size:12px;letter-spacing:1.5px;color:#93c9c3">CHAIR POSITION · EXPERIMENTAL</div>
 <strong id="chairGuess" aria-live="polite" style="font-size:28px;color:#72e4cd">Uncertain</strong>
 <a href="/chair" style="display:inline-block;margin:6px 14px;padding:8px 13px;border-radius:9px;background:#72e4cd;color:#082029;font-weight:700;text-decoration:none">Silent chair test</a>
 <div id="handNote" hidden style="font-size:16px;color:#83d9ef;margin:6px 0"></div>
 <div id="chairNote" style="font-size:14px;color:#b8ccd3"></div>
</div>
<div class="notice"><strong>What you are seeing:</strong> a template avatar driven by a radio activity estimate. It is not a measured human skeleton, location, camera view or verified person. Use only with consent.</div>
<div class="layout">
<section class="panel"><div class="panel-head"><h2>Activity avatar</h2><small id="avatarLabel">Waiting for sensor</small></div>
<div id="roomSummary" hidden><strong id="roomTotal">0</strong><div><b>Room alerts</b><small id="previewKey">Orange = checking · Teal = counted alert</small></div></div>
<div id="rfBlock"><div class="disturbance-counter">
  <strong id="disturbanceCount" aria-describedby="disturbanceLabel">—</strong>
  <div><div id="disturbanceLabel">RF disturbances since calibration</div>
  <small id="disturbances">Calibrate to start counting.</small></div>
</div>
<p id="shiftDetail" class="muted" hidden></p>
<details id="disturbanceLog" class="event-log" hidden>
  <summary>Disturbance log</summary>
  <small id="logStatus">Waiting for the first disturbance.</small>
  <ol id="eventRows"></ol>
  <a href="/api/disturbances.csv" download="wifi-disturbances.csv">Download disturbance CSV</a>
</details>
</div>
<div id="liveReading" hidden style="margin:10px 0;color:var(--cyan);font-variant-numeric:tabular-nums">
 <span id="rawLevel"></span>
 <div style="height:4px;background:#273849;margin-top:6px"><div id="pulse" style="height:100%;background:var(--cyan);width:0"></div></div>
</div>
<div class="stage"><div class="overlay" id="visualTitle">RF / ACTIVITY VISUALIZATION</div><svg id="stage" viewBox="0 0 360 330" role="img" aria-label="Illustrative animated skeleton"><defs><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#4a6b7e" stroke-opacity=".14" stroke-width="1"/></pattern><radialGradient id="glow"><stop offset="0" stop-color="#66e3d5" stop-opacity=".13"/><stop offset="1" stop-color="#66e3d5" stop-opacity="0"/></radialGradient></defs><rect width="360" height="330" fill="url(#grid)"/><circle cx="180" cy="164" r="140" fill="url(#glow)"/><g fill="none" stroke="#598d99" stroke-opacity=".24"><circle cx="180" cy="165" r="65"/><circle cx="180" cy="165" r="100"/><circle cx="180" cy="165" r="134"/><path d="M40 165H320M180 30V300" stroke-dasharray="3 6"/></g><ellipse cx="180" cy="285" rx="100" ry="16" stroke="#42606e" stroke-opacity=".4" fill="#09141f" fill-opacity=".6"/>
<g id="waiting" fill="#a9bcc9" text-anchor="middle"><circle cx="180" cy="155" r="20" fill="none" stroke="#6c8b9c" stroke-dasharray="4 4"/><circle cx="180" cy="155" r="4" fill="#6c8b9c"/><text x="180" y="200" font-size="13">No avatar displayed</text></g>
<g id="skeleton"><g id="bones" stroke="#6be7d7" stroke-width="5" stroke-linecap="round" fill="none"></g><g id="joints" fill="#b1fff0" stroke="#245e65" stroke-width="1.5"></g><circle id="head" r="16" fill="#102e37" stroke="#b1fff0" stroke-width="3"/></g></svg><div class="overlay bottom" id="stageNote">No spatial information is inferred</div></div>
<div class="status"><span class="dot" id="dot"></span><div><div class="big" id="status">Connecting to local sensor</div><small id="sub">Waiting for readings</small></div></div>
<div class="metrics"><div class="metric"><small>Signal level</small><b id="signal">—</b><small id="unit">—</small></div><div class="metric"><small>Change score</small><b id="motion">—</b><small id="changeMetric">Relative variation</small></div><div class="metric"><small>Quiet threshold</small><b id="threshold">—</b><small id="thresholdNote">Calibrated</small></div></div>
</section>
<section class="panel"><div class="panel-head"><h2>Radio telemetry</h2><small id="age">No data</small></div><div id="logSlot"></div><div class="chartlabel"><h3>Signal level</h3><span class="legend" id="range1">—</span></div><canvas class="chart" id="signalChart" aria-label="Recent signal values"></canvas><div class="chartlabel"><h3>Change score</h3><span class="legend" id="range2">—</span></div><canvas class="chart" id="motionChart" aria-label="Recent RF change values"></canvas><div class="chartlabel"><h3>CSI amplitude profile</h3><span class="legend" id="frames">—</span></div><canvas class="chart" id="csiChart" aria-label="CSI amplitude groups, not a room map"></canvas><small id="radioDetail">Awaiting hardware connection.</small><p><small id="rxActivity" hidden></small></p><p><small id="rssiInputs" hidden></small></p></section>
<div class="controls"><section class="panel"><div class="panel-head"><h2>01 / Calibrate and detect</h2></div><p class="muted">Keep your router and computer fixed. Leave the monitored area quiet during calibration. Then test movement. Recalibration clears training.</p><div class="actions"><button class="primary" id="calibrate" disabled>Calibrate quiet link</button></div><div class="msg" id="message" role="status">Waiting for usable data.</div><div id="error" class="error" role="alert"></div>
<div class="actions" id="profileControls" hidden>
  <label for="rssiProfile">Detection mode</label>
  <select id="rssiProfile">
    <option value="sensitive">Sensitive</option>
    <option value="strict">Strict</option>
  </select>
  <small>Changing mode recalibrates a live link.</small>
</div>
<div id="rangePanel" hidden>
  <h3>Range test</h3>
  <p class="muted">Mark a crossing point and measure how far it is from the router. Keep the router and PC fixed for all three rounds.</p>
  <div class="actions">
    <label for="rangeDistance">Distance from router (m)</label>
    <input id="rangeDistance" type="number" min="0.1" max="99" step="any" inputmode="decimal" required placeholder="e.g. 3">
    <button id="startRange" disabled>Start range test</button>
    <button id="stopRange" disabled>Stop</button>
  </div>
  <div class="msg" id="rangeResult" hidden>
    <strong id="rangePhase" role="status"></strong>
    <div id="rangeTime"></div>
    <div id="rangeSummary"></div>
    <a id="rangeExport" href="/api/range-test.csv" download="wifi-range-test.csv" hidden>Download test CSV</a>
  </div>
</div></section>
<section class="panel"><div class="panel-head"><h2>02 / Train activities</h2><small id="model">No model</small></div><p class="training-note" id="trainInfo">Live CSI required. Record empty and movement examples at least three times each. Five-second preparation, 15-second trial.</p><div class="actions"><select id="label" aria-label="Activity label" disabled><option value="empty">Empty sensing area</option><option value="still">Standing still</option><option value="walking">Walking</option><option value="jumping">Jumping</option><option value="running">Running</option><option value="sitting">Sitting still</option><option value="stairs">Climbing stairs</option></select><button id="record" disabled>Record trial</button><button class="primary" id="train" disabled>Validate &amp; train</button><button id="reset" disabled>Clear training</button></div><div class="countgrid" id="counts"></div><div class="report" id="report"></div></section></div></div>
<footer>Local-only · no camera, microphone, cloud, identity tracking or location estimation · Experimental; not a safety or security system. Training stays in memory until stop or reset.</footer></main>
<script>
'use strict';
function showChair(room){
 const c=room?.chair, box=document.getElementById('chairBox');
 box.hidden=!c;
 if(!c) return null;
 const paused=room.test?.running || room.error || !c.ready || !c.trained;
 const guess=paused?'Uncertain':c.posture;
 const label=document.getElementById('chairGuess');
 const title=!paused && c.pattern==='empty'?'No clear presence':guess==='Uncertain'?'Uncertain':'Likely '+guess.toLowerCase();
 if(label.textContent!==title)label.textContent=title;
 label.style.color=guess==='Uncertain'?'#ffce8b':'#72e4cd';
 const reason=!c.trained?'Training inconclusive.':paused?'Waiting for this chair’s Wi-Fi setup.':
   c.pattern==='returning'?'Collecting fresh readings after an empty-chair match.':
   c.pattern==='changing'?'Signal is changing. Waiting for it to settle.':
   c.pattern==='empty'?'Signal matches the empty-chair recording. Someone could still be there.':
   c.pattern==='unfamiliar'?'Signal does not clearly match the chair recordings.':
   c.pattern==='waiting'?'Waiting for four seconds of fresh Wi-Fi readings.':
   c.pattern==='flat'?'No variation · both postures can look the same.':
   c.pattern==='mixed'?'No clear match to the recorded postures.':
   c.pattern==='pairs'?'4-second Wi-Fi pattern · Compared with seated and standing examples. Experimental.':
   c.pattern==='pattern'?'4-second Wi-Fi pattern · Experimental · Standing is less reliable.':
   c.reason==='flat'?'Flat signal · Sitting and standing have produced identical readings.':
   c.reason==='checking'?(guess==='Uncertain'?'Waiting for a stable estimate.':'Checking a change · showing the last stable estimate.'):
   c.cutoff==null?'Hold position for about 6 seconds.':
   c.change==null?'Gathering signal readings…':
   c.change>3?'Large change detected. Hold still for five seconds.':
   (c.seconds||5)+'-second variation '+c.change.toFixed(2)+' dB · '+(guess==='Uncertain'?'Between the two patterns.':'Estimate only. An empty chair can also match.');
 const age=Number.isFinite(c.pattern_age_ms) && !paused ? ' · Latest reading '+c.pattern_age_ms+' ms ago' : '';
 document.getElementById('chairNote').textContent=reason+age;
 const hand=document.getElementById('handNote');
 hand.hidden=!c.hand || !!paused;
 hand.textContent=(c.hand_preview?'Hand preview · ':'')+(({checking:'Checking a possible raise…',right:'Possible right hand up · Experimental',other:'No right-hand match',unknown:'Hand position uncertain',paused:'Hand estimate paused · Seated test only',inconclusive:'Right hand · Calibration inconclusive'})[c.hand]||'');
 return guess==='Sitting'?'sitting':guess==='Standing'?'still':null;
}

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
 if(p==='sitting' && state?.mode==='rssi'){
   P=[[156,80],[156,102],[156,116],[144,120],[168,120],[153,181],
      [143,157],[170,155],[181,174],[208,171],[201,183],[221,175],[201,242],[223,236]];
   if(state.room?.chair?.hand==='right'){
     P[6]=[111,123];P[8]=[109,81];
   }
 }
 bones.forEach((line,i)=>{const [u,v]=edges[i];line.setAttribute('x1',P[u][0]);line.setAttribute('y1',P[u][1]);line.setAttribute('x2',P[v][0]);line.setAttribute('y2',P[v][1])});joints.forEach((c,i)=>{c.setAttribute('cx',P[i+1][0]);c.setAttribute('cy',P[i+1][1])});$('head').setAttribute('cx',P[0][0]);$('head').setAttribute('cy',P[0][1]);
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
 const chairPose=showChair(room);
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
 if(chairPose && s.age!==null && s.age<1.2){
  const activity=pose;
  $('skeleton').classList.remove('preview');
  pose=chairPose;
  $('stageNote').textContent='CHAIR ESTIMATE · '+(pose==='still'?'STANDING':'SITTING');
  $('avatarLabel').textContent=activity==='motion'?'Room alert · Chair estimate':activity==='preview'?'Checking signal · Chair estimate':'Estimated posture';
  $('visualTitle').textContent='CHAIR ESTIMATE · ILLUSTRATION';
  if(pose==='sitting' && room?.chair?.hand==='right'){
   $('stageNote').textContent='POSSIBLE RIGHT HAND UP · EXPERIMENTAL';
  }
  $('previewKey').textContent='Movement alerts are shown below the figure';
 }else if(room?.chair?.pattern && !room.test?.running){
  pose='none';
  $('skeleton').classList.remove('preview');
  $('stageNote').textContent=room.chair.pattern==='empty'?'EMPTY-CHAIR SIGNAL MATCH':'NO RELIABLE POSTURE';
  $('avatarLabel').textContent='No pose inferred';
  $('previewKey').textContent='Movement alerts are shown below';
 }
 $('calibrate').disabled=busy||!s.can_calibrate||s.calibration!==null||!!s.recording;$('label').disabled=busy||!csi||!!s.recording;$('record').disabled=busy||!csi||s.threshold===null||!!s.recording||!s.feature_ready;$('train').disabled=busy||!csi||!!s.recording||!s.counts.empty||Object.keys(s.counts).length<2;$('reset').disabled=busy||!csi||(!s.recording&&!Object.keys(s.counts).length);$('model').textContent=s.model?'Validated locally':s.report?'Validation not passed':'No model';$('trainInfo').textContent=demo?'Demo does not train or access Wi-Fi. Restart in live mode.':csi?'Three or more independent trials per activity. Use an empty baseline and at least one motion class. 5s preparation + 15s recording.':'RSSI mode detects generic RF changes. Activity labels and training require a compatible CSI capture.';
 $('counts').replaceChildren(...labels.map(l=>{let z=document.createElement('span');z.className='count'+((s.counts[l]||0)>=3?' done':'');z.textContent=`${pretty[l]||l} ${s.counts[l]||0}/3`;return z}));$('report').textContent=s.report?`Held-out trial balanced accuracy: ${(s.report.balanced_accuracy*100).toFixed(1)}% · ${s.report.passed?'threshold passed':'threshold not passed'}\n`+Object.entries(s.report.recall).map(([l,v])=>`${pretty[l]}: ${(v*100).toFixed(0)}% recall`).join(' · ')+'\nLocal trial validation only; not a guarantee of new-room or new-person accuracy.':'';if(s.margin!==null&&s.pose!=='none')$('sub').textContent+=' · separation '+(s.margin*100).toFixed(0)+'% (not probability)';graph('signalChart',s.history.map(h=>h.signal),'#6be7d7',null,'range1');graph('motionChart',s.history.map(h=>h.motion),'#8bb6ff',s.threshold,'range2');graph('csiChart',s.vector,'#a99cf3');
}
async function refresh(){try{let r=await fetch('/api/state',{cache:'no-store',signal:AbortSignal.timeout(1800)});if(!r.ok)throw Error('Sensor service unavailable');const data=await r.json();
const room=data.room||null;
update(data,room)}catch(e){showChair(null);recentLevels.length=0;pose='none';lastHigh=-Infinity;$('liveReading').hidden=true;$('status').textContent='Local sensor disconnected';$('sub').textContent='No fresh data';$('stageNote').textContent='No fresh data';$('disturbanceCount').textContent='—';$('disturbances').textContent='Detection status unavailable';$('shiftDetail').hidden=true;$('rxActivity').hidden=true;$('rssiInputs').hidden=true;$('dot').className='dot';['calibrate','record','train','reset','label','startRange','stopRange','rssiProfile'].forEach(id=>$(id).disabled=true)}finally{setTimeout(refresh,document.hidden?600:85)}}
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
</script></body></html>
