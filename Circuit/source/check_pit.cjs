/* Exercise the fixed-step code of the offline game. No browser or dependencies.
   The manual driver can issue only ordinary keyboard inputs at 30 Hz. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const code=fs.readFileSync(path.join(__dirname,'../../index.html'),'utf8');
function section(a,b){
 const i=code.indexOf(a),j=code.indexOf(b,i+a.length);assert(i>=0&&j>i);
 return code.slice(i,j)
}
const source=[section('var VD_ENGINE=','</script>'),
  // Leave browser-only importers and URL launchers out of the physics VM.
  'const {THREE}=VD_ENGINE;',
  section('// VALE DOURADO | Serra circuit','const scene=new THREE.Scene()'),
  section('let racingLine;','const signClearings=')].join('\n');
const {makePhysics,relative,sample,wrap,pitPath,PIT}=new Function('localStorage',source+
 ';return {makePhysics,relative,sample,wrap,pitPath,PIT}')({getItem(){return null},setItem(){assert.fail('Unexpected record write')}});
const fleet={
  rb14:[true,true,false,false,false,false,false,false,'rb14'],
  rb14d:[true,true,false,false,false,false,false,false,'rb14d'],
  x01:[true,true,false,false,false,false,false,true],mp421:[true,true,false,false,false,true],rb20:[true,true,false,false,true],w11:[true,true,false,true],f97:[true,true],veloce:[true],serra:[]};
const h=1/120;
const w=new Set(['KeyW']),s=new Set(['KeyS']),none=new Set();
function run(d,keys,until,max=6000){
 for(let i=0;i<max;i++){d.step(h,keys);if(until(d.state))return}
 assert.fail('Unreachable position at '+relative(d.state.s)+', '+d.state.d)
}
function input(p,box){
 const t=relative(p.s),u=p.speed,keys=new Set();
 const look=(t<2||t>59)?Math.max(6,5+.354*u):4.6,cs=Math.cos(p.yaw),sn=Math.sin(p.yaw);
 const goal=sample(t+look),offset=pitPath(t+look,box);
 const x=goal.x+goal.rx*offset-p.x,z=goal.z+goal.rz*offset-p.z;
 const steer=(x*cs+z*sn)/look-.16*p.yawRate-.19*p.steer;
 if(Math.abs(steer)>.028)keys.add(steer>0?'KeyD':'KeyA');
 let target=t< -100?19:t<PIT.exit?15:18;
 if(box&&t> -25&&t<63){
   target=t< -5?Math.sqrt(5.9**2+8*(-5-t)):6.06;
   if(!p.pit.done)target=Math.min(target,Math.sqrt(5.5*Math.max(0,31.45-t)))
 }
 if(u<target-.2)keys.add('KeyW');
 if(u>target+.26||target===0&&!p.pit.done)keys.add('KeyS');
 return keys
}
for(const [car,args] of Object.entries(fleet)){
 const checks=[];
 for(const action of ['assist','manual','pass']){
   const manual=action!=='assist',box=action!=='pass';
   const d=makePhysics(...args),p=d.state;
   d.pitRequest();assert.equal(relative(p.s),PIT.preview);
   d.pitRequest();assert.equal(relative(p.s),-22.5);
   d.pitRequest();d.step(h,w);
   if(manual)d.pitRequest();
   let keys=w,peak=0,min=1e6,clock=0,held=0;
   for(let i=0;i<7200&&relative(p.s)<188;i++){
     if(manual&&i%4===0)keys=input(p,box);
     d.step(h,keys);
     if(manual)assert(!p.pit.guiding&&!p.pit.request);
     assert.equal(p.impact,0,car+' hit a wall at '+relative(p.s));
     assert.equal(p.surface,'road');
     assert.equal(p.lap,1);assert(p.lapTime>=clock);clock=p.lapTime;
     if(p.pit.limited){peak=Math.max(peak,3.6*p.speed);assert(!p.drsReady)}
     if(p.pit.service>0&&!p.pit.done){
       assert(Math.abs(p.speed)<.26);assert(p.timing);
       held+=h
     }
     min=Math.min(min,Math.hypot(p.x-PIT.stall,p.z+PIT.stop));
   }
   assert(relative(p.s)>=188&&p.d<3.6&&p.timing&&!p.pit.limited&&!p.pit.request);
   assert(peak<=60.01&&peak>45,car+' '+action+' '+peak);
   assert.equal(p.pit.stops,Number(box));assert(box?min<.85:min>6);
   assert(Math.abs(held-(box?PIT.seconds:0))<.021);
   checks.push(action+' '+peak.toFixed(2)+' km/h');
 }
 // Take over from the guide, recover on the same side of the divider,
 // reverse through start/finish, then cross forwards without a free lap.
 const d=makePhysics(...args),p=d.state;
 d.pitRequest();run(d,w,v=>relative(v.s)>=2);
 d.step(h,new Set(['KeyA']));assert(p.pit.manual&&!p.pit.guiding);
 d.reset();assert(p.d>10&&p.d<13);
 run(d,s,v=>relative(v.s)<-1);assert(p.gear<0);
 run(d,w,v=>relative(v.s)>2);assert(p.lap===1&&p.timing&&p.lastLap===0);
 const old=p.lapTime;d.pitRequest();
 run(d,w,v=>v.pit.service>.5);
 d.reset();assert(p.s>22&&p.d>16&&p.lapTime>=old);
 run(d,w,v=>relative(v.s)>188);assert.equal(p.pit.stops,1);
 // Directed impacts against a closed door, the back wall of the service
 // bay, its exit column and the fence from both sides. No penetration.
 for(const [t,x,yaw,ok] of [
   [-29,11.34,Math.PI/2,v=>v.d<14.11],[27,17,Math.PI/2,v=>v.d<21],
   [39,18,0,v=>-v.z<49],[2,10.85,-Math.PI/2,v=>v.x>8.6],
   [-24,3,Math.PI/2,v=>v.x<6.5]
 ]){
   const probe=makePhysics(...args),q=probe.state;
   Object.assign(q,{s:wrap(t),x,z:-t,d:x,yaw,speed:7,started:true});
   run(probe,w,v=>v.impact>.1,340);
   assert(ok(q),car+' invalid wall contact '+q.x+' '+q.z);
 }
 console.log(car,checks.join(', '),'— stop, timing, reverse, recovery, takeover and walls OK')
}

// Sample the final bend at three different headings. Check the powered guide
// only when it takes control. A late request must leave steering untouched.
if(process.argv.includes('--sweep')){
 let took=0,postponed=0;
 for(const [car,args] of Object.entries(fleet)){
   const speeds=args[1]?[50,70,90,110,125,145,155,170,185,200,215,235,250,275]:[50,65,80,95,110,125,135,150,165];
   for(let t=-218;t<=-119;t+=5)for(const km of speeds)for(const d of [-4.5,-2,0,2,4.5])for(const angle of [-.05,0,.05]){
     const q=sample(t),drive=makePhysics(...args),p=drive.state;
     const initial={s:wrap(t),x:q.x+d*q.rx,z:q.z+d*q.rz,d,yaw:Math.atan2(q.tx,-q.tz)+angle,
       speed:km/3.6,gear:km>180?5:km>130?4:3,started:true};
     Object.assign(p,initial);drive.pitRequest();drive.step(h,w);
     if(!p.pit.guiding){
       assert(p.pit.missed&&p.pit.request);
       const normal=makePhysics(...args);
       Object.assign(normal.state,initial);normal.step(h,w);
       for(const key of ['x','z','steer','throttle','brake','speed'])assert.equal(p[key],normal.state[key]);
       postponed++;continue
     }
     took++;
     const test=car+' s='+t+' v='+km+' d='+d+' angle='+angle;
     run(drive,w,s=>{
       assert(s.pit.guiding&&s.impact===0&&s.surface==='road',test);
       assert(!s.pit.limited||s.speed*3.6<60.1,test);
       return relative(s.s)>-48
     },2600)
   }
 }
 assert(took>11100&&postponed>0&&took+postponed===22200);
 console.log(took,'guided entries clear of barriers and under the speed limit,',postponed,'deferred without changing driver inputs')
}
