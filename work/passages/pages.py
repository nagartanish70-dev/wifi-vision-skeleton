from pathlib import Path
def stars(s):
 return s.replace('   const fire=count!==null && room.count>count;\n   count=room.count;', '''   const value=room.walk?.compare?.passage?.count??room.count;
   const fire=count!==null && value>count;
   count=value;''')
def cut(s,a,b,insert):
 i=s.index(a);j=s.index(b,i)
 return s[:i]+insert+s[j:]
d=Path('../../work/passages/before')
s=stars((d/'dashboard.html').read_text())
s=cut(s,"  if(room.stairs){\n   pose=", "  $('changeMetric').textContent='Separate RF log", """  if(room.stairs){
   const b=room.walk?.compare?.passage;
   const radar=fresh&&room.link_match&&typeof stairUI!=='undefined'&&stairUI.activity;
   pose=radar?(radar.early?'motion':'stairs'):'none';
   $('roomTotal').textContent=b?.count??0;
   $('alertName').textContent='Wi-Fi bursts';
   $('dot').className='dot'+(radar?' active':'');
   $('visualTitle').textContent='STAIR ACTIVITY · BOTH WAYS';
   $('avatarLabel').textContent='Passage monitor';
   $('previewKey').textContent='Since monitor start · Possible passages';
   $('stageNote').textContent=radar?'ILLUSTRATIVE ACTIVITY · NO POSITION TRACKING':'WATCHING FOR ACTIVITY';
   $('status').textContent=!room.link_match?'Waiting for Airtel':!fresh?'Waiting for Wi-Fi':
    radar?(radar.hit?'Possible passage detected':radar.early?'Checking for movement':'Sustained activity'):
    !b?.ready?'Gathering fresh readings':b.quiet?'Signal settled':'Watching the stairs';
   $('sub').textContent=radar?'Signal changes alone cannot confirm a person.':
    b?.age==null?'No bursts this session':'Last burst '+b.age+' s ago';
  }
""")
s=s.replace('!stairSignal?.guided&&','!stairSignal&&').replace("room.stairs?'Main route matches':'Room alerts'","room.stairs?'Wi-Fi bursts':'Room alerts'")
Path('dashboard.html').write_text(s)
s=stars((d/'room.html').read_text())
s=cut(s," if(s.stairs){\n  tag=", " byId('action').hidden", """ const passage=s.stairs?s.walk?.compare?.passage:null;
 const radar=s.stairs&&ready&&s.link_match&&typeof stairUI!=='undefined'&&stairUI.activity;
 if(s.stairs){
  tag='Stair activity · Both ways';
  title=!s.link_match?'Waiting for Airtel':!ready?'Waiting for Wi-Fi':
   radar?(radar.hit?'Possible passage detected':radar.early?'Checking for movement':'Sustained activity'):
   !passage?.ready?'Gathering fresh readings':passage.quiet?'Signal settled':'Watching the stairs';
  hint=radar?'A burst can also come from other Wi-Fi activity.':'Watching for sustained beacon changes followed by a slowdown.';
 }
""")
s=s.replace(":s.active||radar?'walk':'';",":(s.stairs?radar:s.active)?'walk':'';")
s=cut(s," if(s.stairs){\n   byId('metric')"," byId('count').textContent=s.count;", """ if(passage){
   byId('metric').textContent='Beacon changes';
   byId('score').textContent=passage.rate==null?'Gathering readings':passage.rate+'%';
   byId('channel').textContent='8-second average';
   byId('limit').textContent='Last 60 seconds';
   byId('eventsTitle').textContent='Wi-Fi bursts this session';
   byId('rule').hidden=false;
   byId('rule').textContent='Each burst counts once. Checking for movement does not change the count.';
   byId('count').textContent=passage.count;
   byId('last').textContent=passage.age==null?'No bursts yet':'Last burst '+ageText(passage.age);
   byId('events').replaceChildren(...passage.events.map(([age,peak])=>{
    const li=document.createElement('li'),value=document.createElement('span');
    value.textContent=peak+'% peak';li.append(ageText(age),value);return li;
   }));
   byId('plot').setAttribute('aria-label','Share of fresh beacon readings that changed over time');
   plot({threshold:null,history:passage.history});
   return;
 }
""")
s=s.replace(" plot(s.stairs?{...s,threshold:null,history:s.history.map(([age,v])=>[age,v>=s.threshold?v:0])}:s);"," plot(s);")
Path('room.html').write_text(s)
p=Path('walk_controls.html')
s=p.read_text().replace("guided?routeTitle:'Current PC check'", "guided?'Current walk':'Current PC check'")
s=s.replace("const priority=!!activity;", "const priority=!!activity;").replace("  const usable=connected&&!w.error;", "  const usable=connected&&!w.error;")
s=s.replace("  const quiet=usable&&b.quiet", "  const quiet=usable&&b.quiet")
s=s.replace('signal=s;blocked=', 'signal=s;blocked=')
s=s.replace("  const auto=c.automatic??[];",'')
s=s.replace("  panel.dataset.idle=String(!w.running);","  panel.dataset.idle=String(!w.running);")
p.write_text(s)
p=Path('passage.py')
p.write_text(p.read_text().replace('if cooling and self.highlight and self.quiet_at is None', 'if cooling and t-self.last_hit>=6 and self.highlight and self.quiet_at is None'))
