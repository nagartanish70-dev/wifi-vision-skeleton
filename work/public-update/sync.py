from pathlib import Path
import re,json
src=Path('../WiFi_Vision_Skeleton')
dest=Path('app')
files='dashboard.html direction_trial.py evaluate_direction.py evaluate_passage.py evaluate_recovery.py passage.py phone_view.py room.html short_motion.py test_direction_trial.py test_gradual.py test_passage.py test_resumed.py test_short_motion.py test_turn_walk.py test_walk_compare.py test_walk_labels.py turn_walk.py vision.py walk_compare.py walk_controls.html walk_labels.py walk_session.py'.split()
def diagram():
    s='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 310" role="img" aria-labelledby="wcHouseTitle wcHouseDesc" font-family="system-ui, sans-serif" fill="#eaf5fc" font-weight="600">
 <title id="wcHouseTitle">Example route between the PC and the router</title>
 <desc id="wcHouseDesc">Pick four landmarks on the upper floor, numbered from the PC toward the stairs. The route lights up as a whole when the signal changes.</desc>
 <defs>
  <pattern id="wcGrid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M0 24V0H24" fill="none" stroke="#244351"/></pattern>
 </defs>
 <rect width="660" height="310" rx="14" fill="#081c29"/>
 <rect x="12" y="12" width="636" height="286" rx="10" fill="url(#wcGrid)"/>
 <g fill="#b8d6e1" font-size="17">
  <text x="29" y="45" letter-spacing="1.3">UPPER FLOOR</text>
  <text x="29" y="272" letter-spacing="1.3">LOWER FLOOR</text>
  <text x="382" y="45">Four checkpoints</text>
  <text x="222" y="184">Stairs</text>
  <text x="612" y="60" text-anchor="middle">PC</text>
  <text x="62" y="192" text-anchor="middle">Router</text>
 </g>
 <path d="M31 153H121M305 153H625" stroke="#4d6977" stroke-width="2" stroke-dasharray="6 7"/>
 <path d="M136 218H149V198H162V178H175V158H188V138H201V118H214V98H227" fill="none" stroke="#739aaf" stroke-width="4"/>
 <g class="mapInk" stroke="currentColor" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path id="wcTrail" d="M62 218H136L227 98H612" pathLength="100"/>
  <path class="mapFlow" d="M62 218H136L227 98H612" pathLength="100" stroke="#fff"/>
  <circle cx="62" cy="218" r="8" fill="#081c29"/>
  <circle cx="612" cy="98" r="8" fill="#081c29"/>
'''
    for x,y,a in [(104,218,0),(181.5,158,-53),(310,98,0),(405,98,0),(500,98,0),(582,98,0)]:
        s+=f'  <g transform="translate({x} {y}) rotate({a})"><path class="mapArrow" d="M-5-7L2 0l-7 7"/></g>\n'
    s+=' </g>\n <g class="mapInk" font-size="19" text-anchor="middle">\n'
    for i in range(1,5):
        x=645-95*i
        s+=f'  <circle cx="{x}" cy="98" r="17" fill="#112e44" stroke="currentColor" stroke-width="3"/><text x="{x}" y="105" id="wcTurn{i}">{i}</text>\n'
    s+=''' </g>
 <text id="wcFrom" x="315" y="226" fill="#80ebce" font-size="19">PC ↔ ROUTER</text>
 <text x="315" y="255" fill="#bad2dc" font-size="17">Illustrative route · No tracking</text>
 <g id="wcPins" visibility="hidden" text-anchor="middle">
'''
    for i,(k,x,y) in enumerate([('door',574,98),('hall',510,98),('entry',449,98),('rail',403,98),('plants',351,98),('flat',300,98),('base',136,218),('router',62,218)]):
        s+=f'  <g id="pin_{k}" transform="translate({x} {y})"><circle r="12"/><text y="5">{chr(65+i)}</text></g>\n'
    return s+' </g>\n</svg>'
for filename in files:
    s=(src/filename).read_text()
    s=s.replace('Waiting for Airtel','Waiting for the calibrated Wi-Fi')
    if filename.startswith('evaluate_'):
        s=s.replace('HISTORY.parent.parent/','HISTORY.parent/')
        s=s.replace('from pathlib import Path','from local_profiles import HISTORY, required_references')
        s=re.sub(r"HISTORY=Path\(.*\nREFERENCES=.*\n","",s)
        s=s.replace('from evaluate_recovery import HISTORY, REFERENCES, continuous, read','from local_profiles import required_references\nfrom evaluate_recovery import HISTORY, continuous, read')
        s=s.replace('from evaluate_recovery import read, HISTORY, REFERENCES, continuous','from local_profiles import required_references\nfrom evaluate_recovery import read, HISTORY, continuous')
        s=s.replace('REFERENCES','required_references()')
        s=s.replace('The saved walks and a recent automatic round trip informed the rule.', 'The rule was developed with recorded walks.')
    if filename=='walk_controls.html':
        i=s.index('<svg xmlns=')
        s=s[:i]+diagram()+s[s.index('</svg>',i)+6:]
        i=s.index('     <div class="mapFoot">')
        s=s[:i]+'''     <div class="mapFoot"><b id="wcChosenNote"></b> The same checkpoint numbers apply in both directions. Live activity lights the entire route.</div>
     <details class="walkthrough">
      <summary>Choose your checkpoints</summary>
      <div><b>1</b><span>Start near the PC. Wait for the countdown before walking.</span></div>
      <div><b>2–3</b><span>Choose two landmarks on level ground and use the same ones each time.</span></div>
      <div><b>4</b><span>Choose a point well before the stairs. Put the phone away for the descent.</span></div>
      <div><b>End</b><span>Save on level ground beside the router.</span></div>
     </details>'''+s[s.index('     </details>',i)+len('     </details>'):]
        i=s.index("   const back=way==='up';")
        s=s[:i]+"""   write('wcFrom',way==='up'?'ROUTER → PC':way==='down'?'PC → ROUTER':'PC ↔ ROUTER');
"""+s[s.index('  }\n  write(\'wcPlanMode\'',i):]
        s=s.replace('Start outside the room at turn 1.', 'Start near the PC at checkpoint 1.').replace('Face the terrace. Turn 1 starts automatically at zero. Mark turns only if safe.', 'Checkpoint 1 starts automatically at zero. Tap only if safe.')
        s=s[:s.index(' const turnTips=')]+""" const turnTips=[
  'Walk to checkpoint 2. Tap Mark 2 as you pass it, or skip.',
  'Continue to checkpoint 3. Tap Mark 3 if safe, or skip.',
  'Mark 4 on level ground well before the stairs. Put your phone away before descending.'
 ];
"""+s[s.index(" let turnReportKey="):]
        labels=['PC area','Approach','Checkpoint 2','Midpoint','Checkpoint 3','Before stairs','Stair base','Router']
        keys=['door','hall','entry','rail','plants','flat','base','router']
        loc=['Near your starting point by the PC.','Between checkpoints 1 and 2.','At the second landmark.','Between checkpoints 2 and 3.','At the third landmark.','Between checkpoints 3 and 4, away from the stairs.','On level ground beyond the last step.','Near the router on the lower floor.']
        s=s[:s.index(' const names=')]+' const names='+json.dumps(dict(zip(keys,labels)))+';\n const locations='+json.dumps({k:chr(65+i)+' · '+loc[i] for i,k in enumerate(keys)},ensure_ascii=False,indent=2)+';\n'+s[s.index(' const order=Object.keys(names)'):]
        for i,k in enumerate(keys):
            s=re.sub(f'(id="spot_{k}">)[^<]+',r'\g<1>'+chr(65+i)+' · '+labels[i],s)
        s=s.replace('Room to router','PC to router').replace('Room → Router','PC → Router')
    (dest/filename).write_text(s.rstrip()+'\n')
