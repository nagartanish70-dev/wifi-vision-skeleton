from pathlib import Path
import xml.etree.ElementTree as ET
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
s=Path('../walkthrough/turns.svg').read_text()
s=s[:s.index(' <desc')] + ''' <desc id="wcHouseDesc">Leave the PC room facing the terrace. Turn left and cross to the stairwell door. Turn left inside before the stairs going up. Follow the railing on your right, then turn right to face the stairs down. The router location below is approximate.</desc>
''' + s[s.index(' <defs>'):]
s=s[:s.index('  <path d="M16 16')] + '''  <path d="M382 16H644V178H382Z" fill="url(#wcTile)" stroke="#507686" stroke-width="2"/>
  <path d="M122 65H382V414H122V264H262V176H122Z" fill="#163743" stroke="#507686" stroke-width="2"/>
  <path d="M262 65H382V370H220V264H262Z" fill="#214956" opacity=".65"/>
  <rect x="382" y="178" width="262" height="236" fill="#112e44" stroke="#537287" stroke-width="2"/>
  <path d="M382 414V151M382 178H496M568 178H644M382 89V65H122V176H250M122 264V414H222" stroke-width="5" stroke="#7896a7" fill="none"/>
  <g stroke="#82a6ba" stroke-width="1.7" fill="none" stroke-dasharray="4 4">
   <path d="M568 178A72 72 0 0 1 496 250"/>
   <path d="M382 151A62 62 0 0 0 444 89"/>
  </g>
  <path d="M496 178V250M382 89H444" stroke="#dda376" stroke-width="5" stroke-linecap="round"/>
  <use xlink:href="#wcPlant" x="613" y="42"/><use xlink:href="#wcPlant" x="613" y="78"/>
  <use xlink:href="#wcPlant" x="236" y="238"/>
  <text x="508" y="50" font-size="21" text-anchor="middle">Open terrace</text>
  <text x="362" y="40" text-anchor="end" font-size="17">Stairwell door</text>
  <path d="M369 35H382V65" stroke="#95b9c9" fill="none" stroke-width="1.7"/>
  <rect x="137" y="81" width="112" height="78" rx="3" fill="#bed1d9"/>
  <path d="M151 81V159M165 81V159M179 81V159M193 81V159M207 81V159M221 81V159M235 81V159" stroke="#658191" stroke-width="3"/>
  <g text-anchor="middle">
   <text x="64" y="114" font-size="18">Steps up</text>
   <text x="64" y="137" font-size="15" fill="#aac4d4">Off route</text>
  </g>
  <g stroke-linecap="round" stroke="#a9c6d4">
   <path d="M137 262H261V170" stroke-width="4" fill="none"/>
   <path d="M201 230H210L210 262" fill="none" stroke-width="1.6"/>
   <g fill="#456173" stroke-width="1.8">
    <circle cx="137" cy="262" r="4"/><circle cx="179" cy="262" r="4"/>
    <circle cx="220" cy="262" r="4"/><circle cx="261" cy="262" r="4"/>
    <circle cx="261" cy="216" r="4"/><circle cx="261" cy="170" r="4"/>
   </g>
  </g>
  <text x="192" y="235" text-anchor="end" font-size="16" fill="#bcd4df">Railing</text>
''' + s[s.index('  <text x="582"'):]
s=s.replace('x="402"','x="394"').replace('letter-spacing="1.3"','letter-spacing=".6"').replace('>Stairs</text>','>Steps down</text>').replace('M137 262h81m-81 96h81','M137 358h81').replace('M32 209H66','M22 199H56').replace('x="77" y="214"','x="66" y="204"')
s=s.replace('</svg>',''' <text x="20" y="35" fill="#8decd9" font-size="16" letter-spacing="1.3" id="wcFrom">FROM THE ROOM</text>
 <text x="20" y="56" font-size="15" fill="#c4dae6" id="wcFromHint">Face the terrace first</text>
</svg>''')
s=s.replace('x="177" y="391" text-anchor="middle" font-size="20"','x="190" y="391" text-anchor="middle" font-size="18"').replace('M382 16H644V178H382Z','M382 89V16H644V178H382V151').replace('M122 65H382V414','M382 151V414').replace('V176H122Z','V176H122V65H382V89').replace('M122 264V414H222','M122 264V277M122 344V414H222')
ET.fromstring(s)
standalone=s.replace(' <title',' <style>.mapInk{color:#68efd5}.mapFlow{display:none}</style>\n <title',1).replace('class="mapArrow"', 'class="mapArrow" transform="rotate(180)"')
Path('map.svg').write_text(standalone)
doc=Rsvg.Handle.new_from_data(standalone.replace('<svg ','<svg width="1320" height="864" ',1).encode())
doc.get_pixbuf().savev('map.png','png',[],[])
h=Path('before.html').read_text()
h=h[:h.index('<svg xmlns=')]+s.split('</svg>')[0]+h[h.index(' <g id="wcChosenPoint"'):]
a=h.index('      <summary>Walkthrough')
h=h[:a]+'''      <summary>Walkthrough · Room to stairs</summary>
      <div><time>00:04</time><span>Step out of the PC room facing the open terrace.</span></div>
      <div><time>00:05</time><span>Turn left and walk along the terrace to the stairwell door.</span></div>
      <div><time>00:09</time><span>Turn left just inside the doorway, before the white steps going up.</span></div>
      <div><time>00:11</time><span>Walk straight with the metal railing on your right.</span></div>
      <div><time>00:14</time><span>Turn right by the plants. The stairs down are straight ahead.</span></div>
      <small>The clip ends at the top of the stairs. The map is schematic. For the return trip, turn left, right, then right into the PC room.</small>
''' +h[h.index('     </details>',a):]
h=h.replace('On the straight stretch between the first and second left turns after leaving your room.', 'On the terrace between the room door and the stairwell door.').replace('After the right turn, on level ground before the stairs.', 'After the right turn by the plants, on level ground before the stairs down.')
Path('after.html').write_text(h)
