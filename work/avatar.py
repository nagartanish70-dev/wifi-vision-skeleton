from pathlib import Path
p=Path('dashboard.html')
s=p.read_text().replace('<div class="stage"><div class="overlay">RF / ACTIVITY VISUALIZATION','''<div id="liveReading" hidden style="margin:10px 0;color:var(--cyan);font-variant-numeric:tabular-nums">
 <span id="rawLevel"></span>
 <div style="height:4px;background:#273849;margin-top:6px"><div id="pulse" style="height:100%;background:var(--cyan);width:0"></div></div>
</div>
<div class="stage"><div class="overlay" id="visualTitle">RF / ACTIVITY VISUALIZATION''')
s=s.replace("let pose='none', state=null", "let previousLevel=null, lastHigh=-Infinity, pose='none', state=null")
s=s.replace("const stale=Date.now()-lastFetch>2500","const stale=Date.now()-lastFetch>1200")
s=s.replace("function update(s){", "function update(s,room){")
assert "function update(s,room)" in s
i=s.index(" $('calibrate').disabled=busy")
s=s[:i]+""" const linked=s.mode==='rssi' && room?.trained;
 $('liveReading').hidden=s.mode!=='rssi' || !Number.isFinite(s.instant_signal) || s.age===null || s.age>1.2;
 if(!$('liveReading').hidden){
  const level=s.instant_signal;
  if(previousLevel!==level){
   const step=previousLevel===null?0:Math.abs(level-previousLevel);
   $('pulse').style.width=Math.min(100,step*10)+'%';
   previousLevel=level;
  }else if(s.age<.16) $('pulse').style.width='0';
  $('rawLevel').textContent='Live signal '+num(level)+' '+s.unit+' · '+Math.round(s.age*1000)+' ms old · bar shows raw changes';
 }else previousLevel=null;
 $('visualTitle').textContent=linked?'ROOM ALERT / ILLUSTRATIVE AVATAR':'RF / ACTIVITY VISUALIZATION';
 $('disturbanceLabel').textContent=linked?'Separate RF log · disturbances since calibration':'RF disturbances since calibration';
 if(linked){
  const fresh=room.ready && !room.error && s.age!==null && s.age<1.2;
  const testing=room.test?.running;
  const high=fresh && !testing && room.active && (room.quiet!=null ? room.last===0 : room.score>=room.threshold);
  if(high) lastHigh=performance.now();
  if(!fresh || testing || !room.active) lastHigh=-Infinity;
  const visible=performance.now()-lastHigh<350;
  pose=visible?'motion':'none';
  $('avatarLabel').textContent='Room alerts · '+room.count;
  $('dot').className='dot'+(visible?' active':'');
  $('status').textContent=!fresh?'Waiting for Wi-Fi':testing?'Room test in progress':visible?'Possible movement':room.armed===false?'Waiting for reference':'Watching for movement';
  $('sub').textContent=room.channel+' · '+num(room.score)+' / '+num(room.threshold)+' '+room.unit+' · '+(room.last==null?'No alerts yet':'Last alert '+room.last+'s ago');
  $('stageNote').textContent=visible?'ALERT ANIMATION · NO BODY TRACKING':'WAITING FOR A ROOM ALERT';
  $('changeMetric').textContent='Separate RF log · 3.5 s';
  $('thresholdNote').textContent='Separate RF log';
 }else lastHigh=-Infinity;
"""+s[i:]
s=s.replace('update(await r.json())','''const data=await r.json();
let room=null;
if(data.mode==='rssi'){
 const result=await fetch('/api/room',{cache:'no-store',signal:AbortSignal.timeout(900)});
 if(!result.ok)throw Error('Room service unavailable');
 room=await result.json();
}
update(data,room)''').replace("catch(e){pose='none';","catch(e){pose='none';lastHigh=-Infinity;$('liveReading').hidden=true;").replace('setTimeout(refresh,300)',"setTimeout(refresh,document.hidden?600:150)")
p.write_text(s)
