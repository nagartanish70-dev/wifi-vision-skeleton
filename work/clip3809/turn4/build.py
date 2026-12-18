from pathlib import Path
import xml.etree.ElementTree as ET
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
h=Path('original.html').read_text()
a,b=h.index('<svg xmlns='),h.index(' <g id="wcChosenPoint"')
s=h[a:b]
def sub(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
def section(start,end,repl):
 global s
 i=s.index(start)
 j=s.index(end,i)
 s=s[:i]+repl+s[j:]
sub('then turn right to face the stairs down.', 'turn right by the plants and cross the flat space toward the wall. Turn right again to face down the stairs.')
sub('M65 310H308','M150 72V294Q150 310 166 310H308')
section('  <pattern id="wcStepsTile"', ' </defs>', '')
sub('M382 151V414H122V264H262V176H122V65H382V89','M382 151V370H98V138H199V65H382V89')
sub('M262 65H382V370H220V264H262Z','M262 65H382V370H98V264H262Z')
sub('M382 89V65H122V176H250M122 264V277M122 344V414H222','M382 89V65H199V138M98 138V370H382')
sub('x="236" y="238"','x="239" y="239"')
section('  <rect x="137" y="81"', '  <text x="582"', '''  <rect x="207" y="82" width="66" height="63" rx="3" fill="#bed1d9"/>
  <path d="M220 82V145M233 82V145M246 82V145M259 82V145" stroke="#658191" stroke-width="3"/>
  <text x="240" y="165" text-anchor="middle" font-size="15" fill="#ccdfe8">Steps up</text>
  <path d="M211 182V262H264V182" stroke="#a9c6d4" stroke-width="4" fill="none"/>
  <g fill="#456173" stroke="#a9c6d4" stroke-width="1.8">
   <circle cx="211" cy="262" r="4"/><circle cx="211" cy="222" r="4"/><circle cx="211" cy="182" r="4"/>
   <circle cx="264" cy="262" r="4"/><circle cx="264" cy="222" r="4"/><circle cx="264" cy="182" r="4"/>
  </g>
''')
section('  <rect x="137" y="271"', '  <g transform="translate(219,37)"', '''  <rect x="110" y="142" width="80" height="122" rx="2" fill="url(#wcTreads)" stroke="#7394aa" stroke-width="2"/>
  <path d="M110 270h80" stroke="#a2c5d3" stroke-width="3" stroke-linecap="round"/>
  <g text-anchor="middle">
   <text x="49" y="196">Steps</text><text x="49" y="218">down</text>
   <text x="77" y="310" font-size="16" fill="#bed3df" transform="rotate(-90 77 310)">Wall</text>
  </g>
  <text x="237" y="294" text-anchor="middle" font-size="16" fill="#bcd4df">Flat stretch</text>
  <rect x="12" y="14" width="184" height="82" fill="#102937" stroke="#547d92" stroke-width="1.7" stroke-dasharray="5 5" rx="9"/>
  <g stroke-linecap="round" transform="translate(90 -238)">
   <rect x="39" y="278" width="42" height="14" rx="3" fill="#294759" stroke="#b2ced8" stroke-width="1.8"/>
   <path d="M42 278v-14m36 14v-14" stroke="#b2ced8" stroke-width="2"/>
   <path d="M47 285h2m4 0h2m-7-20q12-10 24 0m-19 5q7-6 14 0" stroke="#8de6c9" stroke-width="2.4" fill="none"/>
  </g>
  <text x="68" y="38" text-anchor="middle" font-size="17">Airtel</text>
  <text x="68" y="58" text-anchor="middle" font-size="17">router</text>
  <text x="68" y="80" text-anchor="middle" font-size="14" fill="#bad2dd">Downstairs</text>
''')
sub('M22 199H56','M197 398H219')
sub('x="66" y="204" font-size="16"','x="225" y="403" font-size="15"')
sub('M65 310H134','M150 72V142')
sub('M134 310H308','M150 142V294Q150 310 166 310H308')
sub('x="65" y="310"', 'x="150" y="72"')
sub('translate(174 310) rotate(0)','translate(150 198) rotate(90)')
sub('translate(273 310)','translate(237 310)')
sub('   <circle cx="324" cy="310"', '''   <circle cx="150" cy="310" r="16" fill="#092130" stroke="currentColor" stroke-width="3"/>
   <text x="150" y="316.5" fill="#e7faff" id="wcTurn4">4</text>
   <text x="150" y="354" fill="currentColor" id="wcTurnLabel4">Right</text>
   <circle cx="324" cy="310"''')
sub('x="20" y="35"', 'x="20" y="393"')
sub('x="20" y="56"', 'x="20" y="415"')
h=h[:a]+s+h[b:]
h=h.replace("back?['Right','Right','Left']:['Left','Left','Right']", "back?['Right','Right','Left','Left']:['Left','Left','Right','Right']").replace('String(back?3-i:i+1)','String(back?turns.length-i:i+1)')
h=h.replace('router:[65,310],base:[118,310],stairs:[174,310],landing:[244,310]','router:[150,72],base:[150,126],stairs:[150,198],landing:[237,310]')
h=h.replace('After the right turn by the plants, on level ground before the stairs down.', 'On the flat stretch between the two right turns by the stairs.').replace('Turn right by the plants. The stairs down are straight ahead.', '''Turn right by the plants and walk a short distance on the flat floor toward the wall.</span></div>
      <div><time>00:16</time><span>Turn right again at the top of the stairs. You now face the steps down, with the wall on your left.''').replace('turn left, right, then right into the PC room.', 'turn left at the top, left again by the plants, then right through the stairwell door and right into the PC room.')
Path('updated.html').write_text(h)
s+='</svg>'
ET.fromstring(s)
standalone=s.replace(' <title',' <style>.mapInk{color:#68efd5}.mapFlow{display:none}</style>\n <title',1).replace('class="mapArrow"', 'class="mapArrow" transform="rotate(180)"')
Path('map.svg').write_text(standalone)
doc=Rsvg.Handle.new_from_data(standalone.replace('<svg ','<svg width="1320" height="864" ',1).encode())
doc.get_pixbuf().savev('map.png','png',[],[])
