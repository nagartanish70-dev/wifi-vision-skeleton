from pathlib import Path
p=Path('dashboard.html')
s=p.read_text().replace('</style>','''#roomSummary{display:flex;gap:18px;align-items:center;padding:10px 15px;border:1px solid #34635c;background:#0b2228;border-radius:10px}
#roomSummary[hidden],#rfBlock[hidden]{display:none}
#roomTotal{font:600 40px/1.2 system-ui;color:var(--cyan)}
#previewKey{display:block;color:var(--amber)}
#skeleton.preview #bones{stroke:var(--amber)}
#skeleton.preview #head{stroke:var(--amber)}
#skeleton.preview #joints{fill:var(--amber)}
#skeleton.preview{opacity:.72}
#rfBlock{margin-top:12px}
</style>''')
a=s.index('<div class="disturbance-counter">')
b=s.index('<div id="liveReading"')
block=s[a:b]
s=s[:a]+'''<div id="roomSummary" hidden><strong id="roomTotal">0</strong><div><b>Room alerts</b><small id="previewKey">Amber preview · Teal alert</small></div></div>
<div id="rfBlock">'''+block+'''</div>
'''+s[b:]
s=s.replace('<h2>Radio telemetry</h2>', '<h2>Radio telemetry</h2>').replace('<div class="chartlabel"><h3>Signal level','<div id="logSlot"></div><div class="chartlabel"><h3>Signal level',1)
s=s.replace("if(p==='motion'){swing=Math.sin(t*4)*.35;arm=swing*16;b=Math.sin(t*4)*3}", """if(p==='motion'||p==='preview'){
  const wave=Math.sin(t*5), extent=p==='preview'?.25:.62;
  swing=wave*extent;arm=swing*26;b=Math.sin(t*10)*extent*4;
 }""")
i=s.index('function update(s,room)')
s=s[:i]+"""const recentLevels=[];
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
"""+s[i:]
s=s.replace(" const linked=s.mode==='rssi' && room?.trained;", """ const linked=s.mode==='rssi' && room?.trained;
 const preview=previewSignal(s,room);
 $('roomSummary').hidden=!linked;
 const logParent=linked?$('logSlot'):$('roomSummary').parentElement;
 if($('rfBlock').parentElement!==logParent){
  if(linked) logParent.append($('rfBlock'));
  else $('roomSummary').after($('rfBlock'));
 }
 $('skeleton').classList.remove('preview');""")
s=s.replace("  pose=visible?'motion':'none';","""  pose=visible?'motion':preview?'preview':'none';
  if(pose==='preview') $('skeleton').classList.add('preview');
  $('roomTotal').textContent=room.count;
  $('previewKey').textContent=room.channel==='Instant'?'Amber preview · Teal alert':'Teal alert';""")
s=s.replace("'Room alerts · '+room.count","room.channel+' · '+num(room.threshold)+' '+room.unit").replace("visible?'Possible movement':room.armed", "visible?'Possible movement':preview?'Checking signal change…':room.armed").replace(":'WAITING FOR A ROOM ALERT'",":preview?'SIGNAL PREVIEW · NOT COUNTED':'WAITING FOR A ROOM ALERT'")
s=s.replace('s.age*1000','s.age*1000').replace("setTimeout(refresh,document.hidden?600:150)","setTimeout(refresh,document.hidden?600:110)")
s=s.replace("catch(e){pose='none';lastHigh", "catch(e){recentLevels.length=0;pose='none';lastHigh")
p.write_text(s)
