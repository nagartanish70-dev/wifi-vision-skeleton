 function renderPlan(w,usable,priority,state){
  const locked=w.running||!!playing||priority||!usable;
  if(locked||(preview&&performance.now()>=preview.until))preview=null;
  const source=!usable?'Offline':playing?'Walk replay':preview?'Preview only':
    state==='hit'?'Burst logged':state==='rise'?'Sustained activity':state==='early'?'Checking…':'Both ways';
  const way=preview?.way??'';
  const plan=el('wcPlan');
  if(plan.dataset.way!==way)plan.dataset.way=way;
  write('wcPlanMode',plan.hidden?'':source);
  write('wcMapLabel',way==='up'?'Router → PC':way==='down'?'PC → Router':priority?'Whole route':'Preview route');
  for(const [dir,button] of demos){
   button.disabled=locked;
   const pressed=String(preview?.way===dir);
   if(button.getAttribute('aria-pressed')!==pressed)button.setAttribute('aria-pressed',pressed);
  }
 }
 function radar(w,c,connected,inTest){
  const b=c.passage, box=el('wcBurst');
  box.hidden=!b;
  activity=null;
  if(!b){playing=null;return}
  const guided=inTest&&w.phase==='walk', down=w.direction==='down';
  const usable=connected&&!w.error;
  const active=usable&&b.active&&(!w.running||(inTest&&c.passage_hits.length>0));
  const rising=usable&&b.rising&&(!w.running||(inTest&&c.test_rising));
  const early=usable&&b.early&&(!w.running||(inTest&&c.test_early));
  const quiet=usable&&b.quiet&&(!w.running||(inTest&&c.passage_hits.length>0));
  if(active||rising||early)activity={guided,down,hit:active,early:early&&!rising&&!active,pc:inTest&&!guided};
  const rate=usable?b.rate:null;
  let state=!usable?'off':active?'hit':rising?'rise':early?'early':quiet?'quiet':!b.ready?'warm':'idle';
  const age=b.age==null?'':b.age<60?' · Last '+b.age+' s ago':' · Last '+Math.floor(b.age/60)+' min ago';
  const count=inTest?c.passage_hits.length:b.count;
  let total=count+(count===1?' burst':' bursts')+(inTest?' this test':' this session'+(connected?age:''));
  let tag=usable?'STAIR ACTIVITY · LIVE':'STAIR ACTIVITY · PAUSED';
  const priority=!!activity;
  if(w.running||!usable||priority||playing?.walk!==latestWalk)playing=null;
  if(playing){
   const t=(performance.now()-playing.start)*.003;
   const r=latestWalk;
   if(t>=r.seconds)playing=null;
   else{
    const hit=r.passage?.[0];
    state=hit!=null&&t>=hit&&t<hit+6?'hit':
      r.rise!=null&&t>=r.rise&&t<(hit??r.rise+8)?'rise':'idle';
    tag='ACTIVITY REPLAY ×3';
    total=walkName(r)+' · '+seconds(t)+' / '+seconds(r.seconds);
   }
  }
  renderPlan(w,usable,priority,state);
  const titles={off:'Signal unavailable',warm:'Collecting signal…',early:'Checking for movement',
    rise:'Sustained activity',hit:'Possible passage detected',quiet:'Signal settled',
    idle:playing?'Replaying walk':w.running?'Monitoring signal':'Watching the stairs'};
  const hints={off:'Waiting for fresh Wi-Fi readings.',warm:'Building a baseline before counting bursts.',
    early:'An initial signal change. Waiting for it to continue.',
    rise:'The signal has kept changing. Waiting for it to slow down.',
    hit:'One Wi-Fi burst logged. Other activity can cause a similar signal.',
    quiet:'Beacon changes have slowed. Watching for the next burst.',
    idle:'Watching both ways. A Wi-Fi burst can suggest movement anywhere along the route.'};
  box.dataset.state=state;
  box.dataset.replay=String(!!playing);
  write('wcModeTag',tag);
  write('wcStatus',titles[state]);
  write('wcHint',playing?'Saved signal stages. Live activity takes priority.':
    w.phase==='pc'?'Seated check · Bursts here may be false alarms.':hints[state]);
  write('wcTotal',total);
  const level={early:1,rise:2,hit:3,quiet:4}[state]??0;
  for(let i=1;i<=4;i++){
   const step=el('wcStep'+i);
   const mode=level===i?'current':level>i?'past':'pending';
   if(step.dataset.mode!==mode)step.dataset.mode=mode;
  }
  el('wcLiveRate').hidden=!!playing;
  write('wcRate',rate===null?'Waiting for fresh beacons':rate+'% of beacon readings changed in the last 8 s');
  el('wcBar').style.width=(rate??0)+'%';
  const log=c.passages??[];
  const description=r=>r.stamp+' · '+r.duration+' s burst'+(r.guided?' · Test':'');
  write('wcAutoLast',log.length?'Last logged · '+description(log[0]):'No bursts logged yet');
  write('wcAutoList',log.map(r=>description(r)+(r.early_lead!=null?' · Early cue '+r.early_lead+' s before log':'')).join('\n'));
