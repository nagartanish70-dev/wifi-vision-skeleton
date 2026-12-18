from pathlib import Path
for file in ['room.html','dashboard.html']:
 p=Path(file);s=p.read_text()
 s=s.replace('</header>','''</header>
<div id="chairBox" hidden style="border:1px solid #385760;border-radius:14px;padding:14px 18px;margin:14px 0;background:#10232b">
 <div style="font-size:12px;letter-spacing:1.5px;color:#93c9c3">CHAIR POSITION · EXPERIMENTAL</div>
 <strong id="chairGuess" aria-live="polite" style="font-size:28px;color:#72e4cd">Uncertain</strong>
 <div id="chairNote" style="font-size:14px;color:#b8ccd3"></div>
</div>''',1)
 s=s.replace("'use strict';","""'use strict';
function showChair(room){
 const c=room?.chair, box=document.getElementById('chairBox');
 box.hidden=!c;
 if(!c) return null;
 const paused=room.test?.running || room.error || !c.ready || !c.trained;
 const guess=paused?'Uncertain':c.posture;
 const label=document.getElementById('chairGuess');
 if(label.textContent!==guess)label.textContent=guess;
 label.style.color=guess==='Uncertain'?'#ffce8b':'#72e4cd';
 document.getElementById('chairNote').textContent=(!c.trained?'Training inconclusive.':paused?'Waiting for this chair’s Wi-Fi setup.':'Hold position for about 6 seconds. An empty chair can also match.')+
  ' Check results · '+c.correct+' correct, '+c.uncertain+' uncertain, '+(c.checks-c.correct-c.uncertain)+' wrong.';
 return guess==='Sitting'?'sitting':guess==='Standing'?'still':null;
}
""",1)
 if file=='room.html':
  s=s.replace(' latest=s;',' latest=s;showChair(s);').replace("  byId('status').textContent='Monitor offline';","  showChair(null);byId('status').textContent='Monitor offline';")
 else:
  s=s.replace(" const linked=s.mode==='rssi'"," const chairPose=showChair(room);\n const linked=s.mode==='rssi'").replace("catch(e){recentLevels.length=0;","catch(e){showChair(null);recentLevels.length=0;")
  s=s.replace(" }else lastHigh=-Infinity;",""" }else lastHigh=-Infinity;
 if(chairPose && pose==='none' && s.age!==null && s.age<1.2){
  pose=chairPose;
  $('stageNote').textContent='CHAIR ESTIMATE · '+(pose==='still'?'STANDING':'SITTING');
  $('avatarLabel').textContent='Estimated posture';
 }""")
  s=s.replace(" bones.forEach((line,i)=>", """ if(p==='sitting' && state?.mode==='rssi'){
   P=[[156,80],[156,102],[156,116],[144,120],[168,120],[153,181],
      [143,157],[170,155],[181,174],[208,171],[201,183],[221,175],[201,242],[223,236]];
 }
 bones.forEach((line,i)=>""")
 p.write_text(s)
