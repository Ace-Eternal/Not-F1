/* Run the actual track, tyre, hybrid, AI and race code embedded in index.html.
 * No display or simulated frame timer. The eighth-gear boundary and passing
 * conditions are separate bench tests; all reported races run from the grid.
 */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {keyboard}=require('../../Circuit/source/check_grandprix.cjs');
const page=path.resolve(process.argv[2]||path.join(__dirname,'../../index.html'));
const source=fs.readFileSync(page),storage=new Map();
function cut(start,end){
 const a=source.indexOf(start),b=source.indexOf(end,a+start.length);
 assert(a>=0&&b>a,start);
 return source.subarray(a,b).toString()
}
const js=[cut('var VD_ENGINE=','</script>'),'const {THREE}=VD_ENGINE;',
   cut('// VALE DOURADO | Serra circuit','const scene=new THREE.Scene()'),
   cut('let racingLine;','const signClearings=')].join('\n');
const env=new Function('localStorage',js+';return {sample,trackLength,relative,gpRoute,makeGrandPrix,makeDriver,makePhysics,wrap,pitPath,PIT}')({
 getItem:key=>storage.get(key)||null,setItem:(key,value)=>storage.set(key,value)
});
const {makePhysics,makeGrandPrix,makeDriver,relative}=env,h=1/120;
const solo=(key='rb14',race=false)=>makePhysics(true,true,false,false,false,false,race,false,key);
const tick=(a,n,...inputs)=>{const keys=new Set(inputs);for(let k=0;k<n;k++)a.step(h,keys)};
const fixed=(n,p=4)=>+n.toFixed(p);
const colours=['rb14','rb14d'],chassis=solo().chassis;
assert.deepEqual(chassis,solo('rb14d').chassis);
const staticFront=(chassis.wheelbase-chassis.front-chassis.cgAft)/chassis.wheelbase;
assert(chassis.mass===733&&Math.abs(staticFront-.46)<1e-6&&chassis.wheelbase===3.55);
assert(chassis.ratios.length===9&&chassis.wheelRadius===.335);
const maxKw=Math.max(...chassis.torque.map((v,i)=>v*(i+1)*500*Math.PI/30000));
assert(Math.abs(maxKw+120-671)<1.1);
const report={chassis,frontShare:fixed(staticFront),peakIceKW:fixed(maxKw),combinedHP:fixed((maxKw+120)/.745699872),road:{},races:[]};
for(const key of colours){
 const a=solo(key),p=a.state;
 assert(p.rb14&&p.hybrid&&!p.rb20&&!p.w11&&!p.r26&&!p.w14&&!p.x01);
 tick(a,150,'KeyD','KeyX');assert.equal(p.das,0);assert.equal(p.drs,0);
 assert(p.steer>.30&&p.steer<=Math.PI/10);
 tick(a,150,'KeyA','ShiftLeft');assert(p.drs>.99&&p.steer<-.30);
 tick(a,32,'KeyS','ShiftLeft');assert.equal(p.drs,0);
 const base=solo(key),pass=solo(key),q=pass.state,log={auto:0,push:0,drsKph:0,regen:0,shifts:[]};
 for(let i=1;i<=120*10;i++){
   const g=q.gear;
   tick(base,1,'KeyW','ShiftLeft');tick(pass,1,'KeyW','ShiftLeft','KeyX');
   const kph=q.speed*3.6;
   log.auto=Math.max(log.auto,base.state.boost);log.push=Math.max(log.push,q.boost);
   if(q.drs>0&&!log.drsKph)log.drsKph=fixed(kph);
   for(const v of [100,200])if(kph>=v&&!log['to'+v])log['to'+v]=fixed(i*h);
   if(q.gear!==g)log.shifts.push({time:fixed(i*h),gear:q.gear,kph:fixed(kph)});
   if(kph>=200)break
 }
 assert(log.drsKph>=120&&log.drsKph<132&&log.auto<=84.001&&log.auto>81);
 const accel=solo(key);
 for(let k=0;k<780;k++){
   tick(accel,1,'KeyW','ShiftLeft','KeyX');
   log.push=Math.max(log.push,accel.state.boost)
 }
 assert(log.push<=120.001&&log.push>119&&q.das===0&&q.drs>.99&&q.energy<4);
 assert(log.to100>0&&log.to200>log.to100);
 const before=q.gear;let distance=0;
 for(let i=1;i<=600&&q.speed>.1;i++){
    const u=q.speed;
    tick(pass,1,'KeyS','ShiftLeft','KeyX');
    distance+=h*(q.speed+u)/2;
    log.regen=Math.max(log.regen,q.harvest);log.stopSec=fixed(i*h);
    assert(q.gear<=before&&q.boost===0);
    if(i>13)assert(q.drs===0&&!q.drsReady)
 }
 assert(q.speed<.15&&log.regen>0&&distance<120);
 log.stopFrom200M=fixed(distance);
 const pit=solo(key);pit.pitRequest();
 let service=0;
 for(let i=0;i<6000;i++){
    tick(pit,1,'KeyW');const s=pit.state;
    service=Math.max(service,s.pit.service);
    assert(s.surface==='road'&&s.impact<.05,'Pit guard rail contact');
    if(relative(s.s)>=190)break
 }
 log.stops=pit.state.pit.stops;log.maxService=fixed(service);
 assert(log.stops===1&&service>3&&!pit.state.pit.guiding&&pit.state.d<3.8);
 const laps=solo(key),drive=makeDriver(laps.state),gears=new Set();
 let vmax=0;
 for(let i=0;i<120*235&&!laps.state.best;i++){
    laps.step(h,new Set(),drive());const s=laps.state;
    gears.add(s.gear);vmax=Math.max(vmax,s.speed*3.6);
    assert(s.recovered<=2.00001&&s.deployed<=4.00001&&s.energy<=4&&s.energy>=0&&s.das===0);
 }
 log.proLapSec=fixed(laps.state.best);log.proPeakKph=fixed(vmax);log.proGears=[...gears];
 assert(log.proLapSec>0&&gears.has(7)&&[...storage.keys()].some(k=>k.endsWith('.'+key)));
 assert.equal(solo(key).state.best,laps.state.best);
 const bench=solo(key),speed=12550*chassis.wheelRadius/(9.549296586*chassis.ratios[7]*chassis.finalDrive)+.1;
 Object.assign(bench.state,{speed,throttle:1,gear:7,started:true});
 tick(bench,1,'KeyW');assert.equal(bench.state.gear,8);log.benchShift8Kph=fixed(speed*3.6);
 const tow=solo(key,true),out=solo(key,true);
 for(const car of [tow,out])Object.assign(car.state,{speed:61,throttle:1,gear:6,started:true,allowDRS:false});
 tow.state.tow=1;
 const go={steer:0,gas:1,brake:0,drs:true};
 for(let i=0;i<65;i++){tow.step(h,new Set(),go);out.step(h,new Set(),go)}
 assert(tow.state.speed>out.state.speed&&tow.state.drs===0);
 log.benchTowGainKph=fixed((tow.state.speed-out.state.speed)*3.6);
 tow.state.allowDRS=true;
 for(let i=0;i<35;i++)tow.step(h,new Set(),go);
 assert(tow.state.drs>.99);
 for(let i=0;i<28;i++)tow.step(h,new Set(),{...go,steer:.09});
 assert(tow.state.drs===0);
 report.road[key]=log;console.log(key,log)
}
assert.deepEqual(report.road.rb14,report.road.rb14d);
for(const id of ['rb20','rb22','w11','w17','mac26','w14','sf26','r26','r26-27']){
 const other=makePhysics(true,true,false,id==='w11',id==='rb20',false,false,false,id);
 assert(!other.state.rb14&&other.state.best===0,id)
}
const tests=[
 [0,1,44,['rb14','rb14d']],
 [1,1,44,['rb14','rb14d']],
 [2,1,42,['w14','rb22','rb14d','rb14','rb20']],
 [4,1,28,['rb14d','w11','sf26','r26','rb14']],
 [-1,2,42,['rb14d','rb14','rb22','rb14d','rb14']]
];
for(const [seat,laps,seed,field] of tests){
 const entries=field.map((model,i)=>({model,driver:i,player:i===seat,pace:1,attackLevel:1}));
 const gp=makeGrandPrix(entries,laps,seed),press=seat<0?()=>new Set():keyboard(gp,env),lights=new Set();
 let open=0,launch=0,blocked=0;
 for(let k=0;k<120*(380+lapBudget(laps))&&gp.phase!=='results';k++){
   gp.step(h,press());
   if(gp.phase==='lights')lights.add(gp.lights);
   if(gp.phase==='race')for(const a of gp.field){
     const p=a.p;
     assert(Number.isFinite(p.speed));
     if(!p.rb14)continue;
     assert(p.das===0&&p.r26===false);
     if(p.launchHold){assert.equal(p.boost,0);blocked++}
     if(!p.launchHold&&p.boost>50)launch++;
     if(p.drs>.5)open++
   }
 }
 function lapBudget(laps){return 180*laps}
 console.log('GP',seat,field,gp.phase,gp.order.map(a=>fixed(a.finish)),open);
 assert.deepEqual([...lights],[0,1,2,3,4,5]);
 assert.equal(gp.phase,'results');
 assert(gp.field.every(a=>a.finish>0&&a.sessionBest>0&&a.tour===laps));
 assert(blocked>0&&launch>0);
 report.races.push({field,laps,seat,seed,finishByIndex:gp.field.map(a=>fixed(a.finish)),rb14DrsSec:fixed(h*open),launchHoldSec:fixed(h*blocked)})
}
assert(report.races.some(x=>x.rb14DrsSec>0));
report.records=[...storage.keys()];
const dest=path.resolve(__dirname,'../checks/game/physics.json');
fs.mkdirSync(path.dirname(dest),{recursive:true});
fs.writeFileSync(dest,JSON.stringify(report,null,2)+'\n');
