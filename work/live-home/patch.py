from pathlib import Path
p=Path('walk_controls.html')
s=p.read_text()
def cut(a,b):
 global s
 i=s.index(a);j=s.index(b,i)
 part=s[i:j];s=s[:i]+s[j:]
 return part
header=cut('    <div class="wcLine"><span id="wcModeTag"', '    <div id="wcShort">')
chart=cut('    <section id="wcTimeline"', '    <details id="wcGradual">')
hero='''   <section id="wcOverview" aria-label="Stair radar overview">
    <div class="wcLine wcTopBar">
     <div class="wcBrand"><span class="wcLamp"></span> STAIR RADAR <span id="wcVersion"></span></div>
     <button type="button" id="wcJump">Walk tests ↓</button>
    </div>
'''+header+'''    <div id="wcLiveGrid">
     <div id="wcHistoryStrip">
      <div class="wcLine"><b>Recent alerts</b><span>PC time · includes past sessions</span></div>
      <div id="wcRecentLog"></div>
     </div>
'''+chart+'''    </div>
   </section>
'''
s=s.replace('   <div id="wcVisual">',hero+'   <div id="wcVisual">')
s=s.replace('    <div>Each bar shows the highest 3-second change rate that second. Green marks a counted burst. Blank gaps have no ready readings.</div>', '    <div>One bar per second · Blank gaps mean no data</div>')
s=s.replace('   <div id="wcReadings">','   <div id="wcReadings">')
s=s.replace('</style>','''/* Keep the live view first between tests and the cues first during a walk. */
#walkPanel[data-idle=true] #walkCompare{order:-3}
#walkPanel[data-idle=true] #wcBurst{align-items:start;row-gap:16px}
#wcOverview{grid-column:1/-1;grid-row:1;min-width:0;padding:0 0 14px;border-bottom:1px solid #36545e}
#wcBurst #wcOverview .wcTopBar{margin-bottom:14px}
#wcOverview .wcBrand{display:flex;align-items:center;gap:9px;font-size:13px;font-weight:800;color:#e5f7ff;letter-spacing:2px}
#wcVersion{font-size:12px;border:1px solid #416372;border-radius:6px;padding:2px 6px;color:#a9d7e4;letter-spacing:.5px}
#wcOverview .wcLamp{height:11px;width:11px;border-radius:50%;background:var(--signal);box-shadow:0 0 14px var(--signal)}
#wcBurst[data-state=idle] .wcLamp{background:#57dcf5;box-shadow:0 0 12px #46cbf8}
#wcBurst #wcJump{background:#163343;border:1px solid #3d6274;color:#bfe9f7;font:650 13px system-ui;padding:7px 12px;min-width:0;width:auto;min-height:36px;border-radius:9px}
#walkPanel:not([data-idle=true]) #wcJump{display:none}
#wcBurst #wcStatus{font-size:clamp(26px,4vw,44px);letter-spacing:-1px;line-height:1.1;font-weight:750;margin:0}
#wcBurst[data-state=idle] #wcStatus{color:#f1faff}
#wcBurst #wcHint{color:#b5cedb;font-size:14px}
#wcLiveGrid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;margin-top:16px}
#wcLiveGrid>#wcHistoryStrip,#wcLiveGrid>#wcTimeline{background:#081e2b;border:1px solid #294857;border-radius:12px;padding:13px;margin:0;min-width:0;font-size:12px}
#wcLiveGrid b{color:#edf9ff;font-size:14px}
#wcLiveGrid #wcTimeline svg{height:64px}
#wcRecentLog{margin-top:7px}
#wcRecentLog .alertRow{display:grid;grid-template-columns:1fr auto;gap:3px 8px;align-items:baseline;border-top:1px solid #203f4d;padding:7px 0}
#wcRecentLog .alertRow:last-child{padding-bottom:0}
#wcRecentLog .alertTime{font-variant-numeric:tabular-nums;font-size:16px;color:#e7f8ff;font-weight:650}
#wcRecentLog .alertRow:first-child .alertTime{color:#76efc5;font-size:20px}
#wcRecentLog .alertKind{grid-column:1/-1;color:#9bbecf}
#wcRecentLog .alertValue{color:#cbe9f7;font-weight:650}
#wcBurst[data-state=hit] #wcOverview,#wcBurst[data-state=early] #wcOverview,#wcBurst[data-state=rise] #wcOverview{border-color:var(--signal)}
@media(max-width:840px){
 #wcBurst #wcVisual{grid-row:2}
 #wcBurst #wcReadings{grid-row:3}
}
@media(max-width:680px){
 #wcLiveGrid{grid-template-columns:minmax(0,1fr)}
 #wcOverview .wcBrand{font-size:11px;letter-spacing:1px;gap:6px}
 #wcBurst #wcJump{font-size:12px;padding:6px 9px}
 #wcRecentLog .alertTime{font-size:14px}
 #wcRecentLog .alertRow:first-child .alertTime{font-size:16px}
}
</style>''',1)
s=s.replace(" let timelineKey='';",""" el('wcJump').onclick=()=>el('turnPanel').scrollIntoView?.({block:'start',behavior:'smooth'});
 let recentKey='';
 function recentAlerts(log,method){
  write('wcVersion',method?.split('-').pop()?.toUpperCase()||'');
  const items=log.slice(0,3),key=JSON.stringify(items);
  if(key===recentKey)return;
  recentKey=key;
  const host=el('wcRecentLog');
  host.replaceChildren();
  if(!items.length){host.textContent='No alerts recorded on this Wi-Fi link.';return}
  for(const item of items){
   const node=document.createElement('div');
   node.className='alertRow';
   for(const [cls,value] of [
    ['alertTime',item.stamp],
    ['alertValue',item.peak+'% peak'],
    ['alertKind',(item.followup?'Second burst during cooldown':item.guided?'Guided test':'Automatic alert')+' · '+seconds(item.duration)]
   ]){
    const span=document.createElement('span');
    span.className=cls;
    span.textContent=value;
    node.append(span);
   }
   host.append(node);
  }
 }
 let timelineKey='';""")
s=s.replace('  const log=c.passages??[];', '  const log=c.passages??[];\n  recentAlerts(log,b.method);')
s=s.replace("let tag=usable?'STAIR ACTIVITY · LIVE':'STAIR ACTIVITY · PAUSED';", "let tag=!usable?'PAUSED':!b.ready?'WARMING UP':guided?'LIVE · GUIDED WALK':'LIVE · AUTOMATIC';")
s=s.replace("idle:'Orange means possible movement. Green means a burst was counted.'", "idle:'Orange warns of possible movement. Green counts a Wi-Fi burst.'")
s=s.replace("hit:'Stair burst logged'", "hit:c.passages?.[0]?.followup?'Second burst detected':'Stair burst logged'")
s=s.replace("  write('wcTotal',total);","  write('wcTotal',total);")
p.write_text(s)
