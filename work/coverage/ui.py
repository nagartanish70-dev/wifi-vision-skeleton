from pathlib import Path
before=Path('../../work/coverage/before')
names={'router':'Router','base':'Stair base','stairs':'Stairway','landing':'Landing','hall':'Hallway','door':'Room door'}
s=(before/'walk_controls.html').read_text()
s=s.replace('</style>',"""#wcShort{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:5px 10px;border:1px solid #355763;border-radius:9px;background:#0d2633;padding:8px 10px;color:#c9e3ed;margin:10px 0}
#wcShort[data-on=true]{border-color:#ffe197;background:#382e20;color:#ffe197}
#wcShort b{font-size:14px}
#wcCoverage{border-top:1px solid #375664;padding:14px 0}
#wcCoverage .spotLine{display:flex;gap:10px;justify-content:space-between;align-items:center;flex-wrap:wrap;color:#d7edf4}
#wcCoverage .spotLine span{font-size:12px;color:#9cc3d1}
#wcPoints{display:grid;gap:6px;grid-template-columns:repeat(6,1fr);margin:10px 0}
#walkPanel #wcPoints button{min-width:0;min-height:54px;width:100%;background:#102734;color:#d9e9f0;border-radius:9px;border:1px solid #355562;font:600 13px system-ui;padding:7px 2px}
#walkPanel #wcPoints button[aria-pressed=true]{border-color:#70e3cb;box-shadow:inset 0 0 0 1px #70e3cb;background:#143c40}
#wcPoints span{display:block;font-size:11px;color:#9bbbc9;font-weight:500;margin-top:3px}
#wcPoints span[data-result=detected]{color:#8af0cb}
#wcPoints span[data-result=missed]{color:#ffcf85}
#walkPanel #wcSpotStart{width:auto;min-height:42px;padding:9px 14px;font-size:14px}
#wcCoverage .spotNote{flex:1 1 260px;font-size:13px;color:#a9c6d2;line-height:1.5}
#wcSpotLast{margin:8px 0;color:#c1ece5;font-size:14px}
@media(max-width:720px){#wcPoints{grid-template-columns:repeat(3,1fr)}#walkPanel #wcSpotStart{width:100%}}
</style>""")
s=s.replace('    <div id="wcSteps"', '''    <div id="wcShort"><b id="wcShortName">Short activity</b><span id="wcShortLast"></span></div>
    <div id="wcSteps"''')
s=s.replace('  <details id="wcDetails">','''  <div id="wcCoverage" hidden>
   <div class="spotLine"><b>Router to door · Spot checks</b><span id="wcProgress"></span></div>
   <div id="wcPoints" role="group" aria-label="Choose where you will move">'''+''.join(f'<button type="button" id="spot_{key}">{label}<span id="score_{key}"></span></button>' for key,label in names.items())+'''</div>
   <div class="spotLine"><div class="spotNote">Select your current spot. Stand still for 8 s, move locally for 8 s, then stop for 4 s. Use a flat area and keep your eyes on your path. The label comes from your selection.</div>
   <button type="button" id="wcSpotStart">Start spot check</button></div>
   <div id="wcSpotLast" role="status"></div>
  </div>
  <details id="wcDetails">''')
s=s.replace('experiments for comparison only. Replay uses saved samples.</div></div>', 'experiments for comparison only. Replay uses saved samples.</div>')
s=s.replace('  const early=usable&&b.early&&(!w.running||(inTest&&c.test_early));', '''  const short=b.short;
  const quick=usable&&short?.active&&(!w.running||inTest||(w.phase==='spot-move'&&w.elapsed>=3)||w.phase==='spot-finish');
  const early=quick||(usable&&b.early&&(!w.running||(inTest&&c.test_early)));
  el('wcShort').hidden=!short||!!playing;
  if(short){
   el('wcShort').dataset.on=String(!!quick);
   write('wcShortName',quick?'Short activity detected':'Short activity · 3 s');
   const ago=short.age==null?'':short.age<60?' · '+short.age+' s ago':' · '+Math.floor(short.age/60)+' min ago';
   write('wcShortLast',!usable?'Paused':short.count+' signals this session'+(quick?' · Now':ago));
  }''')
s=s.replace('activity={guided,down,hit:active,early:', 'activity={guided,down,hit:active,quick:quick&&!active&&!rising,early:')
s=s.replace("early:'Checking for movement',", "early:quick?'Possible movement':'Checking for movement',")
s=s.replace("early:'An initial signal change. Waiting for it to continue.',","early:quick?'A brief change in the Wi-Fi signal. A full passage is counted separately.':'An initial signal change. Waiting for it to continue.',")
s=s.replace("idle:'Watching both ways. A Wi-Fi burst can suggest movement anywhere along the route.'","idle:'Watching for short movements and full passages. Some spots may be outside signal coverage.'")
s=s.replace(" const el=id=>", " const el=id=>")
import json
s=s.replace(" function paint(w,offline=false){",""" const names="""+json.dumps(names)+""";
 let selected='door';
 const spotLabels={missed:'No short signal',detected:'Short activity detected',limited:'Missing readings · Retry',noisy:'Activity during baseline · Retry',stopped:'Stopped early'};
 function renderCoverage(w,offline){
  const data=w.coverage;
  el('wcCoverage').hidden=!data||w.running;
  if(!data||w.running)return;
  let tested=0;
  for(const key of Object.keys(names)){
   const result=data.points[key],button=el('spot_'+key);
   if(result.attempts)tested++;
   const pressed=String(selected===key);
   if(button.getAttribute('aria-pressed')!==pressed)button.setAttribute('aria-pressed',pressed);
   write('score_'+key,result.attempts?result.hits+'/'+result.attempts+' detected':result.last?'Retry':'Untested');
   el('score_'+key).dataset.result=result.last??'';
  }
  write('wcProgress',tested+' of 6 tested · Manual locations');
  write('wcSpotStart','Test '+names[selected].toLowerCase()+' · 20 s');
  el('wcSpotStart').disabled=offline||blocked||sending||signal?.coverage!=='ready';
  const r=data.last;
  write('wcSpotLast',r?names[r.spot]+' · '+spotLabels[r.status]+(r.status==='detected'?' at '+seconds(r.hit):''):'');
 }
 for(const key of Object.keys(names)){
  el('spot_'+key).onclick=()=>{selected=key;if(current)renderCoverage(current,blocked)};
 }
 el('wcSpotStart').onclick=()=>submitTest('spot-'+selected);
 function paint(w,offline=false){""")
s=s.replace("  const arriving=running&&", """  renderCoverage(w,offline);
  if(w.spot&&!offline&&!w.error){
   const moving=w.phase==='spot-move';
   write('walkHead','SPOT CHECK · '+names[w.spot].toUpperCase());
   write('walkCue',(moving?'Move here':w.phase==='spot-finish'?'Stop and hold still':'Stay still')+' · '+w.seconds+' s');
   write('walkTip',moving?'Take a few steps on level ground. Stay near this spot.':'This check saves automatically. Keep the route clear.');
  }
  const arriving=running&&""")
s=s.replace("w.error?'Retry save':running?'Stop & save'", "w.error?'Retry save':w.spot?'End early':running?'Stop & save'")
s=s.replace("if(current.running&&kind!=='walk')return;", "if(current.running&&kind!=='walk')return;")
Path('walk_controls.html').write_text(s)
for name in ['room.html','dashboard.html']:
 p=Path(name)
 p.write_text((before/name).read_text().replace("radar.early?'Checking for movement'", "radar.quick?'Possible movement':radar.early?'Checking for movement'"))
