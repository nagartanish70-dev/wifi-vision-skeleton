from pathlib import Path
p=Path('walk_controls.html')
s=p.read_text().replace('   <button type="button" id="pcCheck"', '''   <button type="button" id="atPC" hidden>At PC · Save ↑</button>
   <button type="button" id="atRouter" hidden>At router · Save ↓</button>
   <button type="button" id="pcCheck"''')
s=s.replace('</style>', '''#walkPanel #atRouter{background:#9ad7ff;color:#0b293d}
#walkPanel #wcGuess[data-wrong=true]{color:#ffca8a}
</style>''')
s=s.replace("  el('walkDelay').hidden=running;", """  const arriving=running&&w.phase==='walk'&&!w.error;
  btn.hidden=arriving;
  for(const id of ['atPC','atRouter']){
   el(id).hidden=!arriving;
   el(id).disabled=sending||offline;
  }
  if(arriving&&!offline)el('walkTip').textContent='Once safely at your destination, tap where you finished to stop and save.';
  el('walkDelay').hidden=running;""")
s=s.replace("  const down=running&&w.direction==='down';","  const down=running&&w.direction==='down';")
s=s.replace("Walk normally. Tap Stop & save on your phone once safely beside the router.", "Walk normally and stop safely beside the router.")
s=s.replace(" async function submitTest(kind){",""" el('atPC').onclick=()=>submitTest('walk','pc');
 el('atRouter').onclick=()=>submitTest('walk','router');
 async function submitTest(kind,arrival){
  if(arrival&&(!current?.running||current.phase!=='walk'))return;""")
s=s.replace('JSON.stringify({id,kind,delay:', 'JSON.stringify({id,kind,arrival,delay:')
s=s.replace(" const guessName=e=>",""" const outcome=r=>({correct:'Correct direction',wrong:'Wrong direction',unclear:'Unclear',missed:'No burst'})[r.outcome]??'';
 const guessName=e=>""")
s=s.replace("  write('wcGuess',inTest?", """  el('wcGuess').dataset.wrong=String(!inTest&&r.outcome==='wrong');
  write('wcGuess',inTest?""")
s=s.replace("   'Signal estimate · '+trialText(r)+(r.trial_replay?' (replay)':' (live)'));", """   (r.corrected?'Corrected route · ':'')+'Signal estimate · '+trialText(r)+(r.trial_replay?' (replay)':' (live)')+
   (r.outcome?' · '+outcome(r):''));""")
s=s.replace("   write('wcValidation',liveCount?'Live direction checks · '+results", """   const correct=stats.up.correct+stats.down.correct;
   write('wcValidation',liveCount?'Live direction checks · '+correct+'/'+liveCount+' correct · '+results""")
s=s.replace("   cell(item,hitText(r.main)", """   if(r.corrected)cell(name,' · Corrected route','wcReplay');
   if(r.outcome)cell(name,outcome(r),'wcEstimate');
   cell(item,hitText(r.main)""")
s=s.replace('The test label comes from your button.', 'The arrival button records the actual route. A reported correction takes priority over the original label.')
p.write_text(s)
