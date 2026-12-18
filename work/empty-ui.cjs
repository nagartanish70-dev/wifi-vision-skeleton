'use strict';
const assert=require('node:assert/strict'),fs=require('fs');
const src=fs.readFileSync('dashboard.js','utf8');
const [s,room]=require('./visual-input.json');
const ids=new Set(Array.from(fs.readFileSync('../outputs/WiFi_Vision_Skeleton/dashboard.html','utf8').matchAll(/id="([^"]+)"/g),m=>m[1]));
const els={};const $=id=>{assert(ids.has(id),id);return els[id]??={style:{},classList:{add(){},remove(){}},append(){}}};
let chairPose=null, now=0;const performance={now:()=>now};
let pulseUntil=0,previousLevel=null,lastHigh=-Infinity,pose='none';
const num=v=>Number.isFinite(v)?v.toFixed(2):'—';
const previewSignal=eval(src.slice(src.indexOf('const recentLevels='),src.indexOf('function update(s,room)'))+'\npreviewSignal');const run=()=>eval(src.slice(src.indexOf(' const linked='),src.indexOf(" $('calibrate').disabled=busy")));
room.chair=null;
room.active=true;room.score=5;run();assert.equal(pose,'motion');
room.score=3;now=200;run();assert.equal(pose,'motion');
now=400;run();assert.equal(pose,'none');
room.score=6;run();assert.equal(pose,'motion');
s.age=2;run();assert.equal(pose,'none');
s.age=.2;room.test.running=true;run();assert.equal(pose,'none');
console.log('Avatar transitions passed');
room.test.running=false;room.score=6;room.active=true;chairPose='sitting';run();assert.equal(pose,'sitting');assert.equal($('status').textContent,'Possible movement');chairPose='still';run();assert.equal(pose,'still');console.log('Chair priority passed')
chairPose=null;room.chair={pattern:'empty'};run();assert.equal(pose,'none');assert.equal($('status').textContent,'Possible movement');console.log('Empty chair suppresses alert avatar')
