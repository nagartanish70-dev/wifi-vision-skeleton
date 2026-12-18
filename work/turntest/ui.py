from pathlib import Path
s=Path('before/walk_controls.html').read_text()
css="""#turnPanel{order:-2;margin:0 0 14px;border-radius:12px;background:#0a202b;border:1px solid #376260;padding:14px 16px;line-height:1.45;font-size:14px}
#walkPanel[data-turns=true] .walkRow{display:none}
#turnPanel .turnHeader,#turnPanel .turnActions{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
#turnPanel .turnHeader div{flex:1 1 260px;color:#bcd6df}
#turnPanel b{color:#e6fbfa;font-size:16px;display:block}
#turnPanel #turnCue{font-size:clamp(20px,3vw,28px);line-height:1.25;margin:4px 0}
#turnPanel #turnTip{display:block;color:#cde4ea;min-height:3em}
#turnPanel .turnActions{margin-top:10px}
#turnPanel #turnMark{font-size:21px;min-height:66px;touch-action:manipulation;flex:1}
#turnPanel #turnSkip,#turnPanel #turnStop{background:#173445;color:#cbdee9;border:1px solid #507288;min-width:0;font-size:14px}
#turnPanel #turnSave{background:#a6d9ff;color:#062a38}
#turnPanel #turnMessage{color:#ffcf88;font-weight:600}
#turnPanel #turnReport{margin-top:12px;padding-top:10px;border-top:1px solid #39535d;color:#c8dce6}
#turnPanel #turnLegs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:10px 0}
#turnLegs div{padding:8px;border-radius:7px;background:#123341;font-size:13px}
#turnLegs b{font-variant-numeric:tabular-nums}
#turnPanel #turnNote{font-size:12px;color:#a9c7d3}
#turnPanel #turnTrack{letter-spacing:.3px;color:#8be4d1}
@media(max-width:620px){
 #turnPanel{padding:12px}
 #turnPanel #turnLegs{grid-template-columns:repeat(2,minmax(0,1fr))}
 #turnPanel #turnStart{width:100%}
 #turnPanel #turnMark,#turnPanel #turnSkip,#turnPanel #turnStop,#turnPanel #turnSave{min-width:0;width:auto;padding:10px 12px}
 #turnPanel #turnTip{min-height:4.5em}
}
"""
html=""" <section id="turnPanel" hidden aria-label="Timed route">
  <div class="turnHeader" id="turnIntro">
   <div><b>1 → 2 → 3 → 4 → Router</b>Start outside the room at turn 1. One walk, with optional taps on level ground. Put your phone away before the stairs.</div>
   <button type="button" id="turnStart">Start at 1</button>
  </div>
  <div id="turnRun" hidden>
   <div id="turnTrack"></div>
   <b id="turnCue"></b><span id="turnTip"></span>
   <div class="turnActions" id="turnActions">
    <button id="turnMark" type="button">Mark 2</button><button id="turnSkip" type="button">Skip</button>
   </div>
   <div class="turnActions">
    <button id="turnStop" type="button">End early</button>
    <button id="turnSave" type="button">At router · Save</button>
   </div>
  </div>
  <div id="turnMessage" role="status"></div>
  <div id="turnReport" hidden>
   <b id="turnSummary"></b>
   <div id="turnEvents"></div>
   <div id="turnLegs"></div>
   <div id="turnNote"></div>
  </div>
 </section>
"""
js=""" const checkpoints=['1','2','3','4','Router'];
 const turnTips=[
  'Turn left along the terrace. Mark 2 as you turn left inside the stairwell door.',
  'Follow the railing. Mark 3 at the right turn by the plants.',
  'Mark 4 on the flat floor before the stairs, only if safe. Put your phone away before descending.'
 ];
 let turnReportKey='';
 function turnReport(r){
  const key=JSON.stringify(r);
  if(key===turnReportKey)return;
  turnReportKey=key;
  write('turnSummary',(r.arrived?'Last turn walk · '+seconds(r.marks[4]):'Incomplete walk · No confirmed arrival')+' · '+r.stamp);
  const event=(label,time)=>{
   if(time==null)return label+' unavailable';
   const i=r.marks.findIndex((x,i)=>i>0&&x!=null&&time<=x);
   const span=i>0&&r.marks[i-1]!=null?' ('+checkpoints[i-1]+' → '+checkpoints[i]+')':'';
   return label+' '+seconds(time)+span;
  };
  write('turnEvents',event('First rise',r.rise)+' · '+event('Burst',r.burst)+(r.gaps||r.limited?' · Limited readings':''));
  const host=el('turnLegs');
  host.replaceChildren();
  r.legs.forEach((leg,i)=>{
   const tile=document.createElement('div'),value=document.createElement('b');
   value.textContent=leg?seconds(leg.seconds):'Unmarked';
   tile.append(checkpoints[i]+' → '+checkpoints[i+1],value,leg?.rate!=null?leg.rate+'% changed':leg?'Too few readings':'');
   host.append(tile);
  });
  write('turnNote',(r.baseline?.rate!=null?'Standing still · '+r.baseline.rate+'% changed. ':'')+
   'Percentages show changes between fresh beacon readings. Times use your taps. Signal decisions can lag behind movement.');
 }
 function paintTurns(w,offline){
  const active=Array.isArray(w.turn_times)&&w.running;
  const moving=active&&w.phase==='walk'&&!w.error;
  const count=active?w.turn_times.length:0;
  const locked=sending||offline;
  panel.dataset.turns=String(active);
  el('turnPanel').hidden=!w.compare||(w.running&&!active);
  el('turnIntro').hidden=active;
  el('turnRun').hidden=!active;
  el('turnStart').disabled=locked||blocked||signal?.coverage!=='ready';
  el('turnReport').hidden=active||!w.turn_report;
  if(!active&&w.turn_report)turnReport(w.turn_report);
  write('turnMessage',w.error||issue||(offline?'Reconnecting to PC…':blocked||signal?.coverage!=='ready'?'Waiting for Wi-Fi readings.':''));
  if(!active)return;
  const next=2+count;
  write('turnTrack',moving?'1 · Start'+w.turn_times.map((t,i)=>'   /   '+(i+2)+' · '+(t==null?'Skipped':seconds(t))).join(''):'TURN WALK · 1 → ROUTER');
  write('turnCue',w.error?'Retry saving':!moving?'Stay still at 1 · '+w.seconds+' s':next<=4?'Walk now · '+w.seconds+' s':'Continue to the router');
  write('turnTip',w.error?'The PC still has the recording.':!moving?'Face the terrace. Turn 1 starts automatically at zero. Mark turns only if safe.':
    next<=4?turnTips[count]:'Put the phone away while on the stairs. Tap Save once you are safely beside the router.');
  el('turnActions').hidden=!moving||next>4;
  write('turnMark','Mark '+next);
  el('turnMark').disabled=el('turnSkip').disabled=locked;
  el('turnSave').hidden=!moving;
  el('turnSave').disabled=el('turnStop').disabled=locked;
  write('turnStop',w.error?'Retry save':'End early');
 }
 el('turnStart').onclick=()=>submitTest('turns');
 el('turnMark').onclick=()=>submitTest('mark');
 el('turnSkip').onclick=()=>submitTest('skip');
 el('turnStop').onclick=()=>submitTest('walk');
 el('turnSave').onclick=()=>submitTest('walk','router');
"""
s=s.replace('</style>',css+'</style>',1).replace(' <div class="walkRow">',html+' <div class="walkRow">',1)
s=s.replace(' function paint(w,offline=false){',js+' function paint(w,offline=false){')
s=s.replace('  const wasSpot=', '  const wasTurn=!!current?.turn_times;\n  const wasSpot=')
s=s.replace('  if(!wasSpot&&running&&w.spot)',"""  paintTurns(w,offline);
  if(wasTurn!==!!w.turn_times)panel.scrollIntoView?.({block:'start'});
  if(!wasSpot&&running&&w.spot)""")
s=s.replace("""  const action=current.running?'stop':'start',id=current.id;
  if(current.running&&kind!=='walk')return;""","""  const marking=kind==='mark'||kind==='skip';
  if(marking&&(!current.turn_times||current.phase!=='walk'||current.turn_times.length>=3))return;
  const action=marking?'mark':current.running?'stop':'start',id=current.id;
  if(current.running&&kind!=='walk'&&!marking)return;
  const payload=marking?{id,turn:current.turn_times.length+2,skip:kind==='skip'}:
     {id,kind,arrival,delay:kind==='walk'&&el('walkPrep').checked?45:0};""")
s=s.replace("JSON.stringify({id,kind,arrival,delay:kind==='walk'&&el('walkPrep').checked?45:0})","JSON.stringify(payload)")
s=s.replace("   paint(data);","""   if(!marking||(current?.id===id&&current.turn_times.length<=data.turn_times.length))paint(data);""")
Path('stage/walk_controls.html').write_text(s)
