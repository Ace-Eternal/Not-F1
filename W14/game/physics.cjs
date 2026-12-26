// Codex · 2026-12-26。直接抽取待验收游戏里的赛道、动力与比赛代码。只用真实控制输入。
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const file=path.resolve(process.argv[2]||'../index.html'),source=fs.readFileSync(file);
const {keyboard}=require('../../Circuit/source/check_grandprix.cjs');
const keys=new Set(),writes=new Map();
function cut(start,end){
 const a=source.indexOf(start),b=source.indexOf(end,a+start.length);
 assert(a>=0&&b>a,start);return source.subarray(a,b).toString('utf8')
}
const js=[cut('var VD_ENGINE=','</script>'),cut('const {THREE,RoundedBoxGeometry','// Garage additions begin'),cut('// VALE DOURADO | Serra circuit','const scene=new THREE.Scene()'),
   cut('let racingLine;','const signClearings=')].join('\n');
const env=new Function('localStorage',js+';return {sample,trackLength,relative,gpRoute,makeGrandPrix,makeDriver,makePhysics,wrap,pitPath,PIT}')({
   getItem(key){keys.add(key);return writes.get(key)||null},setItem(key,value){writes.set(key,value)}
});
const {makePhysics,makeGrandPrix,relative}=env,h=1/120;
const run=()=>makePhysics(true,true,false,false,false,false,false,false,'w14');
const car=run(),p=car.state;
const chassis=car.chassis;
assert(p.w14&&p.hybrid&&!p.rb20&&!p.w11&&!p.r26&&!p.x01);
assert.equal(chassis.ratios.length,9);assert(Math.abs(chassis.wheelbase-3.5904123)<1e-6);
assert(Math.abs(chassis.front-1.9956338)<1e-6&&Math.abs(chassis.halfLength+chassis.radius-2.755926)<1e-6);
const tick=(a,n,...keys)=>{for(let k=0;k<n;k++)a.step(h,new Set(keys))};
tick(car,150,'KeyD','KeyX');
assert.equal(p.das,0);assert.equal(p.drs,0);assert(p.steer>.30&&p.steer<=Math.PI/10);
tick(car,150,'KeyA','ShiftLeft');
assert(p.drs>.99&&p.steer<-.30);
tick(car,32,'KeyS','ShiftLeft');assert.equal(p.drs,0);
const base=run(),pass=run(),peaks={automatic:0,manual:0,firstDRS:0,regen:0,gears:0,vmax:0};
for(let k=0;k<1100;k++){
 tick(base,1,'KeyW','ShiftLeft');tick(pass,1,'KeyW','ShiftLeft','KeyX');
 const b=base.state,a=pass.state;
 peaks.automatic=Math.max(peaks.automatic,b.boost);
 peaks.manual=Math.max(peaks.manual,a.boost);
 peaks.gears=Math.max(peaks.gears,a.gear);
 if(a.drs>0&&!peaks.firstDRS)peaks.firstDRS=a.speed*3.6;
 if(a.speed>58&&a.drs===1&&a.boost>119)break
}
console.log('W14',peaks,pass.state.speed*3.6,pass.state.gear);
assert(peaks.firstDRS>=120&&peaks.firstDRS<132);assert(peaks.automatic<=82.001&&peaks.automatic>80);
assert(peaks.manual<=120.001&&peaks.manual>119);assert.equal(pass.state.das,0);
assert(pass.state.drs>.99&&pass.state.speed>55&&pass.state.energy<4);
for(let k=0;k<45;k++){
 tick(pass,1,'KeyS','ShiftLeft','KeyX');
 peaks.regen=Math.max(peaks.regen,pass.state.harvest)
}
assert.equal(pass.state.drs,0);assert(!pass.state.drsReady&&pass.state.boost===0&&peaks.regen>0);
// 近升挡点松油并制动，节气门衰减时不能意外升挡。
const lift=run();tick(lift,700,'KeyW','ShiftLeft','KeyX');
const beforeBrake=lift.state.gear;
assert(lift.state.rpm>12000&&beforeBrake===5);
tick(lift,22,'KeyS','ShiftLeft','KeyD');
assert(lift.state.gear<=beforeBrake&&lift.state.harvest>0&&lift.state.drs===0);
peaks.brakingGears=[beforeBrake,lift.state.gear];
const pit=run();pit.pitRequest();assert(pit.state.pit.practice);
let serviced=0;
for(let k=0;k<6000;k++){
 tick(pit,1,'KeyW');
 const s=pit.state;serviced=Math.max(serviced,s.pit.service);
 assert(s.surface==='road'&&s.impact<.05,'进站触碰护墙');
 if(relative(s.s)>=190)break
}
assert(pit.state.pit.stops===1&&serviced>3&&!pit.state.pit.guiding&&pit.state.d<3.8);
const laps=run(),drive=env.makeDriver(laps.state);
for(let k=0;k<120*235&&!laps.state.best;k++){
 const u=drive();laps.step(h,new Set(),u);
 const v=laps.state;
 peaks.gears=Math.max(peaks.gears,v.gear);peaks.vmax=Math.max(peaks.vmax,v.speed*3.6)
}
console.log('solo',peaks,laps.state.lap,laps.state.best,[...writes.keys()]);
// 短赛道的实际最高挡与额外的七升八边界工况分开记录。
const bench=run(),v8=12850*chassis.wheelRadius/(9.549296586*chassis.ratios[7]*chassis.finalDrive);
Object.assign(bench.state,{speed:v8+1,throttle:1,gear:7,started:true});
tick(bench,1,'KeyW');assert.equal(bench.state.gear,8);
peaks.benchShiftAtKph=(v8+1)*3.6;
assert(peaks.gears>=7&&laps.state.best>0&&[...writes.keys()].some(k=>k.endsWith('.w14')));
assert.equal(run().state.best,laps.state.best);
for(const name of ['rb20','rb22','w11','w17','mac26']){
 const other=makePhysics(true,true,false,name==='w11',name==='rb20',false,false,false,name);
 assert(!other.state.w14&&other.state.best===0)
}
const races=[];
for(const fleet of [['w14','w14'],['w14','rb20','w11','rb22','w14']]){
 const entries=fleet.map((model,i)=>({model,driver:i,player:i===0,pace:1,attackLevel:1}));
 const gp=makeGrandPrix(entries,1,44),press=keyboard(gp,env),lights=new Set();
 let open=0;
 for(let k=0;k<120*520&&gp.phase!=='results';k++){
    gp.step(h,press());
    if(gp.phase==='lights')lights.add(gp.lights);
    if(gp.phase==='race'&&gp.me.p.drs>.5)open++;
    assert(Number.isFinite(gp.me.p.speed)&&gp.me.p.das===0)
 }
 console.log('GP',gp.phase,fleet,gp.order.map(a=>a.finish),open);
 assert.deepEqual([...lights],[0,1,2,3,4,5]);assert.equal(gp.phase,'results');
 assert(gp.field.every(a=>a.finish>0&&a.sessionBest>0&&a.tour===1));
 races.push({fleet,session:gp.order.map(a=>a.finish),openDRSSteps:open})
}
const report={engine:peaks,record:[...writes.keys()],lap:laps.state.best,stop:pit.state.pit.stops,serviceTime:serviced,races};
fs.writeFileSync(path.join(__dirname,'../checks/physics.json'),JSON.stringify(report,null,2));
console.log('PHYSICS OK')

// 沿用现有赛道的键盘、发车和进站断言，替换车种与对应的参数组合总数。
function sweep(){
 const route=path.join(__dirname,'../../Circuit/source');
 const script=target=>fs.readFileSync(path.join(route,target),'utf8');
 const pit=script('check_pit.cjs');
 const runPit=pit.slice(pit.indexOf('const h=1/120;')).replace('took>11100','took>2100').replace('took+postponed===22200','took+postponed===4200');
 assert(runPit.includes('===4200')&&runPit.startsWith('const h=1/120;'));
 const sim={argv:['--sweep']};
 const area={w14:[true,true,false,false,false,false,false,false,'w14']};
 new Function('assert','fleet','process','env', "const {makePhysics,relative,sample,wrap,pitPath,PIT}=env;\n"+runPit)(assert,area,sim,env);
 const event=script('check_grandprix.cjs');
 const runGP=event.slice(event.indexOf('function test(){'),event.indexOf('module.exports=')).replace("models=['w11','rb20','mp421','f97']","models=['w14','w17','mac26','rb22']");
 assert(runGP.includes("models=['w14'"));
 new Function('assert','keyboard','circuit','process',runGP+'\ntest();')(assert,keyboard,()=>env,sim);
 console.log('W14 EXTENDED OK')
}
if(process.argv.includes('--sweep'))sweep();
