import json
from pathlib import Path
spots=[
 ('door','Room door',532,178,'A · Just outside your room, facing the terrace. You can skip this repeat.'),
 ('hall','Terrace path',462,120,'B · After the first left, stop halfway along the terrace before the stairwell door.'),
 ('entry','Stairwell door',382,120,'C · Stay on the flat terrace just outside the second door, clear of the white steps.'),
 ('rail','Railing path',324,208,'D · After the second left, stop halfway along the straight path. Keep the railing on your right.'),
 ('plants','Plant corner',324,264,'E · Stop just before the right turn by the plants. Walk back and forth along the approach.'),
 ('flat','Flat stretch',228,310,'F · After turn 3, stay on the flat floor between the two right turns. Keep clear of the stair edge.'),
 ('base','Stair base',150,122,'G · Go down normally first. Stop on the clear, level floor beyond the last step.'),
 ('router','Router',150,72,'H · Stand on the open floor beside the downstairs Airtel router.')]
def read(name):
 return Path('before',name).read_text()
def save(name,content):
 Path('stage',name).write_text(content)
keys=tuple(k for k,*_ in spots)
m=read('short_motion.py').replace("SPOTS = ('router','base','stairs','landing','hall','door')",f'''# Ordered from the room door to the router. Never reassign an ambiguous old label.
SPOTS = {keys!r}
LEGACY_SPOTS = ('landing', 'stairs')''')
m=m.replace('        self.last=None\n        for path in sorted', '''        self.legacy={k:dict(attempts=0,hits=0,last=None) for k in LEGACY_SPOTS}
        self.last=None
        for path in sorted''').replace('        v=self.points[k]', '''        archive=k in LEGACY_SPOTS
        v=self.legacy[k] if archive else self.points[k]''').replace("        self.last=dict(spot=k", "        if archive:return\n        self.last=dict(spot=k").replace('self.points.items()},last=self.last)', '''self.points.items()},
                    legacy={k:dict(v) for k,v in self.legacy.items() if v['last']},
                    last=self.last)''')
save('short_motion.py',m)
s=read('walk_controls.html')
def sub(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
def section(start,end,repl):
 global s
 i=s.index(start)
 j=s.index(end,i)
 s=s[:i]+repl+s[j:]
sub('repeat(6,1fr);margin:10px 0','repeat(4,minmax(0,1fr));margin:10px 0')
sub('#wcPoints{grid-template-columns:repeat(3,1fr)}','#wcPoints{grid-template-columns:repeat(2,minmax(0,1fr))}')
sub('</style>','''#wcPins g{cursor:pointer}
#wcPins circle{fill:#0d2635;stroke:#c3dfed;stroke-width:2}
#wcPins text{fill:#e7f6ff;font-size:20px;font-weight:800}
#wcPins g[data-selected=true] circle{fill:#ffdf91;stroke:#071e2b;stroke-width:3}
#wcPins g[data-selected=true] text{fill:#102331}
#wcPins g:hover circle{stroke:#ffdf91}
#wcCoverage .spotActions{display:flex;flex-wrap:wrap;gap:8px}
#walkPanel #wcSpotNext{min-height:42px;min-width:0;font-size:14px;color:#b6dfe7;border:1px solid #466976;background:#102734;padding:9px 14px}
#wcSpotLast:not(:empty){border-left:3px solid #7bd6c2;padding-left:9px}
#wcLegacy,#wcSafe{font-size:12px;color:#b3ccd6;line-height:1.5;margin:7px 0 0}
#wcCoverage,#walkPanel{scroll-margin-top:16px}
@media(max-width:720px){#wcCoverage .spotActions,#walkPanel #wcSpotNext{width:100%}}
</style>''')
pins=[]
buttons=[]
for i,(key,name,x,y,guide) in enumerate(spots):
 letter=chr(65+i)
 pins.append(f'  <g id="pin_{key}" transform="translate({x} {y})"><title>{letter} · {name}</title><circle r="17"/><text y="7">{letter}</text></g>')
 buttons.append(f'    <button type="button" id="spot_{key}">{letter} · {name}<span id="score_{key}"></span></button>')
section(' <g id="wcChosenPoint"','</svg>', ''' <g id="wcPins" visibility="hidden" text-anchor="middle">
'''+'\n'.join(pins)+'''
 </g>
''')
sub('Live activity lights the whole path. The dashed route downstairs and distances are approximate.', 'Numbers show turns. Tap a letter to select a test spot. Gold marks your selection. Live activity lights the whole route. The dashed section is approximate.')
section('   <div class="spotLine"><b>Router','  <details id="wcDetails">','''   <div class="spotLine"><b>Room to router · Spot checks</b><span id="wcProgress"></span></div>
   <div id="wcPoints" role="group" aria-label="Choose a spot on the route">
'''+'\n'.join(buttons)+'''
   </div>
   <div id="wcSpotLast" role="status"></div>
   <div class="spotLine"><div class="spotNote"><b id="spotGuide"></b>Get there first. Tap Test, stay still for 8 s, walk nearby for 8 s, then stay still for 4 s. Each check saves automatically.</div>
    <div class="spotActions">
     <button type="button" id="wcSpotStart">Start spot check</button>
     <button type="button" id="wcSpotNext">Next spot</button>
    </div>
   </div>
   <div id="wcSafe">Use level ground only. Skip cramped spots. Between F and G, put the phone away and go downstairs normally. Use Walk downstairs for a separate full trip. Wi-Fi alone cannot locate you.</div>
   <div id="wcLegacy"></div>
  </div>
''')
sub('markSpot(way||playing||priority||!usable?null:w.running?w.spot:selected);','markSpot(way||playing||!usable||!w.coverage?null:w.running?w.spot:selected);')
section(' const names={',' const spotLabels=',f''' const names={json.dumps({k:n for k,n,*_ in spots})};
 const locations={json.dumps({k:g for k,n,x,y,g in spots},indent=2,ensure_ascii=False)};
'''+''' const order=Object.keys(names);
 let selected='hall',marked;
 const nextSpot=()=>order[order.indexOf(selected)+1];
 function markSpot(key){
  if(marked===key)return;
  marked=key;
  el('wcPins').setAttribute('visibility',key?'visible':'hidden');
  for(const k of order)el('pin_'+k).dataset.selected=String(k===key);
  write('wcChosenNote',key?'Selected · '+locations[key]:'');
 }
''')
section('  let tested=0;\n  for(const key of Object.keys(names))',' function paint(w,offline=false)', '''  let tested=0;
  for(const key of order){
   const result=data.points[key],button=el('spot_'+key);
   button.disabled=!result||sending;
   const pressed=String(selected===key);
   if(button.getAttribute('aria-pressed')!==pressed)button.setAttribute('aria-pressed',pressed);
   if(!result){write('score_'+key,'Unavailable');continue}
   if(result.attempts)tested++;
   write('score_'+key,result.attempts?result.hits+'/'+result.attempts+' detected':result.last?'Retry':'Untested');
   el('score_'+key).dataset.result=result.last??'';
  }
  write('wcProgress',tested+' of '+order.length+' tested · Manual locations');
  write('spotGuide',locations[selected]);
  write('wcSpotStart','Test '+names[selected].toLowerCase()+' · 20 s');
  el('wcSpotStart').disabled=offline||blocked||sending||!data.points[selected]||signal?.coverage!=='ready';
  const next=nextSpot();
  el('wcSpotNext').hidden=!next;
  el('wcSpotNext').disabled=sending;
  if(next)write('wcSpotNext','Next · '+locations[next][0]+' · '+names[next]);
  const r=data.last;
  write('wcSpotLast',r&&names[r.spot]?'Last check · '+names[r.spot]+' · '+spotLabels[r.status]+(r.status==='detected'?' at '+seconds(r.hit):''):'');
  const past=Object.entries(data.legacy||{}).map(([key,p])=>
   (key==='landing'?'Landing':'Stairway')+' · '+(p.attempts?p.hits+'/'+p.attempts+' detected':spotLabels[p.last]));
  write('wcLegacy',past.length?'Previous map · '+past.join(' · ')+' (kept separate)':'');
 }
 function chooseSpot(key){
  if(!key||!current||current.running||sending)return;
  selected=key;preview=null;playing=null;
  renderCoverage(current,blocked);
  selectMap(true);
 }
 for(const key of order){
  el('spot_'+key).onclick=()=>chooseSpot(key);
  el('pin_'+key).onclick=()=>{
   if(current?.running)return;
   chooseSpot(key);
   el('wcCoverage').scrollIntoView?.({block:'nearest'});
  };
 }
 el('wcSpotNext').onclick=()=>chooseSpot(nextSpot());
 el('wcSpotStart').onclick=()=>submitTest('spot-'+selected);
''')
sub('  current=w;panel.hidden=false;', '''  const wasSpot=current?.running&&current.spot;
  current=w;panel.hidden=false;''')
sub('  compare(w,offline);\n  const r=w.last;', '''  compare(w,offline);
  if(!wasSpot&&running&&w.spot)panel.scrollIntoView?.({block:'start'});
  if(wasSpot&&!running&&w.coverage)el('wcCoverage').scrollIntoView?.({block:'start'});
  const r=w.last;''')
sub("write('walkTip',moving?'Take a few steps on level ground. Stay near this spot.':'This check saves automatically. Keep the route clear.');", """write('walkTip',moving?'Walk back and forth nearby on level ground. Stay clear of steps.':
    w.phase==='spot-finish'?'Stay still until the result appears.':locations[w.spot]);""")
save('walk_controls.html',s)
