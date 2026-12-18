from pathlib import Path
d=Path('../../work/map')
src=(d/'before.html').read_text()
visual=(d/'visual.html').read_text()
# Reference the same line geometry for the shadow, main trace and highlight.
start=visual.index('       <path id="wcTrail"')
stop=visual.index('       <g class="mapInk">',start)
geometry=visual[start:stop].split(' d="',1)[1].split('"',1)[0]
visual=visual[:start]+f'''       <defs><path id="wcTrail" d="{geometry}" pathLength="100"/></defs>
       <use href="#wcTrail" fill="none" stroke="#071e2d" stroke-width="9"/>
       <use href="#wcTrail" fill="none" stroke="currentColor" stroke-width="3" class="mapInk"/>
       <use href="#wcTrail" class="mapFlow" fill="none" stroke="#fff" stroke-width="4.5"/>
'''+visual[stop:]
src=src.replace('</style>',(d/'map.css').read_text()+'</style>',1)
src=src.replace('   <div class="scope" aria-hidden="true">',visual+'    <div id="wcScope" class="scope" aria-hidden="true" hidden>')
src=src.replace('    </svg>\n   </div>','    </svg>\n    </div>\n   </div>',1)
src=src.replace(' function radar(', (d/'map.js').read_text()+' function radar(')
src=src.replace('  box.dataset.direction=', '  renderPlan(w,usable,priority,guided,predicted,descending,checking,trial);\n  box.dataset.direction=')
src=src.replace("  playing=playing?null:", "  preview=null;\n  playing=playing?null:")
Path('walk_controls.html').write_text(src)
