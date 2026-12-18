 // The map illustrates a whole route. It never interpolates a person's location.
 let preview=null;
 function selectMap(on){
  el('wcPlan').hidden=!on;
  el('wcScope').hidden=on;
  el('wcPlanTab').setAttribute('aria-pressed',String(on));
  el('wcScopeTab').setAttribute('aria-pressed',String(!on));
  if(!on)preview=null;
  if(current)compare(current,false);
 }
 el('wcPlanTab').onclick=()=>selectMap(true);
 el('wcScopeTab').onclick=()=>selectMap(false);
 const demos=[['up',el('wcToPC')],['down',el('wcToRouter')]];
 for(const [way,button] of demos){
  button.onclick=()=>{
   if(!current||current.running||button.disabled)return;
   preview=preview?.way===way?null:{way,until:performance.now()+9000};
   compare(current,false);
  };
 }
 function renderPlan(w,usable,priority,guided,predicted,descending,checking,trial){
  const locked=w.running||!!playing||priority||!usable;
  if(locked||performance.now()>=preview?.until)preview=null;
  const source=!usable?'Offline':predicted?'Wi-Fi estimate':playing?'Walk replay':
   guided?'Selected route':w.running?'Test in progress':checking?'Checking direction':
   trial?'Unclear':priority?'Wi-Fi activity':preview?'Preview only':'Illustration';
  const way=usable&&(predicted||playing||guided)?(descending?'down':'up'):preview?.way??'';
  const plan=el('wcPlan');
  if(plan.dataset.way!==way)plan.dataset.way=way;
  write('wcPlanMode',plan.hidden?'':source);
  write('wcMapLabel',way==='up'?'Router → PC':way==='down'?'PC → Router':locked?'No direction':'Preview route');
  for(const [dir,button] of demos){
   button.disabled=locked;
   const pressed=String(preview?.way===dir);
   if(button.getAttribute('aria-pressed')!==pressed)button.setAttribute('aria-pressed',pressed);
  }
 }
