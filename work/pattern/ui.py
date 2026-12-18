from pathlib import Path
p=Path('walk_controls.html')
s=p.read_text().replace('1.25fr 1fr 1.2fr 1.4fr','1.25fr 1fr 1.2fr 1fr 1.4fr')
s=s.replace('@media(max-width:720px){','''#wcBurst{padding:10px 12px;margin-bottom:12px;background:#102838;border:1px solid #33526a;border-radius:10px;color:#b8dfff;font-size:13px}
#wcBurst .burstLine{display:flex;align-items:center;gap:6px 12px;flex-wrap:wrap}
#wcBurst b{font-size:15px;color:#b8dfff}
#wcBurst #wcStatus{color:#f2faff;font-weight:650}
#wcBurst.on{background:#194569;border-color:#73c9ff}
#wcBurst #wcTotal{margin-left:auto}
#wcBurst .barTrack{height:5px;border-radius:4px;background:#071c29;margin:9px 0 6px;overflow:hidden}
#wcBar{display:block;height:100%;background:#78c6fc;transition:width .18s linear}
#wcBurst .burstNote{color:#b4ccd8;font-size:12px;line-height:1.5}
#wcRows .wcBlue{color:#95d6ff;font-weight:650}
@media(max-width:720px){''')
s=s.replace('grid-template-columns:1fr 1fr 1.08fr;gap:4px;font-size:13px','grid-template-columns:1.2fr 1fr 1.1fr 1fr;gap:5px;font-size:12px;overflow-wrap:anywhere').replace('grid-column:span 3','grid-column:span 4').replace(' #wcLatest{',' #wcBurst #wcTotal{width:100%;margin-left:0}\n #wcLatest{')
s=s.replace('  <details id="wcDetails">','''  <div id="wcBurst" hidden>
   <div class="burstLine">
    <b>Wi-Fi burst</b><span id="wcStatus"></span><span id="wcTotal"></span>
   </div>
   <div class="barTrack" aria-hidden="true"><span id="wcBar"></span></div>
   <div class="burstLine burstNote"><span id="wcRate"></span><span>Experimental · Other activity can trigger it. Direction unknown.</span></div>
  </div>
  <details id="wcDetails">''')
s=s.replace('The main alert is unchanged.', 'Burst looks for 8 seconds of quiet, 8 seconds of rapid beacon changes and 4 seconds of settling. Only Main triggers the upstairs alert.')
s=s.replace("+(last.replay?' (replay)':''):", "+(last.replay?' (replay)':'')+(last.passage?' · Burst '+burstText(last.passage)+(last.passage_replay?' (replay)':''):''):")
s=s.replace(' function history(c){',""" const burstText=hits=>hits.length?hitText(hits):'None';
 function history(c){""")
s=s.replace("cell(header,'Adaptive');","cell(header,'Adaptive');cell(header,'Burst');")
s=s.replace("   cell(item,r.reason", """   const burst=cell(item,r.passage?burstText(r.passage):'—',r.passage?.length?'wcBlue':'wcMuted');
   if(r.passage_replay)cell(burst,'Replay','wcReplay');
   cell(item,r.reason""")
s=s.replace("  show('wcAlt',c.relative_hits,c.relative_count,c.active);","""  show('wcAlt',c.relative_hits,c.relative_count,c.active);
  const b=c.passage;
  el('wcBurst').hidden=!b;
  if(!b)return;
  const connected=!offline&&!blocked;
  const active=connected&&b.active&&(!inTest||c.passage_hits.length>0);
  const rate=connected?b.rate:null;
  el('wcBurst').classList.toggle('on',!!active);
  el('wcStatus').textContent=!connected?'Disconnected':active?'Burst detected':b.rising?'Activity rising':!b.ready?'Collecting signal…':'Monitoring';
  const age=b.age===null?'':b.age<60?' · Last '+b.age+' s ago':' · Last '+Math.floor(b.age/60)+' min ago';
  el('wcTotal').textContent=inTest?'This test · '+burstText(c.passage_hits):
    b.count+' since start'+(connected?age:'');
  el('wcRate').textContent=rate===null?'Waiting for fresh beacons':rate+'% of readings changed in the last 8 s';
  el('wcBar').style.width=(rate??0)+'%';""")
p.write_text(s)
