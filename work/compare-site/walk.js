 let signal=null,historyKey=null;
 const hitText=hits=>hits.length?hits[0].toFixed(1)+' s'+(hits.length>1?' +'+(hits.length-1):''):'No match';
 function history(c){
  const key=c.total;
  if(historyKey===key)return;
  historyKey=key;
  const last=c.recent[0], host=el('wcRows');
  el('wcTitle').textContent='Test history · '+c.total+' saved';
  el('wcLatest').textContent=last?'#'+last.number+' · Main '+hitText(last.main)+' · Experimental '+hitText(last.relative)+(last.replay?' (replay)':''):'Your results will appear here';
  const row=(style='')=>{const item=document.createElement('div');item.className='wcRow '+style;host.append(item);return item};
  function cell(p,text,style=''){
   const span=document.createElement('span');span.className=style;span.textContent=text;p.append(span);return span;
  }
  host.replaceChildren();
  if(!last)return;
  let header=row('wcLabels');
  cell(header,'Test / walk');cell(header,'Fresh updates','wcTime');cell(header,'Main');cell(header,'Experimental');cell(header,'Main result','wcWhy');
  for(const r of c.recent){
   const item=row();
   const name=cell(item,'#'+r.number+' · '+r.seconds.toFixed(1)+' s');
   name.append(document.createElement('br'));cell(name,r.stamp,'wcMuted');
   cell(item,r.fresh,'wcTime');
   cell(item,hitText(r.main),r.main.length?'wcHit':'wcMuted');
   const sensitive=cell(item,hitText(r.relative),r.relative.length?'wcTrial':'wcMuted');
   if(r.replay)cell(sensitive,'Replay','wcReplay');
   cell(item,r.reason+' · '+r.fresh+' updates','wcWhy');
  }
  if(c.total>c.recent.length)cell(host,'Showing the latest '+c.recent.length+' tests','wcMuted');
 }
 function compare(w,offline){
  const c=w.compare;
  el('walkCompare').hidden=!c;
  if(!c)return;
  history(c);
  const live=!offline && !blocked && signal?.coverage==='ready';
  const inTest=w.running && w.phase==='walk';
  el('wcMode').textContent=inTest?'This walk':'Since monitor start';
  el('wcNetwork').textContent=offline?'Disconnected':live?'● Beacon data ready':'Waiting for fresh data';
  const show=(id,hits,count,active)=>{
   const node=el(id);
   node.classList.toggle('wcActive',!!(inTest?hits.length:live&&active));
   node.textContent=inTest?(hits.length?'Match · '+hitText(hits):live?'Listening':'Limited data'):
    (live&&active?'Match now · ':'')+count+(count===1?' match':' matches');
  };
  show('wcMain',c.main_hits,signal?.count??0,signal?.active);
  show('wcAlt',c.relative_hits,c.relative_count,c.active);
 }
