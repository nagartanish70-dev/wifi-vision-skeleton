const fs=require('fs'),assert=require('node:assert/strict');
const source=fs.readFileSync('dashboard.js','utf8');
const els={};
const document={getElementById(id){return els[id]??={style:{}}}};
eval(source.slice(source.indexOf('function showChair('),source.indexOf('const $=id=>')));
const room={chair:{trained:true,ready:true,posture:'Sitting',pattern:'pairs',hand:'right'}};
assert.equal(showChair(room),'sitting');assert.match(els.handNote.textContent,/Possible right/);
room.chair.hand='inconclusive';assert.equal(showChair(room),'sitting');assert.match(els.handNote.textContent,/inconclusive/);
delete room.chair.hand;showChair(room);assert.equal(els.handNote.hidden,true);
console.log('Hand UI checks passed')
