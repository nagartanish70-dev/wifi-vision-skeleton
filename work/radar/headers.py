from pathlib import Path
p=Path('dashboard.html')
s=Path('../../work/radar/dashboard.html').read_text()
a=s.index("   $('sub').textContent=!fresh || room.score")
b=s.index('\n  }',a)
s=s[:b]+"""
   const radar=typeof stairUI!=='undefined'&&stairUI.activity;
   if(radar&&fresh&&room.link_match){
    $('status').textContent=radar.hit?'Wi-Fi burst detected':'Activity rising';
    $('sub').textContent=(radar.guided?'Guided upstairs walk':'Direction unknown')+
      (visible?' · Main also matched':' · Experimental signal');
    $('dot').className='dot active';
    if(radar.guided){
     pose='stairs';
     $('stageNote').textContent='GUIDED ROUTE · ILLUSTRATIVE ANIMATION';
     $('avatarLabel').textContent=radar.hit?'Burst detected':'Checking activity';
    }else if(!visible){
     $('stageNote').textContent='WI-FI ACTIVITY · DIRECTION UNKNOWN';
    }
   }"""+s[b:]
p.write_text(s)
p=Path('room.html')
s=Path('../../work/radar/room.html').read_text()
a=s.index(" byId('action').hidden=!!s.stairs;")
s=s[:a]+""" const radar=s.stairs&&ready&&s.link_match&&typeof stairUI!=='undefined'&&stairUI.activity;
 if(radar){
  title=radar.hit?'Wi-Fi burst detected':'Activity rising';
  tag=radar.guided?'Guided upstairs walk':'Stair radar · Experimental';
  hint=(radar.guided?'The radar follows your selected upstairs route.':'The Wi-Fi signal alone cannot establish direction.')+
       (s.active?' Main also matched.':'');
 }
"""+s[a:]
s=s.replace(":s.active?'walk':'';",":s.active||radar?'walk':'';")
s=s.replace("byId('metric').textContent='Route status';","byId('metric').textContent='Main route status';")
p.write_text(s)
