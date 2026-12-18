from pathlib import Path
p=Path('walk_controls.html')
s=Path('../../work/timing/before/walk_controls.html').read_text()
s=s.replace(" const trialText=r=>r.estimate?guessName(r.estimate)", """ const timingText=e=>e?.timing?' · Timing '+guessName(e.timing)+(e.timing.weak&&e.timing.guess!=='unclear'?' (weak)':''):'';
 const combined=e=>'Shape '+guessName(e)+timingText(e);
 const mapNotes={
  conflict:'Estimates disagree. No direction shown.',
  weak:'Timing is weak. No direction shown.',
  timing:'Timing estimate only. Direction unverified.',
  shape:'Shape estimate only. Direction unverified.',
  both:'Both estimates agree. Direction unverified.',
  unclear:'Neither method found a clear direction.'
 };
 const trialText=r=>r.estimate?(r.estimate.timing?combined(r.estimate):guessName(r.estimate))""")
s=s.replace("predicted?'Wi-Fi estimate':playing?", """predicted?(trial?.map_source==='timing'?'Timing only':trial?.map_source==='both'?'Both agree':'Wi-Fi estimate'):playing?""")
s=s.replace("   const line=r=>r.stamp+' · '+guessName(r)+' ('+version(r)+')';", """   const line=r=>r.stamp+' · '+(r.timing?combined(r)+(r.map_source==='conflict'?' · Disagree':''):guessName(r)+' ('+version(r)+')');""")
s=s.replace("  const predicted=!w.running&&trial&&['up','down'].includes(trial.guess);", """  const arrow=trial?.map_guess??trial?.guess;
  const predicted=!w.running&&['up','down'].includes(arrow);""")
s=s.replace("trial?'Signal estimate '+version(c)+' · '+guessName(trial)", "trial?combined(trial)").replace("trial?'Experimental · Wi-Fi cannot confirm a person or location.'", "trial?(mapNotes[trial.map_source]??'Direction unverified.')")
s=s.replace("let tag='STAIR RADAR · LIVE · '+version(c);", "let tag='STAIR RADAR · LIVE · '+version(c)+(c.timing_method?' + TIMING':'');")
s=s.replace("hint='Direction estimated from beacon changes alone.';", "hint='Wi-Fi activity can have other causes.';")
s=s.replace("predicted?trial.guess==='down':down", "predicted?arrow==='down':down")
s=s.replace("currentGuess?'Signal estimate '+version(c)+' · '+guessName(currentGuess)", "currentGuess?combined(currentGuess)")
s=s.replace("   (r.outcome?' · '+outcome(r):''));", """   (r.timing_outcome?' · Shape '+r.outcome+' · Timing '+r.timing_outcome:r.outcome?' · '+outcome(r):''));""")
s=s.replace("""   const summary=count(stats)?score(stats)+' · '+results('Up',stats.up)+' / '+results('Down',stats.down):
    'No guided walks yet';
   write('wcValidation','Live direction checks · '+version(c)+' · '+summary+""", """   const summary=v=>count(v)?score(v)+' · '+results('Up',v.up)+' / '+results('Down',v.down):
    'No guided walks yet';
   write('wcValidation','Live direction checks · Shape '+version(c)+' · '+summary(stats)+
    (c.timing_validation?'\\nTiming · '+summary(c.timing_validation):'')+""")
s=s.replace('The experimental estimate uses beacon changes alone.', 'Shape compares how often beacons change. Timing checks when the biggest changes occur. Weak timing guesses count in the timing score but cannot trigger arrows alone. Opposite estimates suppress automatic arrows.')
p.write_text(s)
