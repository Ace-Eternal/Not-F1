/* Fixed-step verification. The straight-line fixture suppresses only the
   circuit projection, lap clock, surface and barriers. The gearbox, motors,
   load transfer, tyre limits, brakes, drag, cooling and energy run unchanged. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.resolve(__dirname,'../../index.html'),'utf8');
function part(a,b){
 const i=html.indexOf(a),j=html.indexOf(b,i+a.length);
 assert(i>=0&&j>i,a);return html.slice(i,j)
}
const code=part('var VD_ENGINE=','</script>')+part('const {THREE,RoundedBoxGeometry','const scene=new THREE.Scene()')+part('let racingLine;','const signClearings=');
const reads=new Set(),storage={getItem(k){reads.add(k)},setItem(){assert.fail('Records must not change')}};
function setup(js){return Function('localStorage',js+';return {makePhysics,gpVehicle,relative}')(storage)}
const game=setup(code),straight=setup(code.replace('    contacts(h);','    p.speed=-vz;p.lateral=vx;p.wet=p.slope=p.bank=0;'));
const newCar=demo=>game.makePhysics(true,true,demo,false,false,false,false,true);
const h=1/120,empty=new Set(),gas=new Set(['KeyW']),boost=new Set(['KeyW','KeyX']),brake=new Set(['KeyS']);
function run(d,n,k){
 for(let i=0;i<n;i++)d.step(h,k)
}
const road=newCar(false);
assert(reads.size===1&&[...reads][0].endsWith('.x01'));
assert(road.state.x01&&road.chassis.mass===780&&road.chassis.ratios.length===9);
const speeds=[];
for(const keys of [gas,new Set(['KeyW','ShiftLeft']),boost]){
 const d=straight.gpVehicle('x01'),p=d.state;
 let best=0,hundred=0,full=0,stamps=[];
 for(let i=1;i<=120*36;i++){
   d.step(h,keys);
   assert(p.energy>=0&&p.energy<=6&&p.heat<=98&&p.boost<=336.0001);
   const v=p.speed*3.6;
   if(v>=100+hundred*100){hundred++;stamps.push(+(i*h).toFixed(3))}
   best=Math.max(v,best);full=Math.max(p.boost,full)
 }
 speeds.push(best);
 console.log([...keys].join(' + '),'peak',best.toFixed(2),'km/h; 100 km/h intervals (s)',stamps);
 if(keys===boost){
   assert(full>=335.99&&p.energy<.01&&stamps[0]<1.4);
   run(d,35,brake);assert(p.wing<0&&p.harvest>0&&p.energy>.01);
 }
}
assert(speeds[2]>450&&speeds[2]>speeds[1]&&speeds[1]>speeds[0]);
const d=straight.gpVehicle('x01');
d.state.heat=93;run(d,100,boost);
assert(d.state.thermalCut&&d.state.boost===0);
run(d,3000,empty);assert(!d.state.thermalCut);
const display=newCar(false);run(display,62,new Set(['ShiftLeft']));
assert(display.state.wing===1&&!display.state.started);
run(display,31,empty);assert(display.state.wing===0);
const pro=newCar(true),p=pro.state;
let max=0,edge=0,worst=0;
for(let i=0;i<120*1700&&p.lap<25;i++){
 pro.step(h,empty);max=Math.max(max,p.speed*3.6);edge=Math.max(edge,Math.abs(p.d));worst=Math.max(worst,p.impact);
 assert(p.surface==='road'&&p.energy>=0&&p.energy<=6)
}
assert(p.lap===25&&worst===0&&max>380&&p.energy>3&&edge<5.4);
console.log('24 laps:',{peakKmh:max,finalLap:p.lastLap,energyMJ:p.energy,maxOffset:edge,impact:worst});
road.pitRequest();let held=0;
for(let i=0;i<8700&&game.relative(road.state.s)<188;i++){
 road.step(h,gas);const q=road.state;assert(q.impact===0&&q.surface==='road');
 if(q.pit.limited)assert(q.speed*3.6<=60.01);
 if(q.pit.service>0&&!q.pit.done)held+=h;
}
assert(held>2&&road.state.pit.stops===1&&road.state.d<3.6);
console.log('Pit entry, service, speed limiter and exit OK');
