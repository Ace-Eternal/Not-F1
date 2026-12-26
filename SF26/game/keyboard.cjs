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

module.exports=keyboard;
