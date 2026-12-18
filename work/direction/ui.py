from pathlib import Path
p=Path('walk_controls.html')
s=p.read_text().replace('</style>',"""#wcTrialBox{border-left:3px solid #79c3ea;padding:5px 10px;margin-top:9px;background:#132e40;color:#d0e6f3;font-size:12px}
#wcTrialBox b{font-size:14px;color:#a8deff}
#wcTrialBox span{display:block;line-height:1.5}
#wcValidation{padding:10px 0;color:#c5dfeb;font-size:13px;border-top:1px solid #2c4753}
#wcGuess{font-size:13px;color:#b4deff;margin:6px 0;line-height:1.5}
#wcRows .wcEstimate{display:block;color:#a6d4ef;margin-top:3px}
</style>""")
s=s.replace('    <div class="wcSummary"','''    <div id="wcTrialBox" hidden>
     <b id="wcTrialTitle"></b>
     <span id="wcTrialHint"></span>
    </div>
    <div class="wcSummary"''')
s=s.replace('     <div id="wcSource"', '     <div id="wcGuess"></div>\n     <div id="wcSource"')
s=s.replace('   <div id="wcRows">','   <div id="wcValidation"></div>\n   <div id="wcRows">')
s=s.replace('Direction comes from the selected button.', 'The test label comes from your button. The experimental estimate uses beacon changes alone. Other activity can look like a walk.')
s=s.replace('The route animation follows the selected test direction.', 'During a guided walk the animation follows the selected route. Outside tests a moving trace shows the experimental estimate.')
s=s.replace(' const walkName=r=>',""" const guessName=e=>({up:'↑ Upstairs',down:'↓ Downstairs',unclear:'Unclear'})[e?.guess]??'Unavailable';
 const trialText=r=>r.estimate?guessName(r.estimate)+' at '+seconds(r.estimate.seconds):r.passage?.length?'Insufficient data':'No burst';
 const walkName=r=>""")
s=s.replace("  const rate=usable?b.rate:null;", """  const eligible=usable&&(!w.running||(inTest&&c.passage_hits.length>0));
  const trial=eligible?b.trial?.current:null;
  const checking=eligible&&b.trial?.checking;
  const predicted=!w.running&&trial&&['up','down'].includes(trial.guess);
  el('wcTrialBox').hidden=!(trial||checking);
  write('wcTrialTitle',trial?'Signal estimate · '+guessName(trial):'Checking direction…');
  write('wcTrialHint',trial?'Experimental · Wi-Fi cannot confirm a person or location.':'Waiting for the signal to settle.');
  const rate=usable?b.rate:null;""")
s=s.replace("  const priority=!!activity||!!signal?.active;", "  const priority=!!activity||!!signal?.active||!!trial||!!checking;")
s=s.replace("  const routed=guided||!!playing;", """  if(predicted){
   state='hit';
   hint='Direction estimated from beacon changes alone.';
  }
  const routed=guided||!!playing||!!predicted;""")
s=s.replace("const descending=playing?latestWalk.direction==='down':down;", "const descending=playing?latestWalk.direction==='down':predicted?trial.guess==='down':down;")
s=s.replace("    state==='hit'?(routed?", "    predicted?(descending?'Possible downstairs movement':'Possible upstairs movement'):\n    state==='hit'?(routed?")
s=s.replace("  write('wcSource',inTest?", """  const estimate=c.estimates?.[0];
  const currentGuess=estimate&&estimate.burst===c.passage_hits[0]?estimate:null;
  write('wcGuess',inTest?(currentGuess?'Signal estimate · '+guessName(currentGuess)+' at '+seconds(currentGuess.seconds):''):
   'Signal estimate · '+trialText(r)+(r.trial_replay?' (replay)':' (live)'));
  write('wcSource',inTest?""")
s=s.replace("  host.replaceChildren();", """  const stats=c.validation;
  if(stats){
   const results=(label,v)=>label+' · '+v.correct+' correct · '+v.wrong+' wrong · '+v.unclear+' unclear · '+v.missed+' missed';
   const liveCount=Object.values(stats).flatMap(Object.values).reduce((sum,n)=>sum+n,0);
   write('wcValidation',liveCount?'Live direction checks · '+results('Up',stats.up)+' / '+results('Down',stats.down):
    'Live direction checks begin with the next walk. Replays are excluded.');
  }
  host.replaceChildren();""")
s=s.replace("   const detail=cell(item,r.reason", """   if(!r.pc)cell(burst,'Estimate · '+trialText(r)+(r.trial_replay?' (replay)':''),'wcEstimate');
   const detail=cell(item,r.reason""")
s=s.replace("if(r.passage_replay)cell(burst,'Replay','wcReplay');","if(r.passage_replay)cell(burst,'Replay','wcReplay');")
s=s.replace("  if(playing){\n   const t=", "  if(playing){\n   const t=")
p.write_text(s)
