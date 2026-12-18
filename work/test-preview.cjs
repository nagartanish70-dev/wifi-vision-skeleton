const src=require('fs').readFileSync('preview.js','utf8'),assert=require('node:assert/strict');
const preview=eval(src.slice(src.indexOf('const recentLevels='),src.indexOf('function update(s,room)'))+'\npreviewSignal');
const room={trained:true,channel:'Instant',ready:true,threshold:5};
let last=false;
const events=[];
for(const [t,v,a,b] of require('../outputs/room-test-new-position.json').samples){
 const data={history:[{t}],instant_signal:v,average_signal:a,beacon_signal:b,age:0};
 const now=preview(data,room);
 assert.equal(preview(data,room),now);
 if(now&&!last)events.push(t);
 last=now;
}
console.log(events);
for(const t of [17,35,53,71])assert(events.some(x=>x>=t && x<t+9));
for(const t of [8,26,44,62])assert(!events.some(x=>x>=t && x<t+9));
assert(!preview({},room));
console.log("Preview checks passed")
