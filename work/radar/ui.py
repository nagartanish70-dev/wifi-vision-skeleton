from pathlib import Path
folder=Path('../../work/radar')
s=(folder/'walk_controls.html').read_text()
a=s.index('#wcBurst{')
b=s.index(' #walkCompare .wcLive',a)
s=s[:a]+(folder/'styles').read_text()+'@media(max-width:720px){\n'+s[b:]
s=s.replace(' #wcBurst #wcTotal{width:100%;margin-left:0}\n','')
a=s.index('  <div id="wcBurst"')
b=s.index('  <details id="wcDetails"',a)
s=s[:a]+s[b:]
s=s.replace('  <div class="wcLive">',(folder/'panel').read_text()+'  <div class="wcLive">')
s=s.replace('Only Main triggers the upstairs alert.', 'The radar reacts to Wi-Fi bursts. The route animation follows the selected test direction. Only Main increments the route counter.')
s=s.replace(' function history(c){',(folder/'logic').read_text()+' function history(c){')
s=s.replace('  historyKey=key;',"""  historyKey=key;
  latestWalk=c.recent.find(r=>!r.pc)??null;""")
s=s.replace("   cell(item,r.reason+' · '+r.fresh+' updates','wcWhy');","""   const detail=cell(item,r.reason+' · '+r.fresh+' updates','wcWhy');
   detail.append(document.createElement('br'));
   cell(detail,'Rise '+seconds(r.rise)+(r.rise_replay?' (replay)':'')+
    (r.lead!=null?' · '+seconds(r.lead)+' before stop':'')+' · Gaps '+(r.gaps??'—'),'wcMuted');""")
s=s.replace("const hitText=hits=>hits.length?hits[0].toFixed(1)+' s'", "const hitText=hits=>hits.length?seconds(hits[0])")
a=s.index('  const b=c.passage;\n')
b=s.index(' function paint(',a)
s=s[:a]+'''  radar(w,c,!offline&&!blocked,inTest);
 }
'''+s[b:]
s=s.replace('if(!w){panel.hidden=true;','if(!w){activity=null;playing=null;panel.hidden=true;')
s=s.replace('return {update(s){','return {get activity(){return activity},update(s){')
s=s.replace('  if(!c)return;', '  if(!c){activity=null;playing=null;return}')
s=s.replace("let signal=null,historyKey=null,initialTotal=null;", "let signal=null,historyKey=null;")
s=s.replace(" const wantsCompact=matchMedia('(max-width:720px)').matches;\n",'').replace('  if(initialTotal===null)initialTotal=key;\n','').replace("  if(!wantsCompact && !current?.running && key===initialTotal)el('wcDetails').open=true;\n",'')
Path('walk_controls.html').write_text(s)
