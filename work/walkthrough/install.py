from pathlib import Path
import xml.etree.ElementTree as ET
p=Path('../../outputs/WiFi_Vision_Skeleton/walk_controls.html')
s=Path('before.html').read_text()
assert p.read_text()==s
svg=Path('route.svg').read_text()
ET.fromstring(svg)
svg=svg.replace('</svg>', ''' <g id="wcChosenPoint" visibility="hidden" pointer-events="none">
  <circle r="15" fill="#091923" fill-opacity=".6" stroke="#ffe099" stroke-width="2.5"/>
  <circle r="5" fill="#ffe099"/>
 </g>
</svg>''')
a=s.index('     <svg viewBox="0 0 540 276"')
b=s.index('     </svg>',a)+len('     </svg>')
s=s[:a]+svg+s[b:]
s=s.replace('</style>', '''#wcPlan .mapFoot{line-height:1.5}
#wcPlan .mapFoot b{color:#ffdf9b;font-weight:600}
#wcPlan .walkthrough{margin-top:8px;border-top:1px solid #284857;padding-top:7px;line-height:1.5;font-size:13px}
#wcPlan .walkthrough summary{color:#98dece;font-weight:600;cursor:pointer}
#wcPlan .walkthrough div{display:grid;grid-template-columns:54px 1fr;gap:6px;margin-top:6px}
#wcPlan .walkthrough time{color:#a2d7ec;font-variant-numeric:tabular-nums}
#wcPlan .walkthrough small{font-size:12px;display:block;margin-top:8px}
#wcCoverage #spotGuide{display:block;color:#d8e9eb;margin-bottom:3px}
</style>''',1)
s=s.replace('The whole path lights up together. Wi-Fi cannot locate a person on these stairs.</div>', '''<b id="wcChosenNote"></b> Live activity lights the whole path. The dashed section is approximate.</div>
     <details class="walkthrough">
      <summary>Walkthrough landmarks · 47 s</summary>
      <div><time>00:00</time><span>Start at the PC desk.</span></div>
      <div><time>00:03</time><span>Exit the room and turn left onto the tiled terrace.</span></div>
      <div><time>00:05</time><span>Follow the wall to the stairwell door.</span></div>
      <div><time>00:09</time><span>Turn into the darker stairwell and head down.</span></div>
      <div><time>00:23</time><span>Downstairs router, identified in the narration.</span></div>
      <div><time>00:27</time><span>Start back upstairs.</span></div>
      <div><time>00:41</time><span>Exit onto the terrace and turn right along the wall.</span></div>
      <div><time>00:44</time><span>Enter the room and turn right toward the PC.</span></div>
      <small>Approximate video times. Wi-Fi readings are timed separately.</small>
     </details>''')
s=s.replace('Hallway','Terrace path').replace("let selected='door';","""let selected='hall';
 const pins={router:[76,311],base:[76,266],stairs:[76,196],landing:[164,131],hall:[302,131],door:[446,170]};
 const locations={
  router:'On the flat floor near the downstairs router.',
  base:'On level ground at the foot of the stairs.',
  stairs:'Use a flat intermediate platform only. Skip this if there is no safe platform.',
  landing:'On the flat area beside the stairwell door, away from the edge.',
  hall:'Halfway between the two doors, along the terrace wall.',
  door:'On the terrace just outside the PC room.'
 };
 function markSpot(key){
  const pin=el('wcChosenPoint'),point=pins[key];
  if(point)pin.setAttribute('transform','translate('+point.join(' ')+')');
  pin.setAttribute('visibility',point?'visible':'hidden');
  write('wcChosenNote',point?'Test spot · '+names[key]+'.':'');
 }""")
s=s.replace("  const plan=el('wcPlan');", """  const plan=el('wcPlan');
  markSpot(way||playing||priority||!usable?null:w.running?w.spot:selected);""")
s=s.replace("  write('wcSpotStart','Test '", "  write('spotGuide',locations[selected]);\n  write('wcSpotStart','Test '")
s=s.replace('Select your current spot. Stand still for 8 s, move locally for 8 s, then stop for 4 s. Use a flat area and keep your eyes on your path. The label comes from your selection.', '''<b id="spotGuide"></b>Stand still for 8 s, walk nearby for 8 s, then stand still for 4 s. Use level ground. The gold ring marks your selection, not a measured location.''')
s=s.replace('The gold ring marks your selection, not a measured location.', 'The gold ring marks your selection. Wi-Fi cannot pinpoint your location.')
s=s.replace("let tested=0;", "let tested=0;")
s=s.replace("selected=key;if(current)renderCoverage(current,blocked)", "selected=key;preview=null;if(current){renderCoverage(current,blocked);compare(current,blocked)}")
s=s.replace("const live=!offline && !blocked", "const live=!offline && !blocked")
s=s.replace(" if(!w){activity", " if(!w){activity")
s=s.replace("  renderCoverage(w,offline);", "  if(w.spot&&names[w.spot])selected=w.spot;\n  renderCoverage(w,offline);")
s=s.replace("  if(!w){activity", "  if(!w){activity")
p.write_text(s)
