from pathlib import Path
import xml.etree.ElementTree as ET
import gi,re
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
h=Path('original.html').read_text()
i,j=h.index('<svg xmlns='),h.index('</svg>')+6
old=h[i:j]
s=old[:old.index('  <path id="wcTrail"')].replace('660 432','660 354')
route="V216Q242 226 252 226H326Q336 226 336 216V110Q336 100 346 100H459Q469 100 469 110V297"
s+='''  <path id="wcTrail" d="M242 39ROUTE" pathLength="100"/>
 </defs>
 <rect width="660" height="354" rx="13" fill="#081c29"/>
 <path d="M375 80V14H642V146H375V120" fill="url(#wcTile)" stroke="#507686" stroke-width="2"/>
 <path d="M375 80V65H271V81H208V265H375V120" fill="#17404c" stroke="#557788" stroke-width="2"/>
 <path d="M375 146H642V335H375Z" fill="#112e44" stroke="#537287" stroke-width="2"/>
 <path d="M375 335V120M375 146H447M491 146H642M375 80V65H271M208 80V265H375" fill="none" stroke="#7896a7" stroke-width="4"/>
 <path d="M491 146A44 44 0 0 1 447 190M375 120A40 40 0 0 0 415 80" stroke-dasharray="3 3" stroke="#8caec2" fill="none"/>
 <path d="M447 146V190M375 80H415" stroke="#eab081" stroke-width="4" stroke-linecap="round"/>
 <use xlink:href="#wcPlant" transform="translate(615 42) scale(.8)"/>
 <use xlink:href="#wcPlant" transform="translate(615 71) scale(.8)"/>
 <text x="493" y="46" font-size="18" text-anchor="middle">Open terrace</text>
 <text x="361" y="37" font-size="14" text-anchor="end">Stairwell door</text>
 <path d="M362 33H375V65" fill="none" stroke="#98b7c8" stroke-width="1.5"/>
 <rect x="277" y="79" width="34" height="42" rx="1" fill="#b3c9d6"/>
 <path d="M285 79V121M294 79V121M303 79V121" stroke="#617f94" stroke-width="2"/>
 <path d="M277 135V199H305V135" fill="none" stroke="#a3bdc8" stroke-width="3"/>
 <use xlink:href="#wcPlant" transform="translate(291 186) scale(.72)"/>
 <rect x="216" y="82" width="52" height="117" fill="url(#wcTreads)" stroke="#7394aa" stroke-width="1.5"/>
 <path d="M216 202H268" stroke="#99bdcc" stroke-width="3"/>
 <g fill="#c0d7e2" font-size="17" text-anchor="end">
  <text x="166" y="141">Steps down</text>
  <path d="M174 135H209M174 226H207" fill="none" stroke="#7499a9" stroke-width="1.6"/>
  <text x="289" y="287" text-anchor="middle" font-size="15">Short turn</text>
 </g>
 <rect x="18" y="14" width="185" height="50" rx="7" fill="#102937" stroke="#628296" stroke-dasharray="4 4"/>
 <text x="33" y="36" font-size="16">Airtel router</text>
 <text x="33" y="55" font-size="14" fill="#abcbdc">Downstairs</text>
 <path d="M203 39H231" stroke="#7297a7" stroke-dasharray="4 4"/>
 <g transform="translate(133 -139) scale(.66)" stroke-linecap="round">
''' +old.split('  <g stroke-linecap="round" transform="translate(90 -238)">')[1].split('  <text x="68"')[0]+'''
 <text x="505" y="171" font-size="16">Room door</text>
 <text x="518" y="228" font-size="20">PC room</text>
 <g transform="translate(274 83) scale(.63)" stroke-linecap="round" stroke-linejoin="round">
''' +old.split('  <g transform="translate(219,37)" stroke-linecap="round" stroke-linejoin="round">')[1].split('  <text x="458"')[0]+'''
 <path d="M390 316H464" stroke="#547081"/>
 <text x="427" y="330" text-anchor="middle" fill="#c0d7e2" font-size="14">PC desk</text>
 <g fill="none" stroke-linecap="round">
  <use xlink:href="#wcTrail" stroke="#081c29" stroke-width="7"/>
  <g class="mapInk" stroke="currentColor" stroke-width="3.3">
   <path d="M242 39V82" stroke-dasharray="4 6"/>
   <path d="M242 82ROUTE"/>
  </g>
  <use xlink:href="#wcTrail" class="mapFlow" stroke="#fff" stroke-width="3"/>
  <g class="mapInk" stroke="currentColor" stroke-width="3.4">
   <use xlink:href="#wcPin" x="242" y="39"/><use xlink:href="#wcPin" x="469" y="297"/>
'''
s=s.replace('ROUTE',route).replace("translate(313 334)", "translate(348 330)")
for x,y,rot in [(242,146,90),(289,226,0),(336,156,-90),(410,100,0),(469,214,90)]:
 s+=f'   <g transform="translate({x} {y}) rotate({rot})"><path class="mapArrow" d="M-5-5L1 0l-6 5"/></g>\n'
s+='''  </g>
 </g>
 <g text-anchor="middle" font-size="16" font-weight="700" class="mapInk">
'''
for n,(x,y) in enumerate([(469,100),(336,100),(336,226),(242,226)],1):
 s+=f'''  <circle cx="{x}" cy="{y}" r="11.5" fill="#092130" stroke="currentColor" stroke-width="2.3"/>
  <text x="{x}" y="{y+5.5}" fill="#e7faff" id="wcTurn{n}">{n}</text>
  <text x="{x}" y="{y-19 if n<3 else y+31}" fill="currentColor" id="wcTurnLabel{n}">{'Left' if n<3 else 'Right'}</text>
'''
s+=''' </g>
 <text x="24" y="298" fill="#8decd9" font-size="16" letter-spacing="1.2" id="wcFrom">FROM THE ROOM</text>
 <text x="24" y="321" font-size="15" fill="#c4dae6" id="wcFromHint">Face the terrace first</text>
 <text x="351" y="320" text-anchor="end" font-size="15" fill="#9dbdcd">Not to scale</text>
 <g id="wcPins" visibility="hidden" text-anchor="middle">
'''
for idx,(key,x,y) in enumerate([('door',469,146),('hall',425,100),('entry',375,100),('rail',336,151),('plants',336,193),('flat',289,226),('base',242,78),('router',242,39)]):
 s+=f'  <g id="pin_{key}" transform="translate({x} {y})"><circle r="11"/><text y="5">{chr(65+idx)}</text></g>\n'
s+=' </g>\n</svg>'
s=s.replace('Short turn','Flat stretch').replace('M174 226H207','M289 270V239')
ET.fromstring(s)
h=h[:i]+s+h[j:]
h=h.replace('Numbers show turns. Tap a letter to select a test spot. Gold marks your selection. Live activity lights the whole route. The dashed section is approximate.', 'The numbers mark turns on one continuous walk. Live activity lights the whole route. The dashed section is approximate.')
h=h.replace('<div id="wcCoverage" hidden>', '<details id="wcCoverage" hidden>\n   <summary>Optional spot checks</summary>').replace('  </div>\n  <details id="wcDetails">','  </details>\n  <details id="wcDetails">')
h=h.replace('Room to router · Spot checks','Choose one open area').replace('Get there first. Tap Test, stay still for 8 s, walk nearby for 8 s, then stay still for 4 s.', 'Only test where there is space. Stay still for 8 s, walk nearby for 8 s, then stay still for 4 s.')
h=h.replace('markSpot(way||playing||!usable||!w.coverage?null:w.running?w.spot:selected);',"""markSpot(way||playing||!usable||!w.coverage?null:
    w.running?w.spot:el('wcCoverage').open?selected:null);""")
h=h.replace("const nextSpot=()=>", """el('wcCoverage').ontoggle=()=>{if(current)compare(current,blocked)};
 const nextSpot=()=>""")
h=h.replace('if(wasSpot&&!running&&w.coverage)el(\'wcCoverage\').scrollIntoView?.({block:\'start\'});',"""if(wasSpot&&!running&&w.coverage){
   el('wcCoverage').open=true;
   el('wcCoverage').scrollIntoView?.({block:'start'});
  }""")
h=h.replace('#wcPins g{cursor:pointer}', '''#wcCoverage summary{font-size:14px;font-weight:650;color:#b8d8dd;cursor:pointer;padding:4px 0}
#wcCoverage[open] summary{margin-bottom:12px}
#wcPins g:not([data-selected=true]){display:none}
#wcPins g{cursor:pointer}''').replace('#wcPins text{fill:#e7f6ff;font-size:20px;', '#wcPins text{fill:#e7f6ff;font-size:15px;')
h=h.replace("write('wcChosenNote',key?'Selected · '+locations[key]:'');","write('wcChosenNote',key?'Selected · '+names[key]+'.':'');")
h=h.replace("write('wcSpotLast',r&&names[r.spot]?", "write('wcSpotLast',r&&r.spot===selected&&names[r.spot]?")
Path('walk_controls.html').write_text(h)
stand=s.replace(' <title',' <style>.mapInk{color:#68efd5}.mapFlow{display:none}</style>\n <title',1).replace('class="mapArrow"','class="mapArrow" transform="rotate(180)"').split(' <g id="wcPins"')[0]+'</svg>'
def render(name,data):
 Path(name+'.svg').write_text(data)
 doc=Rsvg.Handle.new_from_data(data.replace('<svg ','<svg width="1320" height="708" ',1).encode())
 doc.get_pixbuf().savev(name+'.png','png',[],[])
render('route',stand)
