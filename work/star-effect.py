from pathlib import Path
css="""
#hero,.stage{position:relative;isolation:isolate;overflow:hidden}
.skyFX{position:absolute;inset:0;z-index:-1;pointer-events:none;overflow:hidden}
#hero .skyFX{mask-image:linear-gradient(90deg,transparent 12%,#0003 45%,black 84%)}
.stage .skyFX{top:10%;bottom:10%;mask-image:linear-gradient(90deg,black 22%,#0002 44% 56%,black 78%)}
.skyFX i{position:absolute;width:var(--size);height:var(--size);background:currentColor;border-radius:50%;box-shadow:0 0 6px currentColor;animation:skyGlimmer var(--period) ease-in-out var(--offset) infinite alternate}
.skyFX .spark{border-radius:0;clip-path:polygon(50% 0,60% 39%,100% 50%,60% 61%,50% 100%,40% 61%,0 50%,40% 39%)}
.skyFX .flare{opacity:0;animation:skyBurst 1.25s ease-out forwards}
@keyframes skyGlimmer{from{opacity:.14;transform:scale(.55) translateY(2px)}to{opacity:.87;transform:scale(1.12) translateY(-3px)}}
@keyframes skyBurst{0%{opacity:0;transform:scale(.25)}18%{opacity:1}100%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(85deg) scale(.4)}}
@media(prefers-reduced-motion:reduce){.skyFX i{animation:none;opacity:.42}.skyFX .flare{display:none}}
"""
js="""
const updateStars=(()=>{
 const host=document.querySelector('.stage, #hero');
 const sky=document.createElement('div');
 sky.className='skyFX';
 sky.setAttribute('aria-hidden','true');
 host.prepend(sky);
 const stage=host.classList.contains('stage');
 let count=null;
 function star(x,y,size,kind,color){
   const node=document.createElement('i');
   node.className=kind;
   node.style.cssText='left:'+x+'%;top:'+y+'%;color:'+color+';--size:'+size+'px;--period:'+(1.6+Math.random()*3)+'s;--offset:'+(-Math.random()*6)+'s';
   sky.append(node);
   return node;
 }
 for(let i=0;i<62;i++){
   const bright=i%6===0;
   star(1+Math.random()*97,2+Math.random()*94,bright?7+Math.random()*8:1+Math.random()*1.8,bright?'spark':'',['#8ff9e2','#a2cfff','#fff2c7'][i%3]);
 }
 return room=>{
   if(!room || !room.ready || room.error || room.test?.running || !Number.isFinite(room.count)){count=null;return}
   const fire=count!==null && room.count>count;
   count=room.count;
   if(!fire || document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches)return;
   for(let i=0;i<18;i++){
     const a=Math.PI*2*i/18, r=42+Math.random()*78;
     const n=star(stage?(i%2?21:79):82,44,10+Math.random()*12,'spark flare',i%3?'#7fffe0':'#ffd48b');
     n.style.setProperty('--dx',r*Math.cos(a)+'px');
     n.style.setProperty('--dy',r*Math.sin(a)+'px');
     setTimeout(()=>n.remove(),1350);
   }
 };
})();
"""
for name,hook,src in [('room','function render(s){','s'),('dashboard','function update(s,room){','room')]:
 p=Path(name+'.html')
 s=p.read_text()
 assert hook in s and 'skyFX' not in s
 Path('../../work/pre-stars-'+name+'.html').write_text(s)
 s=s.replace('</style>',css+'</style>',1).replace(hook,js+hook+'\n updateStars('+src+');\n',1)
 p.write_text(s)
