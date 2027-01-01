// Distances are unwrapped in each session, including reverse travel. The
// first timing-line crossing is just the exit from the staggered grid.
let grandPrix=null;
const gpModels={
 mp421:['McLaren MP4-21',2006,'#ff7955'],
 rb14:['Red Bull RB14 · 33',2018,'#ffcb3c'],
 rb14d:['Red Bull RB14 Disruptobull · 3',2018,'#80d7ff'],
 w11:['Mercedes W11',2020,'#36dbcc'],rb20:['Red Bull RB20',2024,'#739eff'],
 x01:['UNO X-01 Unlimited',2026,'#f6b761'],
 w17:['Mercedes-AMG W17 · 63',2026,'#03d3b4'],
 mac26:['Cadillac MAC-26 · 11',2026,'#eae5dd'],
 w14:['Mercedes-AMG W14 · 44',2023,'#82e7c2'],
 sf26:['Ferrari SF-26 · 44',2026,'#ff4038'],
 rb22:['Red Bull RB22 · 03',2026,'#729ef9'],
 r26:['Audi R26 · Berlin',2026,'#e0ddd8'],'r26-27':['Audi R26 · 27',2026,'#ff532d'],
 amr26:['Aston Martin AMR26 · 14',2026,'#26c9a5']
};
const gpDrivers=[
 ['YOU','玩家本人'],['VER','Max Verstappen'],['HAM','Lewis Hamilton'],['RAI','Kimi Räikkönen'],
 ['MSC','Michael Schumacher'],['SEN','Ayrton Senna'],['PRO','Alain Prost'],['ALO','Fernando Alonso'],
 ['VET','Sebastian Vettel'],['LEC','Charles Leclerc'],['NOR','Lando Norris'],['PIA','Oscar Piastri'],
 ['RUS','George Russell'],['SAI','Carlos Sainz'],['RIC','Daniel Ricciardo'],['PER','Sergio Pérez'],
 ['BOT','Valtteri Bottas'],['ROS','Nico Rosberg'],['BUT','Jenson Button'],['MAS','Felipe Massa'],
 ['HAK','Mika Häkkinen'],['BAR','Rubens Barrichello'],['HIL','Damon Hill'],['MAN','Nigel Mansell'],
 ['LAU','Niki Lauda'],['HUN','James Hunt'],['CLA','Jim Clark'],['FAN','Juan Manuel Fangio'],
 ['ZHO','周冠宇'],['TSU','角田裕毅'],['ALB','Alexander Albon'],['GAS','Pierre Gasly'],['OCO','Esteban Ocon'],['HUL','Nico Hülkenberg']
];
// These are the same U markings and amber centres drawn by road.js. Leave
// two boxes clear so even pole can see the gantry from under the halo.
function gpSlot(i){return {s:-(12.5+4.5*i+3.56),d:i%2?2.57:-2.57}}
function gpVehicle(model){
 return makePhysics(true,true,false,model==='w11',model==='rb20',model==='mp421',true,model==='x01',model==='amr26'||model==='rb14'||model==='rb14d'||model==='w17'||model==='mac26'||model==='w14'||model==='sf26'||model==='rb22'||model==='r26'||model==='r26-27'?model:'')
}

// Smooth reference and braking envelopes. The driver steers and operates
// pedals; the same power, traction and suspension model moves all five cars.
function gpRoute(){
 const {n,step,at}=racingLine??=buildLine();
 const points=Array.from({length:n},(_,i)=>{
   const p=at(i),q=p.road;
   return {d:(p.x-q.x)*q.rx+(p.z-q.z)*q.rz,k:p.k,length:p.length}
 });
 const profiles=new Map();
 function speeds(model,pace){
   const key=model+pace;
   if(profiles.has(key))return profiles.get(key);
   const v=new Float64Array(n),hybrid=model==='amr26'||model==='w11'||model==='rb20'||model==='rb14'||model==='rb14d'||model==='w17'||model==='mac26'||model==='w14'||model==='sf26'||model==='rb22'||model==='r26'||model==='r26-27';
   const factor=[.81,.98,1.125][pace]*(model==='x01'?1.09:hybrid?1:.955);
   for(let i=0;i<n;i++){
     const p=points[i],k=Math.abs(p.k)*.85+Math.abs(at(i).road.k)*.15;
     v[i]=Math.min(92,Math.sqrt(15.9/Math.max(.001,k-.0031)))*factor
   }
   for(let j=2*n-1;j>=0;j--){
     const i=j%n,b=v[(i+1)%n],p=points[i];
     const brake=(10.4+.0028*b*b)*factor*(1-.35*clamp(Math.abs(p.k)*b*b/17,0,1));
     v[i]=Math.min(v[i],Math.sqrt(b*b+2*brake*p.length))
   }
   profiles.set(key,v);return v
 }
 function value(s,values){
   const f=wrap(s)/step,i=Math.floor(f),j=(i+1)%n;
   return values?mix(values[i],values[j],f-i):mix(points[i].d,points[j].d,f-i)
 }
 return {value,speeds}
}

function makeGrandPrix(entries,laps,seed){
 const L=trackLength,random=rng(seed),route=gpRoute();
 const field=entries.map((entry,i)=>{
   const motor=gpVehicle(entry.model),p=motor.state,slot=gpSlot(i);
   motor.place(slot.s,slot.d);
   const spec=motor.chassis;
   return {...entry,motor,p,slot,index:i,s:slot.s,settled:0,parked:false,
     offset:p.amr26?amr26Contact.offset:p.rb14?spec.centreOffset:p.sf26?.025:p.w17?.169:p.mac26?.273429:p.w14?.5155455:p.rb22?.2395:p.r26?(entry.model==='r26'?.24:.256):p.x01?.247:spec.front-spec.wheelbase*.5+(p.hybrid?.22:.13),
     length:spec.halfLength+spec.radius,width:spec.halfWidth+spec.radius,
     profile:route.speeds(entry.model,entry.pace),reaction:.18+random()*.24,
     bias:random()*.44-.22,launch:.86+.14*random(),commit:0,side:0,
     lock:0,cooldown:0,stuck:0,backing:0,tour:0,finish:0,contacts:0,passes:0,
     safe:slot.s,sessionBest:0,lapStart:0}
 });
 const driver=field.find(a=>a.player),spectating=!driver,me=driver||field[0];
 const event={field,me,spectating,auto:spectating,laps,phase:'ready',age:0,lights:0,time:0,order:field.slice(),
    message:'',notice:0,step,reset,pitRequest:me.motor.pitRequest,state:me.p};
 const empty=new Set(),reverse=new Set(['KeyS']),forwardKey=new Set(['KeyW']),delay=5.55+random()*2.4;
 const gas=keys=>keys.has('KeyW')||keys.has('ArrowUp');
 let arm=false;
 function phase(name){event.phase=name;event.age=0}
 function note(text,seconds=2){event.message=text;event.notice=seconds}
 function near(a,b){return relative(b.p.s-a.p.s)}
 function toGrid(a){return L+a.slot.s-a.s}
 // On the formation lap the driver's throttle opens progressively as the
 // car ahead pulls away. No automatic steering, braking or box capture.
 function warmLimit(a){
   const left=toGrid(a);
   let cap=left<55?10:29;
   if(a.index){
     const b=field[a.index-1],gap=b.s-a.s;
     if(left>30&&gap>=0&&!b.parked)cap=Math.min(cap,Math.max(0,b.p.speed+.85*(gap-8-.4*a.p.speed)))
   }
   return cap
 }
 function steering(a,look,offset){
   const p=a.p,q=sample(p.s+look),x=q.x+q.rx*offset-p.x,z=q.z+q.rz*offset-p.z;
   const heading=p.yaw+Math.atan2(p.lateral,Math.max(5,p.speed));
   const k=2*(x*Math.cos(heading)+z*Math.sin(heading))/Math.max(3,x*x+z*z);
   return Math.atan(k*(a.motor.chassis.wheelbase+.00073*p.speed*p.speed))
 }
 function pedals(a,steer,target,drs=false){
   const v=a.p.speed,e=target-v;
   const coast=.025+.27*smooth(14,70,v);
   return {steer,gas:clamp(coast+e*.52,0,1),brake:target<.04?1:clamp((-e-.06)*.22,0,1),drs}
 }
 function formation(a){
   const p=a.p,left=toGrid(a),v=Math.max(0,p.speed),look=5.1+.35*v;
   const depart=smooth(0,46,a.s-a.slot.s),enter=smooth(104,36,left-look);
   const weave=1.05*Math.sin(a.s*.067+a.index*.73)*(1-smooth(.002,.012,Math.abs(sample(p.s).k)));
   const lane=mix(a.slot.d,route.value(p.s+look)*.49+weave,depart);
   const d=mix(lane,a.slot.d,enter);
   let target=Math.min(29,route.value(p.s+v*.18,a.profile)*.78,Math.sqrt(6.1*Math.max(0,left-.1)),Math.max(0,left*1.35));
   // Keep the field together even when the human takes a corner slowly.
   // Leave a clear approach to the player's box for reversing or retrying.
   if(driver&&a.index<me.index){
     const lead=a.s-me.s-24*(me.index-a.index);
     target=Math.min(target,Math.max(0,me.p.speed+6-.24*lead));
   }
   if(driver&&a.index>me.index&&!me.parked)target=Math.min(target,Math.sqrt(6*Math.max(0,left-56)));
   if(event.age<a.index*.57)target=0;
   if(a.index){
     const front=field[a.index-1],gap=front.s-a.s;
     // Open the train into alternate lanes only once each car is aligned.
     if(!front.parked&&(left>26||Math.abs(p.d-front.p.d)<2.6)){
       const room=gap-7.8-.40*v;
       target=Math.min(target,Math.max(0,front.p.speed+.9*room),Math.sqrt(Math.max(0,front.p.speed**2+15*(gap-7))));
     }
   }
   return pedals(a,steering(a,look,d),target)
 }
 function traffic(a){
   const p=a.p,v=Math.max(0,p.speed);
   let next=null,gap=Infinity,tow=0;
   for(const b of field){
     if(b===a||b.finish)continue;
     const dist=near(a,b),across=Math.abs(p.d-b.p.d);
     if(dist>0&&dist<gap&&across<(v<12?2.8:5.4)){gap=dist;next=b}
     if(dist>3&&dist<65&&across<2.4)
       tow=Math.max(tow,(1-smooth(5,65,dist))*(1-smooth(.6,2.4,across))*smooth(16,46,b.p.speed))
   }
   p.tow=tow;
   p.allowDRS=(p.hybrid||p.x01)&&gap<Math.max(12,v)&&v>30&&Math.abs(sample(p.s+32).k)<.0045;
   a.ahead=next;a.gap=gap
 }
 function compete(a,h){
   const p=a.p,v=Math.max(0,p.speed),look=5.6+.32*v;
   const next=a.ahead,gap=a.gap,attack=a.attackLevel;
   const top=route.value(p.s+.19*v+1,a.profile);
   let target=top,offset=route.value(p.s+look)*.76+a.bias;
   offset=mix(a.slot.d,offset,smooth(0,80,a.s-a.slot.s));
   const bend=sample(p.s+Math.max(30,v*.95)).k,inside=Math.sign(bend);
   const braking=top<v+2&&v>32;
   a.commit=Math.max(0,a.commit-h);a.cooldown=Math.max(0,a.cooldown-h);
   // Commit to an open passing lane, checking the blind spot as well as
   // the car ahead. A late-braking attempt gets a smaller braking margin.
   const obstacle=next&&next.p.speed<5&&gap<Math.max(22,v*1.5)&&event.time>.7;
   if(!a.commit&&next&&(obstacle||gap<12+v*(.17+.08*attack)&&v>3&&event.time>1.35)&&
      (v>next.p.speed+.4||braking||next.p.speed<3||gap<10+attack*2)){
     let best=-Infinity;
     for(const side of [-1,1]){
       const lane=next.p.d+side*3.14;
       if(Math.abs(lane)>4.95)continue;
       let rating=-Math.abs(lane-p.d)*.32+(side===inside?.45*attack:0)-Math.abs(lane)*.12;
       for(const b of field)if(a!==b&&b!==next&&!b.finish){
         const ds=near(a,b);
         if(ds>-9&&ds<gap+8&&Math.abs(lane-b.p.d)<2.6)rating-=7
       }
       if(rating>best){best=rating;a.side=side}
     }
     if(best>-5){a.commit=obstacle?4.5:1.18+.35*attack;a.rival=next;a.passes++}
   }
   if(a.commit&&a.rival&&!a.rival.finish){
     const dist=near(a,a.rival);
     if(dist< -8||dist>Math.max(42,v*1.7))a.commit=0;
     else{
       offset=clamp(a.rival.p.d+a.side*3.25,-4.85,4.85);
       if(braking&&dist>0)target+=.5+.52*attack;
     }
   }
   // Leave room for cars alongside through the apex. Predict closing
   // speeds early enough to queue under brakes behind a blocked lane.
   let lo=-4.95,hi=4.95;
   for(const b of field){
     if(b===a||b.finish)continue;
     const ds=near(a,b),dd=p.d-b.p.d,across=Math.abs(dd);
     if(ds< -8||ds>95)continue;
     if(ds<8&&across>1.25){
       if(dd>0)lo=Math.max(lo,b.p.d+2.72);else hi=Math.min(hi,b.p.d-2.72)
     }
     if(ds>0&&across<2.58){
       const speed=Math.max(0,b.p.speed),reserve=6.15+v*(a.commit?.043:.115);
       if(speed<5&&(ds>6.8||across>1.82&&ds>4.7)&&Math.abs(offset-b.p.d)>2.7){
         target=Math.min(target,Math.max(3,1.3*(ds-5)+speed));continue
       }
       const cap=Math.sqrt(Math.max(0,speed*speed+2*(9+.002*v*v)*(ds-reserve)));
       target=Math.min(target,cap,Math.max(0,speed+1.25*(ds-reserve)))
     }
   }
   offset=lo>hi?clamp(p.d,-4.96,4.96):clamp(offset,lo,hi);
   if(a.commit||hi<4.95||lo> -4.95)target*=1-.105*smooth(.002,.014,Math.abs(bend));
   // Brief wheel lock under pressure reduces tyre capacity, lets the
   // nose run wide and delays the return to the reference line.
   if(!a.cooldown&&v>36&&p.brake>.24&&Math.abs(bend)>.006&&
      random()<h*(.009+.006*attack+(a.commit?.05:0))){
     a.lock=.34+.24*random();a.cooldown=23;a.outside=-inside;
     note(gpDrivers[a.driver][0]+'  ·  制动锁胎')
   }
   a.lock=Math.max(0,a.lock-h);p.lockup=a.lock>0;
   if(p.lockup)offset=a.outside*7.35;
   if(Math.abs(p.d)>5.55||p.surface!=='road')target=Math.min(target,18);
   if(event.time<1.85)target=Math.min(target,10+9*event.time);
   // Turn away from a standstill on a short sight line so the front wing
   // clears the stationary car before accelerating past it.
   const aim=obstacle&&a.commit&&v<12?3.3+.16*v:look;
   const c=pedals(a,steering(a,aim,offset),target,p.allowDRS);
   if(event.time<1.85)c.gas*=a.launch;
   if(p.lockup){c.gas=0;c.brake=1;c.steer*=.46}
   return c
 }
 // Separating-axis test for oriented cars, including the nose offset.
 // Resolve the shallowest overlap and exchange normal momentum. Parked
 // cars remain fixed so a late arrival cannot push them out of position.
 function contact(a,b){
   const p=a.p,q=b.p;
   if(a.finish||b.finish||a.parked&&b.parked||Math.abs(p.x-q.x)>8||Math.abs(p.z-q.z)>8)return;
   const ax=Math.sin(p.yaw),az=-Math.cos(p.yaw),bx=Math.sin(q.yaw),bz=-Math.cos(q.yaw);
   const dx=q.x+bx*b.offset-p.x-ax*a.offset,dz=q.z+bz*b.offset-p.z-az*a.offset;
   let depth=Infinity,nx=0,nz=0;
   for(const [x,z] of [[ax,az],[-az,ax],[bx,bz],[-bz,bx]]){
     const size=a.length*Math.abs(x*ax+z*az)+a.width*Math.abs(z*ax-x*az)+
                b.length*Math.abs(x*bx+z*bz)+b.width*Math.abs(z*bx-x*bz);
     const d=dx*x+dz*z,r=size-Math.abs(d);
     if(r<=0)return;
     if(r<depth){depth=r;nx=d>=0?x:-x;nz=d>=0?z:-z}
   }
   const u=a.parked?0:1/a.motor.chassis.mass,w=b.parked?0:1/b.motor.chassis.mass;
   const fa=ax*nx+az*nz,ra=ax*nz-az*nx,fb=bx*nx+bz*nz,rb=bx*nz-bz*nx;
   const speed=Math.max(0,p.speed*fa+p.lateral*ra-q.speed*fb-q.lateral*rb);
   function push(c,share,f,r){
     if(!share)return;
     const s=c.p;
     s.x+=(depth+.002)*nx*share;s.z+=(depth+.002)*nz*share;
     s.speed+=speed*share*1.04*f;s.lateral+=speed*share*1.04*r;
     s.impact=Math.max(s.impact,clamp(speed/12,0,1));
     const loc=nearRoad(s.x,s.z);s.s=loc.s;s.d=loc.d;s.y=roadY(s.s,s.d);
     if(speed>.9)c.contacts++
   }
   push(a,-u/(u+w),fa,ra);push(b,w/(u+w),fb,rb)
 }
 // A car boxed in by a stalled starter can need more steering distance.
 // Retreat only at walking speed and only if the corridor behind is clear.
 function clearStall(a,h){
   if(!a.backing&&a.p.gear<0){
     a.motor.step(h,forwardKey);return true
   }
   if(!a.backing&&(a.stuck<.85||!a.ahead||a.gap>10||a.ahead.p.speed>1.5))return false;
   const blocked=field.some(b=>{
     if(a===b||b.finish||Math.abs(a.p.d-b.p.d)>2.7)return false;
     const d=near(a,b);
     return d<0&&d> -8-Math.max(0,b.p.speed)*1.6
   });
   if(blocked||a.backing&&a.s<=a.backing){
     a.backing=0;
     if(a.p.gear<0){a.motor.step(h,forwardKey);return true}
     return false
   }
   if(!a.backing){a.backing=a.s-11;a.commit=0}
   a.motor.step(h,a.p.speed< -2.3?empty:reverse);
   return true
 }
 function recover(a){
   const warm=event.phase==='formation';
   let s=a.safe,d=0;
   if(!a.player&&!warm){
     s=Math.min(a.safe,a.s-12);
     const blocked=field.filter(b=>a!==b&&!b.finish&&Math.abs(near(a,b))<29);
     // Rejoin behind traffic on the widest free side of the road.
     const clear=d=>Math.min(...blocked.map(b=>Math.abs(d-b.p.d)),4.2)-Math.abs(d)*.05;
     d=[0,3.85,-3.85].sort((x,y)=>clear(y)-clear(x))[0]
   }
   if(warm&&toGrid(a)<45){s=L+a.slot.s-45;d=a.slot.d}
   if(warm&&a.player&&a.index&&a.s>field[a.index-1].s){
     s=Math.min(s,field[a.index-1].s-15)
   }
   if(warm&&a.s<a.slot.s+8){d=a.slot.d;s=a.slot.s}
   // Search backwards only. A recovery cannot earn any race distance.
   for(let i=0;i<12;i++){
     if(!field.some(b=>b!==a&&!b.finish&&Math.abs(relative(s-b.p.s))<7&&Math.abs(d-b.p.d)<2.65))break;
     s-=8
   }
   a.motor.place(s,d);a.s=a.safe=s;a.stuck=a.settled=a.lock=a.commit=a.backing=0;
   a.p.lockup=false;a.p.tow=0;
 }
 function reset(){
   if(spectating||me.parked||me.finish||!['formation','race'].includes(event.phase))return;
   recover(me);note('车辆已恢复  ·  W 继续驾驶')
 }
 function park(a,h){
   const p=a.p;
   const aligned=(!a.player||!a.index||field[a.index-1].s>a.s)&&Math.abs(toGrid(a))<(a.player?1.08:.65)&&Math.abs(p.d-a.slot.d)<(a.player?.62:.4)&&Math.cos(p.yaw)>.982;
   a.settled=aligned&&Math.abs(p.speed)<.21&&Math.abs(p.lateral)<.19?a.settled+h:0;
   if(a.settled>=.24){
     a.parked=true;
     Object.assign(p,{speed:0,lateral:0,yawRate:0,throttle:0,brake:1,gear:1,steer:0,
       pitch:0,roll:0,slip:0,shifting:0,wheelspin:0,drs:0,boost:0,harvest:0});
     if(p.x01)Object.assign(p,{energy:6,heat:32,thermalCut:false,mode:0,wing:0,boost:0,harvest:0});
     if(p.hybrid)Object.assign(p,{energy:4,recovered:0,deployed:0,das:0});
   }
 }
 function launch(keys){
   phase('race');event.lights=0;event.notice=0;
   arm=spectating||!gas(keys);
   for(const a of field){
     a.parked=false;a.s=a.safe=relative(a.p.s);a.stuck=0;
     if(a.p.rb14)a.p.launchHold=true;
     Object.assign(a.p,{lap:1,timing:true,lapTime:0,brake:0})
   }
 }
 function score(a,prev,h){
   const p=a.p;
   p.lapTime=event.time-a.lapStart;p.finishAge+=h;
   if(a.s<(a.tour+1)*L||prev>=a.s)return;
   const crossing=event.time-h*(a.s-(a.tour+1)*L)/(a.s-prev);
   a.tour++;p.lastLap=crossing-a.lapStart;a.lapStart=crossing;p.finishAge=0;
   p.lapTime=event.time-crossing;
   p.best=a.sessionBest=a.sessionBest?Math.min(a.sessionBest,p.lastLap):p.lastLap;
   if(p.hybrid)p.recovered=p.deployed=0;
   if(a.tour>=laps||event.winner){
     a.finish=crossing;p.timing=false;p.lapTime=p.lastLap;
     if(a.player)phase('results')
   }else p.lap=a.tour+1
 }
 function step(h,keys){
   if(event.phase==='results')return;
   advance(h,keys);
   if(!spectating&&event.phase==='results'){
     // At the player's flag, settle the remaining order with the same
     // fixed-step physics. Each backmarker finishes on the next crossing.
     for(let i=0;i<120*160&&field.some(a=>!a.finish);i++)advance(h,empty)
   }
 }
 function advance(h,keys){
   event.notice=Math.max(0,event.notice-h);
   if(event.phase==='ready'){
     if(spectating?event.age<1.8:!gas(keys)){event.age+=h;return}
     phase('formation')
   }
   event.age+=h;
   if(event.phase==='lights'){
     event.lights=clamp(Math.floor(event.age+.15),0,5);
     if(event.age>=delay)launch(keys);
     return
   }
   const warm=event.phase==='formation';
   if(!warm){
     event.time+=h;
     if(!gas(keys))arm=true;
     for(const a of field)if(!a.finish)traffic(a)
   }
   for(const a of field){
     const p=a.p;a.previous=p.s;
     if(a.parked)continue;
     if(a.finish){
       if(!a.player&&event.time-a.finish<4){
         const look=6+.32*p.speed;
         a.motor.step(h,empty,pedals(a,steering(a,look,route.value(p.s+look)*.72),32))
       }
       continue
     }
     if(a.player){
       // Pressing W during the red lights cannot trigger an automatic start.
       p.convoyCap=warm?warmLimit(a):Infinity;
       if(warm||arm)a.motor.step(h,keys)
     }else if(warm||event.time>=a.reaction){
       if(warm||!clearStall(a,h))a.motor.step(h,empty,warm?formation(a):compete(a,h))
     }
   }
   for(let i=0;i<field.length;i++)for(let j=i+1;j<field.length;j++)contact(field[i],field[j]);
   for(const a of field){
     if(a.parked||a.finish)continue;
     const p=a.p,prev=a.s,ds=relative(p.s-a.previous);
     if(Math.abs(ds)<2.2)a.s+=ds;else{recover(a);continue}
     const q=sample(p.s),forward=Math.sin(p.yaw)*q.tx-Math.cos(p.yaw)*q.tz;
     if(ds>0&&Math.abs(p.d)<5.3&&forward>.86&&p.impact<.1)a.safe=a.s;
     if(warm)park(a,h);else score(a,prev,h);
     if(!a.player&&!a.parked){
       const queued=warm&&(driver&&a.index>me.index&&!me.parked&&toGrid(a)<62||
         driver&&a.index<me.index&&a.s-me.s>20||a.index>0&&!field[a.index-1].parked&&field[a.index-1].s-a.s<12&&toGrid(a)>26);
       a.stuck=(!queued&&Math.abs(p.speed)<.4||forward<.15||Math.abs(p.d)>7.5)?a.stuck+h:0;
       if(a.stuck>(warm?3.4:6)||warm&&toGrid(a)< -1.3)recover(a)
     }
   }
   if(warm&&field.every(a=>a.parked))phase('lights');
   if(!warm){
     event.order.sort((a,b)=>a.finish&&b.finish?b.tour-a.tour||a.finish-b.finish:a.finish?-1:b.finish?1:b.s-a.s);
     if(event.order[0].finish)event.winner=event.order[0];
     if(spectating&&field.every(a=>a.finish))phase('results');
     if(!arm)note('松开油门，再按 W 起步',.08)
   }
 }
 return event
}
