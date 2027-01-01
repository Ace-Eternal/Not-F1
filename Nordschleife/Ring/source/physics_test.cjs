// Offline, deterministic 120 Hz regression. Run from Ring with a NumPy Python:
// PYTHON=/path/to/python node source/physics_test.cjs work/ribbon.npz all
// Optional second NPZ (fourth argument) supplies the surveyed guardrails.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const assert=require('node:assert/strict');
const src=__dirname,base=path.resolve(src,'..'),root=path.resolve(base,'../..');
const scratch=path.resolve(base,'work/physics');
fs.mkdirSync(scratch,{recursive:true});
const data=path.resolve(process.argv[2]||path.join(base,'work/ribbon.npz'));
const suite=process.argv[3]||'all',rails=process.argv[4]?path.resolve(process.argv[4]):'';
const py=process.env.PYTHON||'python3';
const read=name=>fs.readFileSync(path.join(src,name+'.js'),'utf8');
function python(source,args=[]){
 const result=cp.spawnSync(py,['-B','-c',source,...args],{cwd:src,encoding:'utf8',maxBuffer:16*1024*1024});
 if(result.error)throw result.error;
 if(result.status!==0)throw Error(result.stderr);
 return result.stdout;
}
const packed=path.join(scratch,'grid-'+process.pid+'.bin');
const fields=JSON.parse(python(`
import json,sys,numpy as np
from pathlib import Path
r=np.load(sys.argv[1])
names=['s','d','left','right','ci','co','style','joints','littleJoints']
a={k:r[k] for k in names if k in r}
v=r['v']
a['road']=v[:,:,[0,2,1]]*[1,1,-1]
if sys.argv[2]:
    w=np.load(sys.argv[2])
    for k in ['outer','inner','outerBase','innerBase','outerFlags','innerFlags','railReturns']:
        # Main rail paths share the Blender survey frame with v. The
        # supplementary returns are exported directly in the game frame.
        if k in w:a[k]=w[k][:,[0,2,1]]*[1,1,-1] if k in ('inner','outer') else w[k]
else:
    # Before survey of the barriers, extrapolate 2.4 metres from the lines.
    for name,col,offset in [('inner',0,-2.4),('outer',-1,2.4)]:
        base=a['road'][:,col].copy()
        rgt=(v[:,-1,:2]-v[:,0,:2])/(a['d'][:,-1:]-a['d'][:,:1])
        line=a['left' if col==0 else 'right']
        base[:,[0,2]]+=rgt*[1,-1]*(line+offset-a['d'][:,col])[:,None]
        a[name+'Base']=base[:,1].copy()
        base[:,1]+=1.12
        a[name]=base
desc={}
with open(sys.argv[3],'wb') as dst:
    for k,x in a.items():
        isbyte=k=='style' or k.endswith('Flags')
        x=np.ascontiguousarray(x,dtype='u1' if isbyte else '<f4')
        desc[k]=[isbyte,dst.tell(),x.size]
        dst.write(x.tobytes());dst.write(bytes((-dst.tell())%4))
print(json.dumps(desc))
`,[data,rails,packed]));
const raw=fs.readFileSync(packed),K={};
fs.unlinkSync(packed);
for(const [k,[byte,at,n]] of Object.entries(fields))K[k]=new (byte?Uint8Array:Float32Array)(raw.buffer,raw.byteOffset+at,n);
// Take the roster, chassis switches and dynamics from the same bundle. A
// separately built practice sector can have a different vehicle revision.
const section=python('from build import bundle;print(bundle(False))');
function cut(a,b){
 const i=section.indexOf(a),j=section.indexOf(b,i+1);
 assert(i>=0&&j>i);return section.slice(i,j)
}
const cores=cut('function makePhysics(','const ringBase=');
const names=[...cut('const carKeys=[','],factories=').matchAll(/'([^']+)'/g)].map(m=>m[1]);
for(const m of cut('const additions=[','];').matchAll(/\['([^']+)'/g))names.push(m[1]);
const switches=[...section.matchAll(/^const (?:audi|rb14)Key=[^;]+;/gm)].map(m=>m[0]).join('\n');
assert.equal(names.length,new Set(names).size);
assert(names.includes('sf26'));
const setup=`
'use strict';
${cut("const clamp=(x","const scene=new THREE.Scene()")}
${cores}
${read('contact')}
${read('guide')}
${read('lap')}
${cut("function carPhysics(demo=false)","// Axle offsets and tyre dimensions")}
${switches}
const options={watch:false},held=new Set(),records=new Map();
let speedProfile=1,assist,run,state,dynamics,selection;
const recordName=()=>carKeys[selection]+'.'+assist;
const getBest=()=>records.get(recordName())||0,storeSetting=(k,v)=>records.set(k,v);
const guide=makeGuide();
function start(name,braking=false,station=0,auto=true,profile=1){
 selection=carKeys.indexOf(name);assist=braking;speedProfile=profile;
 clearInput();dynamics=carPhysics();startRing(station,auto);
 return {run,dynamics,state};
}
return {start,startRing,runStep,setRingDemo,readTurn,steerEvent,clearInput,options,held,guide,records,trackLength,krContact,krOffset,
 nearRoad,roadY,sample,stationDelta,karOnSlab,krRailContact,toggleAssist(){assist=!assist}};
`;
const api=Function('K','carKeys',setup)(K,names);
const {start,startRing,runStep,setRingDemo,options,held,guide,records,trackLength:L,krContact,
       krOffset,nearRoad,roadY,sample,stationDelta,karOnSlab,krRailContact}=api;
const dt=1/120,models=process.env.CARS?.split(',')||names;
const report={survey:path.basename(data),barriers:rails?path.basename(rails):'provisional',samples:K.s.length,
              big:[K.joints[0],K.joints.at(-1)],little:[K.littleJoints[0],K.littleJoints.at(-1)]};
const log=(title,info)=>console.log(title,JSON.stringify(info,(_,v)=>typeof v==='number'?Math.round(v*10000)/10000:v));
log('survey',report);
function finite(p){
 if(!Number.isFinite(p.s+p.d+p.x+p.y+p.z+p.speed+p.bank+p.slope+p.yaw+p.yawRate+p.roll+p.heave+p.lateral))
   throw Error('Nonfinite dynamics at '+p.s);
}
function simulate(name,mode,spawn=0,laps=1,profile=1){
 const auto=mode==='auto',braking=mode==='assist';
 const {state:p,dynamics,run}=start(name,braking,spawn,auto,profile);
 let inc=0,off=0,err=0,where=0,top=0,brakes=0,dist=0,tick=0,cycles=0,prevKeys='',initial=0;
 let big=0,little=0,bank=0,minClear=Infinity;
 const timed=[];
 const priorBest=run.best;
 const cadence=Number(process.env.CADENCE||12);
 for(;tick<120*1200*(laps+1)&&run.completed<laps;tick++){
   if(!auto&&tick%cadence===0){
     const cmd=guide.command(p,dynamics.chassis);
     const wish=new Set();
     const u=Math.max(0,p.speed);
     const aim=guide.at(p.s+u*.34).speed*.74;
     if(braking||u<aim-.05)wish.add('KeyW');
     else if(u>aim+.9)wish.add('KeyS');
     const t=Math.max(0,Math.min(1,(u-80/3.6)/(70/3.6)));
     const b=Math.max(0,Math.min(1,(u-8)/16));
     const boost=p.hybrid?1+.225*b*b*(3-2*b):1;
     let lock=(.019+.455/(1+.0072*u*u))*(1+.25*t*t*(3-2*t))*boost;
     if(p.w17||p.sf26||p.w14||p.mac26)lock=Math.min(lock,Math.PI/10);
     inc+=Math.max(-1,Math.min(1,cmd.steer/lock));
     if(Math.abs(inc)>.49){
       wish.add(inc>0?'KeyD':'KeyA');
       inc-=Math.sign(inc);
     }
     for(const key of ['KeyW','KeyS'])if(wish.has(key))held.add(key);else held.delete(key);
     // The production input queue accepts only real digital press/release
     // events. It preserves short taps even when two occur in one video frame.
     for(const key of ['KeyA','KeyD'])if(!wish.has(key))api.steerEvent({code:key,timeStamp:tick*1000/120},false);
     for(const key of ['KeyA','KeyD'])if(wish.has(key))api.steerEvent({code:key,timeStamp:tick*1000/120},true);
     const current=[...wish].join(',');
     if(prevKeys!==current)cycles++;
     prevKeys=current;
   }
   api.readTurn(tick*1000/120);
   const s=p.s,energy=p.energy,previousBest=run.best;
   runStep(dt);finite(p);
   if(run.completed>timed.length){
     assert(run.completed===timed.length+1&&run.lap===run.completed+1);
     assert(run.elapsed>=0&&run.elapsed<dt+1e-10,'overlap at the timing stripe');
     assert(run.lastEnter>0&&run.lastExit>run.lastEnter&&run.last>run.lastExit);
     assert(!p.hybrid||Math.abs(p.energy-energy)<.012,'battery charge jumped at T13');
     if(auto)assert(!run.record&&!run.lastValid&&run.best===priorBest,'demo must not change records');
     else{
       assert(run.lastValid,'completed manual lap must be valid');
       assert.equal(run.best,previousBest?Math.min(previousBest,run.last):run.last);
       assert.equal(records.get(name+'.'+braking),run.best);
     }
     timed.push(run.last);
   }
   const ds=stationDelta(p.s,s);
   dist+=ds;
   if(p.offWheels)off++;
   if(p.brake>.12)brakes++;
   if(p.material==='concrete'){
     if(p.s>=report.big[0]&&p.s<=report.big[1])big+=ds;
     if(p.s>=report.little[0]&&p.s<=report.little[1])little+=ds;
   }
   const dev=Math.abs(p.d-guide.at(p.s).d);
   if(dev>err){err=dev;where=p.s}
   minClear=Math.min(minClear,p.d-krOffset(p.s,'left'),krOffset(p.s,'right')-p.d);
   bank=Math.max(bank,Math.abs(p.bank));top=Math.max(top,p.speed);
   if(run.timing&&!initial)initial=tick+1;
   if(process.env.TRACE&&Math.abs(p.s-Number(process.env.TRACE))<70&&tick%12===0)
     log('trace',[tick/120,p.s,p.d,p.speed,guide.at(p.s).speed,guide.at(p.s).curve,p.steer,p.brake,p.offWheels,p.rail]);
   if(p.railHits||p.offWheels===4||tick>120*12&&p.speed<.25||Math.abs(ds)>3)break;
 }
 if(!spawn&&run.completed===laps){
   const total=timed.reduce((a,b)=>a+b,0)+run.elapsed;
   assert(Math.abs(total-tick*dt)<1e-6,'time lost across repeated T13 crossings');
 }
 const result={name,mode,spawn,profile,cadence:auto?0:cadence,laps:run.completed,timed,lap:run.last,valid:run.lastValid,record:run.record,
   seconds:tick*dt,distance:dist,at:p.s,top:top*3.6,err,where,minClear,off,rail:p.railHits,
   bank:bank*180/Math.PI,big,little,braking:brakes*dt,cycles};
 log('drive',result);
 return result;
}
if(['all','demo','keys','manual','assist'].includes(suite)){
 report.drives=[];
 const modes=suite==='all'?['auto','assist','manual']:suite==='keys'?['assist','manual']:suite==='demo'?['auto']:[suite];
 for(const mode of modes)for(const name of models)report.drives.push(simulate(name,mode,Number(process.env.SPAWN||0),Number(process.env.LAPS||1),Number(process.env.PROFILE||1)));
}
const stations=[0,.4,L-.4, ...Array.from({length:52},(_,i)=>L*(i+.37)/52),
 ...[report.big,report.little].flatMap(([a,b])=>[a-6,a+4,(a+b)/2,b-3,b+8])];
function geometry(){
 let sMax=0,dMax=0,yMax=0,directYMax=0,where=0,yWhere=0,yCol=0,count=0;
 const n=K.s.length;
 for(let row=0;row<n;row++){
   for(let col=0;col<123;col++){
     const j=row*123+col,x=K.road[j*3],y=K.road[j*3+1],z=K.road[j*3+2];
     const p=nearRoad(x,z);
     const err=Math.abs(stationDelta(p.s,K.s[row]));
     if(err>sMax){sMax=err;where=K.s[row]}
     dMax=Math.max(dMax,Math.abs(p.d-K.d[j]));
     const dy=Math.abs(roadY(p.s,p.d)-y);
     if(dy>yMax){yMax=dy;yWhere=K.s[row];yCol=col}
     directYMax=Math.max(directYMax,Math.abs(roadY(K.s[row],K.d[j])-y));
     count++;
   }
 }
 const a=sample(-.01),b=sample(.01);
 const seam=Math.hypot(a.x-b.x,a.z-b.z,a.y-b.y);
 const tangent=Math.hypot(a.tx-b.tx,a.tz-b.tz);
 // Each principal beam is sampled on the road's own transverse axis.
 // Catch a swapped elevation/northing before it becomes a spurious impact.
 let railAlongMax=0;
 for(let i=0;i<n;i++)for(const name of ['inner','outer']){
   const q=krContact.frame(K.s[i]),rail=K[name],base=K[name+'Base'];
   const dx=rail[i*3]-q.x,dz=rail[i*3+2]-q.z;
   railAlongMax=Math.max(railAlongMax,Math.abs(dx*q.tx+dz*q.tz));
   if(base)assert(rail[3*i+1]>base[i]&&rail[3*i+1]-base[i]<2.5,'guardrail elevation');
 }
 assert(railAlongMax<.015,'guardrail does not match its survey cross section');
 const result={count,sMax,dMax,yMax,directYMax,where,yWhere,yCol,seam,tangent,railAlongMax};
 log('grid',result);
 assert(seam<.04&&tangent<.006,'T13 seam discontinuity');
 assert(directYMax<.0001&&sMax<.015&&dMax<.004&&yMax<.005,'survey inversion error');
 return result;
}
function collision(){
 const offsets={sf26:.025,w14:.5155455,rb20:.358,x01:.247,mp421:.323,w17:.169,mac26:.273429,
   rb22:.2395,r26:.24,'r26-27':.256,w11:.356,e20:.323};
 const issues=[];
 let cases=0,hits=0,maxResidual=0,maxSpeed=0,skipped=0,directedHits=0,opposite=0;
 for(const name of models){
   const {dynamics:d,state:p}=start(name,false,0,false);
   const ch=d.chassis;
   for(const st of stations.filter((_,i)=>i<3||i%3===0))for(const side of [-1,1]){
     const wall=side<0?'inner':'outer';
     const flag=K[wall+'Flags'];
     if(flag&&Array.from({length:29},(_,i)=>flag[sample(st+i-14).i]&1).some(x=>!x)){skipped++;continue}
     const station=krContact.frame(st);
     const distance=krContact.index().edges[wall].d;
     const beamD=distance[station.i]*(1-station.f)+distance[station.i+1]*station.f;
     const axis=K[wall],a=3*krContact.frame(st-1.5).i,b=3*krContact.frame(st+1.5).i;
     const beamYaw=Math.atan2(axis[b]-axis[a],axis[a+2]-axis[b+2]);
     for(const speed of [18,54,95])for(const angle of [.72,Math.PI/2])for(const directed of [false,true]){
       // Keep the original unsteered shots from the guide. In wide infields
       // a tangent can entirely miss the inside wall and meet the opposite
       // one much later. Test every intended face separately as well, from
       // 5 m inside its actual position and relative to its own tangent.
       d.place(st,directed?beamD-side*5:guide.at(st).d);
       p.speed=speed;p.yaw=(directed?beamYaw:p.yaw)+side*angle;cases++;
       let first=-1,bad='';
       if(krRailContact(p,offsets[name],ch.halfLength,ch.halfWidth,ch.radius))bad='overlapping launch';
       for(let i=0;i<(directed?300:1200);i++){
         d.step(dt,held);finite(p);
         if(p.rail&&first<0){
           first=i;hits++;maxSpeed=Math.max(maxSpeed,speed);
           if(directed){
             if(p.rail!==wall)bad='wrong face';else directedHits++;
           }else if(p.rail!==wall)opposite++;
         }
         if(first>=0){
           const edge=krRailContact(p,offsets[name],ch.halfLength,ch.halfWidth,ch.radius);
           if(edge){maxResidual=Math.max(maxResidual,edge.depth);if(edge.depth>.001)bad='residual'}
           if(i>first+14)break;
         }
       }
       if(first===-1)bad='no hit';
       if(bad)issues.push({name,st,side,speed,angle,directed,s:p.s,d:p.d,bad});
     }
   }
 }
 const result={cases,hits,directedHits,opposite,skipped,maxSpeed,maxResidual,issues:issues.length};
 log('barriers',result);
 if(issues.length)log('examples',issues.slice(0,4));
 assert(!issues.length && hits===cases && directedHits*2===cases,'guardrail misses or penetration');
 return result;
}
function entries(){
 let cases=0,maxError=0,maxMove=0,off=0;
 const issues=[];
 for(const name of models){
   for(const st of stations){
     const {dynamics:d,state:p,run}=start(name,true,st,false);
     assert.equal(p.started,false);assert.equal(run.timing,st===0);
     assert(Math.abs(stationDelta(p.s,st))<1e-7);
     const saved=[p.x,p.y,p.z,p.yaw,p.s,p.d];
     held.add('KeyW');
     for(let i=0;i<62;i++)runStep(dt);
     held.clear();
     const live=[p.x,p.y,p.z,p.speed,p.yaw,p.s];
     setRingDemo(true);
     assert.deepEqual([p.x,p.y,p.z,p.speed,p.yaw,p.s],live);
     let distance=0,bad='';
     for(let i=0;i<1800&&distance<172;i++){
       const x=p.x,y=p.y,z=p.z,s=p.s;
       runStep(dt);finite(p);
       maxMove=Math.max(maxMove,Math.hypot(p.x-x,p.y-y,p.z-z));
       maxError=Math.max(maxError,Math.abs(p.d-guide.at(p.s).d));
       if(p.offWheels)off++;
       distance+=stationDelta(p.s,s);
       if(p.railHits||p.offWheels===4){bad='off-road';break}
     }
     if(distance<172)bad=bad||'stalled';
     if(bad)issues.push({name,st,bad,s:p.s,d:p.d});
     assert(!run.record&&run.completed===0);
     const motion=[p.x,p.y,p.z,p.speed,p.yaw,p.s];
     setRingDemo(false);
     assert.deepEqual([p.x,p.y,p.z,p.speed,p.yaw,p.s],motion);
     d.reset();
     assert.deepEqual([p.x,p.y,p.z,p.yaw,p.s,p.d],saved);
     assert(!p.started&&p.speed===0&&p.railHits===0);cases++;
   }
 }
 const result={stations:stations.length,cases,off,maxMove,maxError,issues:issues.length};
 log('entries',result);
 if(issues.length)log('examples',issues.slice(0,5));
 assert(!issues.length&&maxMove<1.5,'entry and handover');
 return result;
}
function boundaries(){
 let count=0;
 for(const name of models){
   records.clear();
   const {state:p,dynamics:d,run:r}=start(name,false,0,false);
   for(let i=0;i<120;i++)runStep(dt);
   assert(!p.started&&r.elapsed===0);
   held.add('ArrowDown');
   for(let i=0;i<220;i++)runStep(dt);
   assert(p.s>L-100&&p.s<L&&p.gear<0&&r.completed===0&&p.wrongWay,name+' reverse across T13');
   held.clear();held.add('ArrowUp');
   for(let i=0;i<720&&p.s>L-100;i++)runStep(dt);
   assert(p.s<3&&r.elapsed>1&&r.completed===0&&r.lap===1&&!r.valid&&records.size===0,name+' backtrack');
   const partial=start(name,false,L-.12,false);
   held.add('KeyW');
   for(let i=0;i<240&&!partial.run.timing;i++)runStep(dt);
   assert(partial.run.timing&&partial.run.valid&&partial.run.elapsed<dt&&partial.run.completed===0);
   assert(partial.state.checkpoint===0&&partial.state.s<1);
   const g=start(name,false,0,false);
   held.add('KeyW');for(let i=0;i<120;i++)runStep(dt);
   api.toggleAssist();runStep(dt);
   assert(!g.run.valid&&g.run.reason.includes('辅助'));
   const a=start(name,false,0,false);
   held.add('KeyW');runStep(dt);setRingDemo(true);setRingDemo(false);runStep(dt);
   assert(!a.run.valid&&a.run.reason==='示范驾驶');
   const jump=start(name,false,0,false);
   jump.dynamics.place(L-.05);jump.state.speed=26;held.add('KeyW');runStep(dt);
   assert(!jump.run.valid&&!jump.run.record&&!jump.run.completed&&records.size===0,'skipped sector');
   count++;
 }
 // Exercise a deliberate access opening even if the fitted steel is
 // continuous at T13. The test-only return sits 5 m beyond the apron.
 const flags=new Uint8Array(K.s.length).fill(1);
 for(let i=0;i<K.s.length;i++)if(Math.abs(stationDelta(K.s[i],0))<20)flags[i]=0;
 const d=K.d[122]+5;
 const ends=[-10,10].flatMap(s=>{
   const q=sample(s);return [q.x+d*q.rx,roadY(s,d),q.z+d*q.rz];
 });
 const test=Function('K','carKeys',setup)({...K,outerFlags:flags,railReturns:new Float32Array([0,...ends])},names);
 for(const name of models){
   const {dynamics,state:p,run}=test.start(name,false,0,false);
   dynamics.place(0,K.d[122]+1.3);
   assert.equal(p.offWheels,4);
   test.runStep(dt);
   assert(!run.valid&&run.reason.includes('四轮')&&!p.railHits,'course limits at gap');
   dynamics.reset();dynamics.place(0,0);p.speed=50;p.yaw+=Math.PI/2;
   for(let i=0;i<120&&!p.rail;i++)dynamics.step(dt,test.held);
   assert.equal(p.rail,'return','missing recessed rail or invisible wall in access opening');
 }
 const result={models:count,stationary:true,reverse:true,recross:true,practiceCross:true,
   offTrack:true,railOpening:true,railReturn:true,
   assistSwitch:true,demoSwitch:true,skippedGate:true};
 log('boundaries',result);
 return result;
}
if(['all','geometry'].includes(suite))report.grid=geometry();
if(['all','collision'].includes(suite))report.collision=collision();
if(['all','entries'].includes(suite))report.entries=entries();
if(['all','boundaries'].includes(suite))report.boundaries=boundaries();
if(report.drives?.some(d=>d.laps!==Number(process.env.LAPS||1)||d.rail||d.off||d.valid!==(d.mode!=='auto')))process.exitCode=1;
fs.writeFileSync(path.join(scratch,path.basename(data,'.npz')+'-'+suite+'.json'),JSON.stringify(report,null,2)+'\n');
