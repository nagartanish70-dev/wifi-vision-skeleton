from pathlib import Path
import gi,cairo
gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg
s=Path('route.svg').read_text()
s=s.replace(' <title', ' <style>.mapInk{color:#67e7cb}.mapFlow{display:none}</style>\n <title',1)
out=Path('../../outputs/Router-to-room.svg')
out.write_text(s)
doc=Rsvg.Handle.new_from_data(s.replace("<svg ",'<svg width="1120" height="780" ',1).encode())
doc.get_pixbuf().savev('../../outputs/Router-to-room.png','png',[],[])
