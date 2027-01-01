// Hold or release real directional keys every 125 ms. No analog control input.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {guide,runStep,start,held,names}=require('./runtime.cjs');
const records=[],events=[];
for(const assisted of [true,false])
for(let i=0;i<names.length;i++){
 const {dynamics,state:p,run}=start(i,assisted);let inc=0,off=0,concrete=0,maxError=0,maxBank=0,brakes=0,transitions=0,prev='';
 for(let tick=0;tick<120*50 && !run.ended;tick++){
   if(tick%15===0){
     const cmd=guide.command(p,dynamics.chassis);
     held.clear();
     const target=guide.at(p.s+Math.max(0,p.speed)*.3).speed;
     const u=Math.max(0,p.speed);
     if(assisted)held.add('KeyW')
     else{
       const speed=target*.7;
       if(u<speed-.05)held.add('KeyW');
       if(u>speed+.8)held.add('KeyS');
     }
     let range=(.019+.455/(1+.0072*u*u))*(1+(p.hybrid?.2:0))
     if(p.r26||p.w14)range=Math.min(range,Math.PI/10)
     inc+=Math.min(1,Math.max(-1,cmd.steer/range))
     if(Math.abs(inc)>.48){
       held.add(inc>0?'KeyD':'KeyA');
       inc-=Math.sign(inc)
     }
     if(names[i]==='sf26'&&!assisted)events.push(Array.from(held));
     const keys=Array.from(held).join(',');if(prev!==keys)transitions++;prev=keys;
   }
   runStep(1/120);
   if(p.offWheels>0)off++;
   if(p.concreteWheels===4)concrete++;
   if(p.brake>.1)brakes++;
   maxError=Math.max(maxError,Math.abs(p.d-guide.at(p.s).d));maxBank=Math.max(maxBank,p.bank*180/Math.PI)
 }
 const r={assisted,model:names[i],finished:run.ended,valid:run.valid,t:run.elapsed,end:p.s,rail:p.railHits,off,concrete_s:concrete/120,maxBank,maxError,braking_s:brakes/120,transitions};
 records.push(r);console.log(assisted,names[i],[r.t,r.end,r.maxError,r.maxBank,r.rail,r.off,r.concrete_s].map(n=>n.toFixed(2)).join(' '),r.valid);
}
fs.writeFileSync('../checks/keyboard.json',JSON.stringify(records,null,2)+'\n');
fs.writeFileSync('sf26-input.json',JSON.stringify(events));
assert(records.every(r=>r.finished&&r.valid&&r.rail===0&&r.off===0));
