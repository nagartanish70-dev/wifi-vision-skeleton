from pathlib import Path
def original(name):
    return (Path('../../work/descent')/name).read_text()
p=Path('walk_session.py')
s=original(p.name).replace("('walk','pc') or (kind=='pc'","('walk','down','pc') or (kind!='walk'").replace("        self.pc=kind=='pc'", """        self.pc=kind=='pc'
        self.direction=None if self.pc else 'down' if kind=='down' else 'up'""")
s=s.replace('        if self.running and self.pc:',"""        if self.running:info['direction']=self.direction
        if self.running and self.pc:""")
s=s.replace("label='pc-control' if self.pc else 'user-timed',link=model.link,", """direction=self.direction,link=model.link,
                      label='pc-control' if self.pc else 'downstairs' if self.direction=='down' else 'user-timed',""")
s=s.replace("prefix='pc-control' if self.pc else 'guided-stair'", "prefix='pc-control' if self.pc else 'guided-descent' if self.direction=='down' else 'guided-stair'")
p.write_text(s)
p=Path('walk_compare.py')
s=original(p.name).replace('        self.pc_total=0','        self.pc_total=0\n        self.down_total=0').replace("*folder.glob('pc-control-*.json')","*folder.glob('pc-control-*.json'),*folder.glob('guided-descent-*.json')")
s=s.replace('        number=self.pc_total+1 if pc else self.total-self.pc_total+1',"""        down=data.get('direction')=='down' or data.get('label')=='downstairs'
        direction=None if pc else 'down' if down else 'up'
        number=1+(self.pc_total if pc else self.down_total if down else self.total-self.pc_total-self.down_total)""")
s=s.replace('number=number,pc=pc,stamp=', 'number=number,pc=pc,direction=direction,stamp=').replace('        if pc:self.pc_total+=1','        if pc:self.pc_total+=1\n        elif down:self.down_total+=1')
p.write_text(s)
p=Path('walk_controls.html')
s=original(p.name)
s=s.replace('</style>',"""#walkPanel #walkDown{background:#9ad7ff;color:#0b293d}
#wcBurst[data-direction=down][data-guided=true]:is([data-state=rise],[data-state=hit]) .wcTravel{animation-direction:reverse}
@media(max-width:720px){
 #walkPanel .testButtons{display:grid;grid-template-columns:1fr 1fr;width:100%}
 #walkPanel #pcCheck,#walkPanel .testButtons button.stop{grid-column:1/-1;width:100%}
 #walkPanel .testButtons button{width:100%}
}
</style>""")
s=s.replace('Give me 45 extra seconds to get downstairs','Upstairs test only · Give me 45 s to get downstairs')
s=s.replace('   <button type="button" id="pcCheck"', '''   <button type="button" id="walkDown">Walk downstairs</button>
   <button type="button" id="pcCheck"''')
s=s.replace(' const seconds=v=>',""" const walkName=r=>(r.direction==='down'?'Downstairs #':'Upstairs #')+r.number;
 const seconds=v=>""")
s=s.replace("  const guided=inTest&&w.phase==='walk';","  const guided=inTest&&w.phase==='walk', down=w.direction==='down';")
s=s.replace('activity={guided,hit:','activity={guided,down,hit:').replace("guided?'Upstairs route selected", "guided?(down?'Downstairs':'Upstairs')+' route selected")
s=s.replace('playing?.number!==latestWalk?.number','playing?.walk!==latestWalk').replace('{number:latestWalk.number,start:', '{walk:latestWalk,start:')
s=s.replace("total='Walk #'+r.number+", "total=walkName(r)+").replace("hint='Saved upstairs walk", "hint='Saved '+(r.direction==='down'?'downstairs':'upstairs')+' walk")
s=s.replace('  const up=guided||!!playing;',"""  const routed=guided||!!playing;
  const descending=playing?latestWalk.direction==='down':down;
  box.dataset.direction=descending?'down':'up';
  const routeTitle=descending?'Downstairs walk':'Upstairs walk';""")
s=s.replace("(up?'Upstairs walk · ", "(routed?routeTitle+' · ").replace('box.dataset.guided=String(up)','box.dataset.guided=String(routed)')
s=s.replace("guided?'Current walk':'Current PC check'):'Last walk #'+r.number", "guided?routeTitle:'Current PC check'):walkName(r)")
s=s.replace("(last.pc?'PC check #':'Walk #')+last.number", "(last.pc?'PC check #'+last.number:walkName(last))").replace("(r.pc?'PC #':'Walk #')+r.number", "(r.pc?'PC #'+r.number:walkName(r))")
s=s.replace("Start beside the router. Stay still for 15 seconds, then walk upstairs.", "At the PC, choose Walk downstairs. At the router, choose Walk upstairs.")
s=s.replace("  el('walkHead').textContent=pc?'PC CHECK · NO WALKING':'STAIR TEST · DOWNSTAIRS → PC';", """  const down=running&&w.direction==='down';
  el('walkHead').textContent=pc?'PC CHECK · NO WALKING':!running?'STAIR TEST · CHOOSE A DIRECTION':down?'STAIR TEST · PC → DOWNSTAIRS':'STAIR TEST · DOWNSTAIRS → PC';
  el('walkDown').hidden=running;
  el('walkDown').disabled=offline||sending||blocked;
  if(down&&!offline&&!w.error){
   el('walkCue').textContent=(still?'Stay still · ':'Walk downstairs now · ')+w.seconds+' s';
   el('walkTip').textContent=still?'Stand beside the PC until the countdown ends.':'Walk normally. Tap Stop & save on your phone once safely beside the router.';
  }""")
s=s.replace("(w.saved||w.compare?.total)?'Start next walk':'Start walk'", "'Walk upstairs'")
s=s.replace(" el('pcCheck').onclick=", " el('walkDown').onclick=()=>submitTest('down');\n el('pcCheck').onclick=")
s=s.replace("  const action=current.running?'stop':'start',id=current.id;", """  const action=current.running?'stop':'start',id=current.id;
  if(current.running&&kind!=='walk')return;""")
s=s.replace('Walks are timed from “Walk now”.','Walks are timed from the end of the countdown. Direction comes from the selected button.')
p.write_text(s)
for name in ['dashboard.html','room.html']:
 s=original(name).replace("radar.guided?'Guided upstairs walk'", "radar.guided?(radar.down?'Guided downstairs walk':'Guided upstairs walk')").replace('The radar follows your selected upstairs route.','The radar follows your selected route.')
 s=s.replace("visible?'Possible upstairs approach'", "visible?(room.walk?.direction==='down'?'Main signal match':'Possible upstairs approach')")
 s=s.replace("   title=s.active?'Possible upstairs approach':title;", "   title=s.active?(s.walk?.direction==='down'?'Main signal match':'Possible upstairs approach'):title;")
 s=s.replace("   $('visualTitle').textContent='DOWNSTAIRS → FIRST FLOOR';", "   $('visualTitle').textContent=room.walk?.direction==='down'?'FIRST FLOOR → DOWNSTAIRS':'DOWNSTAIRS → FIRST FLOOR';")
 s=s.replace("  tag='Downstairs → first floor · Experimental';", "  tag=s.walk?.direction==='down'?'First floor → downstairs · Guided':'Downstairs → first floor · Experimental';")
 s=s.replace("visible?'POSSIBLE APPROACH · DIRECTION UNVERIFIED'", "visible?'SIGNAL MATCH · DIRECTION UNVERIFIED'")
 Path(name).write_text(s)
