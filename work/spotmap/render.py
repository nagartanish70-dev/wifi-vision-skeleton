from pathlib import Path
import xml.etree.ElementTree as ET
import gi
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
h=Path('stage/walk_controls.html').read_text()
s=h[h.index('<svg xmlns='):h.index('</svg>')+6]
ET.fromstring(s)
s=s.replace(' <title',''' <style>.mapInk{color:#68efd5}.mapFlow{display:none}
#wcPins circle{fill:#102b39;stroke:#ffdf91;stroke-width:2.5}
#wcPins text{fill:#ffdf91;font-weight:800;font-size:21px}
</style>
 <title''',1).replace('class="mapArrow"', 'class="mapArrow" transform="rotate(180)"').replace('id="wcPins" visibility="hidden"','id="wcPins"')
s=s.replace('viewBox="0 0 660 432"', 'viewBox="0 0 660 554"').replace('height="432" rx="14"','height="554" rx="14"')
s=s.split('</svg>')[0]+'<path d="M20 436H640" stroke="#385564"/>'
import json,re
names=json.loads(re.search(r'const names=(.*);',h)[1])
for i,name in enumerate(names.values()):
 x=31+160*(i%4)
 y=467+52*(i//4)
 s+=f'<circle cx="{x}" cy="{y}" r="13" fill="#ffdf91"/><text x="{x}" y="{y+5}" text-anchor="middle" font-size="15" fill="#102430">{chr(65+i)}</text><text x="{x+18}" y="{y+5}" font-size="14">{name}</text>'
s+='</svg>'
ET.fromstring(s)
Path('spots.svg').write_text(s)
doc=Rsvg.Handle.new_from_data(s.replace('<svg ','<svg width="1320" height="1108" ',1).encode())
doc.get_pixbuf().savev('spots.png','png',[],[])
