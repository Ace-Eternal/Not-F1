/* Offline regression. Use just the game's JS and its real keyboard model.
   No RAF, scene, teleport or shortened lap is needed to run a race. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
function circuit(){
 const source=fs.readFileSync(path.join(__dirname,'../../index.html'),'utf8');
 function cut(start,end){
   const a=source.indexOf(start),b=source.indexOf(end,a+start.length);
   assert(a>=0&&b>a);return source.slice(a,b)
 }
 const js=[cut('var VD_ENGINE=','</script>'),'const {THREE}=VD_ENGINE;',
   cut('// VALE DOURADO | Serra circuit','const scene=new THREE.Scene()'),
   cut('let racingLine;','const signClearings=')].join('\n');
 return new Function('localStorage',js+';return {sample,trackLength,relative,gpRoute,makeGrandPrix,makeDriver}')({
   getItem(){assert.fail('Race consulted solo lap records')},setItem(){assert.fail('Race wrote solo lap records')}
 })
}
// Sample at 30 Hz. Only W/A/S/D and Shift are allowed as driving inputs.
function keyboard(gp,env,scenario='normal'){
 const {sample,trackLength:L,gpRoute,makeDriver}=env,a=gp.me,p=a.p;
 const line=gpRoute(),pro=makeDriver(p);
 let wait=0,retry=false,keys=new Set(['KeyW']),tick=0;
 return function drive(){
   if(gp.phase==='ready')return keys;
   if(gp.phase==='lights')return new Set();
   if(tick++%4)return keys;
   keys=new Set();
   if(gp.phase==='race'){
     if(scenario==='stall')return keys;
     const c=pro();
     if(c.gas>.46)keys.add('KeyW');if(c.brake>.30)keys.add('KeyS');
     if(Math.abs(c.steer)>.016)keys.add(c.steer>0?'KeyD':'KeyA');
     if(p.drsReady)keys.add('ShiftLeft');
     return keys
   }
   const left=L+a.slot.s-a.s,v=p.speed,look=5.4+.35*v;
   const q=sample(p.s+look),d=left<115?a.slot.d:line.value(p.s+look)*.45;
   const x=q.x+q.rx*d-p.x,z=q.z+q.rz*d-p.z;
   const steer=(x*Math.cos(p.yaw)+z*Math.sin(p.yaw))/look-.15*p.yawRate-.19*p.steer;
   if(Math.abs(steer)>.025)keys.add(steer>0?'KeyD':'KeyA');
   let goal=Math.min(23,line.value(p.s+v*.2,a.profile)*.71,Math.sqrt(5.3*Math.max(0,left-.13)),Math.max(0,left*1.5));
   if(a.index&&left>35){
     const b=gp.field[a.index-1];goal=Math.min(goal,Math.max(0,b.p.speed+.7*(b.s-a.s-11-v*.38)))
   }
   if(scenario==='wait'&&left<34&&wait++<300){
     if(v>.4)keys.add('KeyS');return keys
   }
   if(scenario==='retry'&&left<8&&!retry){
     if(left< -2.2){gp.reset();retry=true;return keys}
     goal=4
   }
   if(v<goal-.16)keys.add('KeyW');if(v>goal+.25||goal===0)keys.add('KeyS');
   return keys
 }
}
function test(){
 const env=circuit(),{makeGrandPrix,trackLength:L}=env;
 const h=1/120,models=['w11','rb20','mp421','f97'],delays=new Set();
 let tow=0,drs=0,passes=0,locks=0,tests=0,attempts=0;
 function run(idx,scenario,count,laps){
   const seat=idx%count,entries=Array.from({length:count},(_,i)=>({
     model:models[(idx+(scenario==='stall'?0:i))%4],player:seat===i,driver:i,pace:Math.floor(idx/5)%3,attackLevel:(i+idx)%3
   }));
   const gp=makeGrandPrix(entries,laps,45+idx),a=gp.me;
   const drive=keyboard(gp,env,scenario);
   const label=JSON.stringify({idx,seat,scenario,count,laps});
   const lamps=new Set(),order=[];
   assert.equal(gp.phase,'ready');
   for(let i=0;i<120;i++)gp.step(h,new Set());
   assert.equal(gp.phase,'ready');
   let red=0,launched=false,retried=false;
   for(let i=0;i<(350+laps*150)*120;i++){
     const was=gp.phase,s=a.s,keys=drive();
     if(scenario==='early'&&was==='lights')keys.add('KeyW');
     gp.step(h,keys);
     assert(Number.isFinite(a.s)&&Number.isFinite(a.p.speed),label);
     if(was==='formation'&&s-a.s>30)retried=true;
     if(gp.phase==='formation'){
       assert.equal(gp.time,0);assert.equal(gp.lights,0);assert.equal(a.p.timing,false);
       for(const b of gp.field)if(b.parked&&!order.includes(b.index)){
         assert(Math.abs(b.s-b.slot.s-L)<1.09&&Math.abs(b.p.d-b.slot.d)<.63,label);
         assert.equal(b.p.speed,0);order.push(b.index)
       }
     }
     if(gp.phase==='lights'){
       assert(gp.field.every(b=>b.parked&&b.p.speed===0),label);
       lamps.add(gp.lights);red++;continue
     }
     if(gp.phase==='race'){
       if(!launched){
         assert.deepEqual([...lamps],[0,1,2,3,4,5]);
         assert(red>=5.5*120&&red<=8*120);delays.add(red);
         assert.equal(gp.lights,0);assert.equal(gp.time,0);
         assert.equal(a.tour,0);assert.equal(a.p.lap,1);
         assert(gp.field.every(b=>b.s<0&&!b.parked),label);
         if(scenario==='retry')assert(retried,label);
         launched=true;
         if(scenario==='early'){
           for(let j=0;j<36;j++)gp.step(h,new Set(['KeyW']));
           assert.equal(a.p.speed,0);gp.step(h,new Set());
           for(let j=0;j<36;j++)gp.step(h,new Set(['KeyW']));
           assert(a.p.speed>0);break
         }
         if(['retry','wait'].includes(scenario))break
       }
       for(const b of gp.field)if(!b.player){
         if(b.p.tow>.15)tow++;if(b.p.drs>.5){assert(b.p.hybrid);drs++}
         if(b.p.lockup)locks++;
         if(b.wasAhead===false&&b.s>a.s+1)passes++;
         if(Math.abs(b.s-a.s)>1)b.wasAhead=b.s>a.s
       }
       if(scenario==='stall'&&gp.field.every(b=>b.player||b.finish))break
     }
     if(gp.phase==='results')break
   }
   assert(launched,label);
   if(scenario==='normal'){
     assert.equal(gp.phase,'results',label);assert.equal(gp.winner.tour,laps);
     assert(gp.field.every(b=>b.finish>0&&b.sessionBest>0&&b.tour<=laps),label);
     assert(gp.order.every((b,i)=>!i||b.finish>=gp.order[i-1].finish),label);
     attempts+=gp.field.reduce((n,b)=>n+b.passes,0);
     assert(a.finish>=a.sessionBest&&a.tour>0,label)
   }
   if(scenario==='stall')assert(gp.field.every(b=>b.player||b.finish>0),label);
   tests++
 }
 for(let i=0;i<5;i++){
   run(i,'normal',5,1);run(i+5,'retry',5,1);run(i+10,'wait',5,1)
 }
 for(let n=2;n<=5;n++)run(n+7,'normal',n,n===5?3:1);
 run(3,'early',5,1);
 if(process.argv.includes('--sweep'))for(let i=0;i<15;i++){
   run(i,'stall',5,1);run(i+15,'normal',5,2)
 }
 assert(delays.size>5&&tow&&drs&&passes&&attempts);
 console.log({tests,delays:delays.size,towSeconds:Math.round(tow*h),drsSeconds:Math.round(drs*h),passes,attempts,lockSeconds:+(locks*h).toFixed(2)})
}
module.exports={keyboard};
if(require.main===module)test();
