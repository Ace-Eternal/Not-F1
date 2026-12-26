// Distances in the road frame. On this straight +d is +x and +s is -z.
// The slabs, centre stripe, contact hulls, optional guide and timing displays
// all use the same survey points. The racing surface remains continuous.
const PIT=Object.freeze({
 preview:-195,entry:-80,exit:110,limit:60/3.6,merge:186,lane:11.22,
 facade:15.51,back:22.26,start:13.07,end:50.45,jamb:.555,
 stop:31.76,stall:18.48,seconds:3.4
});
function pitPath(t,box=true){
 const fast=PIT.lane-8.02*(1-smooth(-163,-93,t))-8.72*smooth(118,PIT.merge,t);
 const pullIn=smooth(4.8,28.2,t)*(1-smooth(35.32,58.72,t));
 return fast+(box?(PIT.stall-PIT.lane)*pullIn:0)
}
function pitState(){
 return {practice:false,request:false,guiding:false,lane:false,limited:false,
  service:0,stops:0,done:false,exitAge:99,manual:false,visit:false,missed:false,
  box:true,from:null}
}
// Budget for braking and a lateral transfer before the splitter. If a call
// comes too late, keep the request but never steer the car at the pit wall.
function canTakeEntry(p,t,v){
 const q=sample(p.s),angle=p.yaw-Math.atan2(q.tx,-q.tz);
 const sideways=v*Math.sin(angle)+p.lateral*Math.cos(angle);
 const inside=p.d+Math.min(0,sideways)*1.22;
 if(inside< -6.15||Math.cos(angle)<.96||p.impact>.1||p.wrongWay)return false;
 const lateral=Math.max(0,PIT.lane-inside);
 const brake=p.formula?18:p.sport?7.5:6.7;
 const shift=p.formula?11.8:7.3;
 const slowing=Math.max(0,(v*v-PIT.limit**2)/(2*brake));
 const transfer=Math.sqrt(lateral/shift)*Math.max(16,v)*1.21;
 // Road cars can accelerate enough to run wide on a tight pit approach.
 // Check the room to straighten the wheels even at a low initial speed.
 const straighten=14+(p.formula?1.82:3.86)*lateral;
 return PIT.entry-t>=Math.max(38,straighten,10+slowing+.1*v,10+transfer)
}
function approachPath(a,t){
 if(!a.from||t>=-92)return pitPath(t,a.box);
 return mix(a.from.d,PIT.lane,smooth(a.from.s,-92,t))
}
function inGarage(t){
 return t>PIT.start+PIT.jamb&&t<PIT.end-PIT.jamb
}
function garageEdge(t){
 return inGarage(t)?PIT.back:PIT.facade
}
function pitControls(p,h,length,rear,steering){
 const a=p.pit,t=relative(p.s),v=Math.abs(p.speed);
 a.exitAge+=h;
 const split=p.d>7.5&&t>=PIT.entry&&t<PIT.exit;
 const apron=t>-161&&t<PIT.entry&&p.d>6.62;
 const merge=t>=PIT.exit&&t<PIT.merge&&p.d>5.92;
 a.lane=split||apron||merge;
 a.limited=split;
 if(split)a.visit=true;
 if(t< -230||t>=0||!a.request||a.lane)a.missed=false;
 if(!a.guiding&&!a.missed&&a.request&&!a.lane&&t>=-218&&t<0&&
    (t>=-118||(!steering&&!canTakeEntry(p,t,v))))a.missed=true;
 // Steering always overrides an assisted line. A request made earlier in the
 // lap waits until the approach. Never try to cross a closed pit wall.
 if(a.request&&!a.guiding&&!a.missed&&!steering&&(
    (t>=-218&&t<-118&&!p.wrongWay&&Math.cos(p.yaw)>.8)||
    (a.lane&&t>=-118&&Math.cos(p.yaw)>.84))){
   a.guiding=true;
   a.box=t<7||p.d>14.9||a.done;
   a.from=t< -118&&Math.abs(p.d-pitPath(t))>.45?{s:Math.max(t,-170),d:p.d}:null
 }
 if(a.guiding&&(steering||p.gear<0||p.wrongWay||p.impact>.12||
    (t>=PIT.entry&&t<PIT.exit&&!split))){
   a.request=a.guiding=false;a.manual=true
 }
 if((a.visit||a.guiding)&&(t>=PIT.merge||t< -251)){
   if(t>=PIT.merge&&t<PIT.merge+1)a.exitAge=0;
   a.request=a.guiding=a.done=a.visit=a.manual=false;
   a.service=0
 }
 if(!a.lane&&!a.guiding)return null;
 const away=PIT.stop-t,side=p.d-PIT.stall;
 const inBox=Math.abs(away)<1.35&&Math.abs(side)<1.04&&Math.cos(p.yaw)>.955;
 // Service starts only when all four wheels are settled on the marked mat.
 // The brake stays engaged until the release light switches to green.
 if(!a.done&&(a.service>0||inBox&&v<.23&&Math.abs(p.lateral)<.24)){
   a.service=Math.min(PIT.seconds,a.service+h);
   if(a.service>=PIT.seconds){a.done=true;a.stops++}
   else return {power:0,brake:1,steer:0,hold:true}
 }
 let cap=split?PIT.limit:Infinity,target=null;
 const garage=inGarage(t)&&p.d>14.35;
 if(garage)cap=30/3.6;
 const decel=p.formula?10.6:p.sport?7.5:5.4;
 if(apron&&p.d>7.78)cap=Math.sqrt((PIT.limit-.15)**2+2*decel*Math.max(0,PIT.entry-t-6));
 if(a.guiding){
   // Pure pursuit from the rear axle, using the real wheelbase. The guide
   // can remove power and brake but never adds throttle on its own.
   const aim=clamp(3.46+v*.37,3.5,28),sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
   const rearS=t-rear*cs;
   const pullIn=a.box;
   const to=sample(rearS+aim),d=approachPath(a,rearS+aim);
   const dx=to.x+d*to.rx-p.x+rear*sn,dz=to.z+d*to.rz-p.z-rear*cs;
   target=Math.atan(2*length*(dx*cs+dz*sn)/Math.max(2,dx*dx+dz*dz));
   if(t<PIT.entry){
     cap=Math.min(29,Math.sqrt((PIT.limit-.15)**2+2*decel*Math.max(0,PIT.entry-t-6)));
   }else if(t<PIT.exit){
     const wantBox=pullIn&&t<88;
     if(wantBox){
       cap=Math.min(cap,Math.sqrt(7.22**2+9*Math.max(0,-t-1.5,t-57)));
       if(!a.done&&away>=-1.25)cap=Math.min(cap,Math.sqrt(7.04*Math.max(0,away-.05)));
     }
   }else cap=21+7*smooth(145,185,t)
 }
 // Limit the requested driveline torque instead of clamping coordinates or
 // velocity. A late entry still has a finite braking distance on a wet track.
 const brake=clamp((v-cap+.045)*(p.formula?.32:.52),0,1);
 const power=clamp((cap-v)*(p.formula?.59:.89),0,1);
 return {power,brake,steer:target,hold:false}
}

// Instrument wording follows the language used by the rest of the cockpit.
function pitMessage(p){
 const a=p.pit,t=relative(p.s),dist=PIT.stop-t;
 if(!p.started)return a.practice?['PIT PRACTICE','Hold W to drive  ·  A / D to take over','guide']:null;
 const how=a.guiding?'ASSIST':'MANUAL';
 if(a.service>0&&!a.done)return ['HOLD   '+(PIT.seconds-a.service).toFixed(1)+' s','Service in progress','red',a.service/PIT.seconds];
 if(a.exitAge<2.2)return ['PIT OUT','Back on circuit','green'];
 if(a.done&&dist> -5)return ['GO  ·  '+PIT.seconds.toFixed(1)+' s',a.guiding?'W to leave the box':'W to leave  ·  Steer left','green',1];
 if(a.limited){
   const garage=inGarage(t)&&p.d>14.35;
   if(Math.abs(p.speed)>(garage?30.9:60.9)/3.6)return ['BRAKE','Limit  '+(garage?30:60)+' km/h','red'];
   if(!a.guiding&&garage&&!a.done&&dist< -1.35&&p.d>16.5)return ['BOX BEHIND','Hold S to reverse  ·  '+(-dist).toFixed(1)+' m','guide'];
   if(Math.abs(dist)<1.35&&Math.abs(PIT.stall-p.d)<1.04&&!a.done){
     if(Math.cos(p.yaw)<=.955)return ['STRAIGHTEN','Point the nose along the yellow line','guide'];
     return ['STOP','Brake on the yellow marks','red']
   }
   if(!a.done&&dist> -1.35){
     const unit=dist<10?Math.max(0,dist).toFixed(1):Math.round(dist);
     const cue=a.guiding?'A / D to steer':garage?'Brake on marks':t<7?'B to assist':t<24?'Turn right':'Keep straight';
     return ['BOX   '+unit+' m',how+'   ·   '+(garage?'30':'60')+' km/h  ·  '+cue,'guide'];
   }
   if(garage&&!a.guiding)return ['TURN LEFT','Exit along the yellow line','green'];
   return ['PIT EXIT   '+Math.round(PIT.exit-t)+' m',how+'   ·   '+(garage?'30':'60')+' km/h','green'];
 }
 if(a.lane||a.guiding){
   if(t>=PIT.exit)return ['MERGE LEFT',how+'   ·   Follow the exit line','green'];
   return ['PIT IN   '+Math.max(0,Math.round(PIT.entry-t))+' m',how+'   ·   60 km/h at the line','guide']
 }
 if(a.request&&a.missed)return ['BOX NEXT LAP','Stay on track  ·  B to cancel','guide'];
 if(a.request)return ['BOX THIS LAP','B to cancel  ·  Right after final turn','guide'];
 if(t> -298&&t< -165&&!a.manual&&!p.wrongWay)return ['PIT ENTRY  ↗','B to request a stop','guide'];
 return null
}
