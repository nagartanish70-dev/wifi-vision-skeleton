from pathlib import Path
d=Path('../../work/passages')
def cut(s,a,b,insert=''):
 i=s.index(a);j=s.index(b,i)
 return s[:i]+insert+s[j:]
s=(d/'before/walk_controls.html').read_text()
s=cut(s,'#wcTrialBox{','#wcAuto{')
s=s.replace('</style>',(d/'css').read_text()+'</style>',1)
s=s.replace('   <div>\n    <div class="wcLine"><span id="wcModeTag"','   <div id="wcReadings">\n    <div class="wcLine"><span id="wcModeTag"')
s=s.replace('    <div id="wcLiveRate">','''    <div id="wcSteps" role="group" aria-label="Signal stages">
     <span id="wcStep1">Checking</span><span id="wcStep2">Sustained</span>
     <span id="wcStep3">Logged</span><span id="wcStep4">Settled</span>
    </div>
    <div id="wcLiveRate">''')
s=cut(s,'    <div id="wcTrialBox"','    <details id="wcAuto"')
s=s.replace('Recent automatic estimates · PC time · Unverified Wi-Fi activity','Latest five Wi-Fi bursts · PC time · Signal duration only')
s=s.replace('Approximate layout. Turns and positions are illustrative.', 'The whole path lights up together. Wi-Fi cannot locate a person on these stairs.')
s=s.replace('    <div class="wcSummary" id="wcSummary">','    <div class="wcSummary" id="wcSummary">')
i=s.index('  <div class="wcLive">');j=s.index('  <details id="wcDetails">',i)
live=s[i:j]
s=s[:i]+s[j:]
s=s.replace('   <div id="wcValidation">',live+'   <div id="wcValidation">')
s=cut(s,'   <div class="wcNote">Walks are','</div>', '''   <div class="wcNote">The live counter uses Wi-Fi bursts in either direction. Early cues are provisional. A burst requires a quiet baseline, sustained changes and a slowdown. Main, Adaptive and direction estimates are separate experiments for comparison only. Replay uses saved samples.</div>''')
s=cut(s,' const mapNotes={',' const trialText=')
s=cut(s,' function renderPlan(', '  const r=inTest?{seconds:',(d/'monitor.js').read_text())
s=s.replace("  el('wcSummary').hidden=!r;", "  el('wcSummary').hidden=!r||(!inTest&&!playing&&!!c.passages?.length);")
s=cut(s,'  const estimate=c.estimates?.[0];',"  write('wcSource'", "  el('wcGuess').hidden=true;\n")
s=cut(s,"     ' · Main '+hitText(r.main)","  el('wcReplay').hidden", "     ));\n")
s=cut(s,"  el('wcLatest').textContent=", '  const row=',"""  el('wcLatest').textContent=last?(last.pc?'PC check #'+last.number:walkName(last))+' · Burst '+burstText(last.passage??[]):'Your results will appear here';
""")
s=s.replace("  const running=w.running,prep=", "  panel.dataset.idle=String(!w.running);\n  const running=w.running,prep=")
s=s.replace("!running?'STAIR TEST · CHOOSE A DIRECTION'", "!running?'OPTIONAL GUIDED TEST'").replace("!running?'Ready to record'", "!running?'Record a walk'")
s=s.replace("!running?'At the PC, choose Walk downstairs. At the router, choose Walk upstairs.'", "!running?'Automatic monitoring is on. Use these buttons to label a walk.'")
# Keep replay available below the burst history without showing a stale test in the live readout.
s=s.replace('    <div class="wcSummary" id="wcSummary">','''    <div class="wcLine" id="wcReplayRow"><span id="wcSummaryName"></span><button type="button" id="wcReplay">Replay on radar</button></div>
    <div class="wcSummary" id="wcSummary">''')
s=cut(s,'     <div class="wcLine"><span id="wcSummaryName"', '     <div class="wcMetrics">')
s=s.replace("  if(!r)return;\n  const burst=", "  el('wcReplayRow').hidden=!r||(!inTest&&priority);\n  if(!r)return;\n  const burst=")
s=s.replace("walkName(r)+' · '+r.stamp", "'Last test · '+walkName(r)")
Path('walk_controls.html').write_text(s)
