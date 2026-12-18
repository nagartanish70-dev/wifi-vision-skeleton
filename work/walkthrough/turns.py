from pathlib import Path
import xml.etree.ElementTree as ET
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
old=Path('route.svg').read_text()
svg=old[:old.index(' <title')].replace('560 390','660 432').replace('font-size="16"','font-size="18"')+''' <title id="wcHouseTitle">From the PC room to the stairs</title>
 <desc id="wcHouseDesc">Exit facing the open terrace. Turn left and walk, turn left again and walk, then turn right and go straight to the stairs. The downstairs route to the router is approximate.</desc>
'''+old[old.index(' <defs>'):old.index('  <path id="wcTrail"')]+'''  <path id="wcTrail" d="M65 310H308Q324 310 324 294V136Q324 120 340 120H516Q532 120 532 136V333" pathLength="100"/>
  <pattern id="wcStepsTile" width="13" height="70" patternUnits="userSpaceOnUse"><rect width="13" height="70" fill="#214359"/><path d="M1 0V70" stroke="#688ca1" stroke-width="2"/></pattern>
 </defs>
 <rect width="660" height="432" rx="14" fill="#081c29"/>
 <g stroke-linejoin="round">
  <path d="M16 16H644V178H382V414H122V244H263V178H16Z" fill="url(#wcTile)" stroke="#507686" stroke-width="2"/>
  <path d="M263 178V90H605V178H382V388H262V371H220V244H263Z" fill="#214956" opacity=".8"/>
  <rect x="382" y="178" width="262" height="236" fill="#112e44" stroke="#537287" stroke-width="2"/>
  <path d="M382 414V178H496M568 178H644M222 244H122V414H222" stroke-width="6" stroke="#7896a7" fill="none"/>
  <path d="M496 178A72 72 0 0 0 568 250" stroke="#82a6ba" stroke-width="1.7" fill="none" stroke-dasharray="4 4"/>
  <path d="M568 178V250" stroke="#dda376" stroke-width="6" stroke-linecap="round"/>
  <g>
   <use xlink:href="#wcPlant" x="43" y="42"/><use xlink:href="#wcPlant" x="78" y="42"/>
   <use xlink:href="#wcPlant" x="613" y="42"/><use xlink:href="#wcPlant" x="577" y="42"/>
   <use xlink:href="#wcPlant" x="613" y="78"/>
  </g>
  <text x="337" y="52" font-size="25" text-anchor="middle">Open terrace</text>
  <text x="582" y="211">Door</text>
  <text x="402" y="209" font-size="19">PC room</text>
  <text x="402" y="232" font-size="14" letter-spacing="1.3" fill="#a1c5d5">FIRST FLOOR</text>
  <rect x="137" y="271" width="81" height="78" rx="2" fill="url(#wcStepsTile)" stroke="#7394aa" stroke-width="2"/>
  <path d="M137 262h81m-81 96h81" stroke="#a2c5d3" stroke-width="3" stroke-linecap="round"/>
  <text x="177" y="391" text-anchor="middle" font-size="20">Stairs</text>
  <rect x="13" y="244" width="95" height="170" fill="#102937" stroke="#547d92" stroke-width="1.7" stroke-dasharray="5 5" rx="9"/>
  <g stroke-linecap="round">
   <rect x="39" y="278" width="42" height="14" rx="3" fill="#294759" stroke="#b2ced8" stroke-width="1.8"/>
   <path d="M42 278v-14m36 14v-14" stroke="#b2ced8" stroke-width="2"/>
   <path d="M47 285h2m4 0h2m-7-20q12-10 24 0m-19 5q7-6 14 0" stroke="#8de6c9" stroke-width="2.4" fill="none"/>
  </g>
  <text x="60" y="353" text-anchor="middle" font-size="17">Airtel</text>
  <text x="60" y="375" text-anchor="middle" font-size="17">router</text>
  <text x="60" y="398" text-anchor="middle" font-size="13" fill="#bad2dd">Below</text>
  <g transform="translate(219,37)" stroke-linecap="round" stroke-linejoin="round">
'''+old[old.index('   <rect x="189" y="247"'):old.index('   <g transform="translate(324 304)')]+'''   <g transform="translate(313 334) rotate(-12)"><rect x="-16" y="-14" width="32" height="28" rx="7" fill="#294859" stroke="#7898ab"/><rect x="-15" y="10" width="30" height="7" rx="3" fill="#80a1aa"/></g>
  </g>
  <text x="458" y="387" text-anchor="middle">PC desk</text>
  <path d="M32 209H66" stroke="#9ebed3" stroke-width="3" stroke-dasharray="5 5"/>
  <text x="77" y="214" font-size="16" fill="#bad4df">Approximate route</text>
  <g fill="none" stroke-linecap="round">
   <use xlink:href="#wcTrail" stroke="#091c29" stroke-width="9"/>
   <g class="mapInk" stroke="currentColor" stroke-width="4">
    <path d="M65 310H134" stroke-dasharray="5 8"/>
    <path d="M134 310H308Q324 310 324 294V136Q324 120 340 120H516Q532 120 532 136V333"/>
   </g>
   <use xlink:href="#wcTrail" class="mapFlow" stroke="#fff" stroke-width="4"/>
   <g class="mapInk">
    <use xlink:href="#wcPin" x="65" y="310"/><use xlink:href="#wcPin" x="532" y="333"/>
    <g stroke="currentColor" stroke-width="4.5">
'''
for x,y,angle in [(174,310,0),(273,310,0),(324,214,-90),(429,120,0),(532,251,90)]:
 svg+=f'     <g transform="translate({x} {y}) rotate({angle})"><path class="mapArrow" d="M-6-7L2 0l-8 7"/></g>\n'
svg+='''    </g>
   </g>
  </g>
  <g text-anchor="middle" font-size="19" font-weight="700" class="mapInk">
'''
for i,(x,y,word,reverse) in enumerate([(532,120,'Left','Right'),(324,120,'Left','Right'),(324,310,'Right','Left')]):
 svg+=f'''   <circle cx="{x}" cy="{y}" r="16" fill="#092130" stroke="currentColor" stroke-width="3"/>
   <text x="{x}" y="{y+6.5}" fill="#e7faff" id="wcTurn{i+1}">{i+1}</text>
   <text x="{x}" y="{y-27 if i<2 else y+44}" fill="currentColor" id="wcTurnLabel{i+1}">{word}</text>
'''
svg+='''  </g>
 </g>
</svg>'''
ET.fromstring(svg)
Path('turns.svg').write_text(svg)
standalone=svg.replace(' <title',' <style>.mapInk{color:#68efd5}.mapFlow{display:none}</style>\n <title',1).replace('class="mapArrow"', 'class="mapArrow" transform="rotate(180)"')
standalone=standalone.replace('</svg>',''' <text x="34" y="107" fill="#8decd9" font-size="17" letter-spacing="1.4">FROM THE ROOM</text>
 <text x="34" y="142" font-size="17" fill="#c4dae6">Face the terrace first</text>
</svg>''')
out=Path('../../outputs/Router-to-room.svg')
out.write_text(standalone)
doc=Rsvg.Handle.new_from_data(standalone.replace('<svg ','<svg width="1320" height="864" ',1).encode())
doc.get_pixbuf().savev('../../outputs/Router-to-room.png','png',[],[])
