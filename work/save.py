from pathlib import Path
p=Path('vision.py')
s=p.read_text().replace("    lock=threading.RLock();", """    result_path=ROOT.parent/'chair-latest.json'
    lock=threading.RLock();""")
s=s.replace("            if self.path=='/api/room/trial' and room:", """            if self.path=='/api/chair/latest' and chair:
                with lock:
                    try:
                        saved=json.loads(result_path.read_text())
                        if saved['link']==chair.link:
                            return self.reply({k:saved[k] for k in ('answers','correct','uncertain','time')})
                    except (OSError,KeyError,ValueError,TypeError):
                        pass
                return self.reply({})
            if self.path=='/api/room/trial' and room:""")
s=s.replace("                    if self.path=='/api/room/start' and room:", """                    if self.path=='/api/chair/result' and chair:
                        result=chair.report(payload.get('stamps'))
                        result['time']=int(time.time())
                        temp=result_path.with_suffix('.tmp')
                        try:
                            temp.write_text(json.dumps(result))
                            temp.replace(result_path)
                        except OSError:
                            return self.reply({'error':'Could not save the chair result.'},500)
                        return self.reply({'ok':True,'answers':result['answers']})
                    elif self.path=='/api/room/start' and room:""")
p.write_text(s)
p=Path('chair.html');s=p.read_text().replace('answers=[],timer,seq=0','answers=[],stamps=[],seq=0')
s=s.replace('<button id="start"', '''<p id="saveInfo" role="status" style="font-size:15px;color:#b8cdd8">Results and signal readings save locally on this PC.</p>
<button id="start"''')
s=s.replace('function finish(){','''async function saveResult(){
 const id=++seq;
 el('saveInfo').textContent='Saving…';
 try{
  const r=await fetch('/api/chair/result',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({stamps}),signal:AbortSignal.timeout(4000)});
  const data=await r.json();
  if(id!==seq)return;
  if(!r.ok)throw Error(data.error||'Save failed');
  el('saveInfo').textContent='Saved on this PC · Results available after refresh';
 }catch(e){if(id===seq)el('saveInfo').textContent='Could not save this result. '+e.message}
}
async function restoreResult(){
 const id=seq;
 try{
  const data=await (await fetch('/api/chair/latest',{cache:'no-store'})).json();
  if(seq!==id || mode!=='idle'||data.answers?.length!==8)return;
  answers=data.answers;
  finish(true);
  el('phase').textContent='LAST SAVED TEST';
  el('saveInfo').textContent=new Date(data.time*1000).toLocaleString();
 }catch{}
}
function finish(saved=false){''')
s=s.replace(" el('start').textContent='Test again';controls();"," el('start').textContent='Test again';controls();if(!saved)saveResult();")
s=s.replace('if(index>=0)answers.push(latest.pose);','if(index>=0){answers.push(latest.pose);stamps.push(latest.sample)}')
s=s.replace("if(mode!=='paused'){answers=[];index=-1}","if(mode!=='paused'){seq++;answers=[];stamps=[];index=-1;el('saveInfo').textContent=''}")
s=s.replace("pose:c.posture","pose:c.posture,sample:c.sample")
s=s.replace('setInterval(tick,60);poll();','setInterval(tick,60);poll();restoreResult();')
p.write_text(s)
for filename in ['dashboard.html','room.html']:
 p=Path(filename);s=p.read_text().replace("const guess=paused?'Uncertain':c.posture;", "const guess=paused?'Uncertain':c.posture;")
 s=s.replace("if(label.textContent!==guess)label.textContent=guess;","""const title=guess==='Uncertain'?'Uncertain':'Likely '+guess.toLowerCase();
 if(label.textContent!==title)label.textContent=title;""")
 a=s.index(" document.getElementById('chairNote').textContent=")
 b=s.index(" return guess===",a)
 s=s[:a]+""" const reason=!c.trained?'Training inconclusive.':paused?'Waiting for this chair’s Wi-Fi setup.':
   c.cutoff==null?'Hold position for about 6 seconds.':
   c.change==null?'Gathering five seconds of readings…':
   c.change>3?'Large change detected. Hold still for five seconds.':
   '5-second variation '+c.change.toFixed(2)+' dB · '+(guess==='Uncertain'?'Between the two patterns.':'Estimate only. An empty chair can also match.');
 document.getElementById('chairNote').textContent=reason;
"""+s[b:]
 p.write_text(s)
