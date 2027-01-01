function makeCameras(){
 // Drag relative to the initial pointer, so releasing always lets the eyes
 // settle back on the bend. The cockpit and the showroom never share a drag.
 const head={id:null,x:0,y:0,pan:0,tilt:0};
 const driving=()=>!options.paused&&!options.inspect&&options.view===1;
 function release(){
   if(head.id!==null&&canvas.hasPointerCapture?.(head.id))canvas.releasePointerCapture(head.id);
   head.id=null;head.pan=head.tilt=0;
 }
 canvas.addEventListener('pointerdown',e=>{
   if(!driving()||e.button!==0||head.id!==null||!e.isPrimary)return;
   head.id=e.pointerId;head.x=e.clientX;head.y=e.clientY;
   canvas.setPointerCapture?.(head.id);e.preventDefault()
 });
 canvas.addEventListener('pointermove',e=>{
   if(head.id!==e.pointerId)return;
   if(!driving()){release();return}
   head.pan=clamp((e.clientX-head.x)*3.04/Math.min(innerWidth,innerHeight*1.79),-1.176,1.176);
   head.tilt=clamp((head.y-e.clientY)*1.41/innerHeight,-.512,.526)
 });
 for(const evt of ['lostpointercapture','pointerup','pointercancel'])
    canvas.addEventListener(evt,e=>{if(e.pointerId===head.id)release()});
 addEventListener('blur',release);
 let vertical=0,focus=0,detail=0;
 const targets=new WeakMap(),gaze=vec(),palm=vec();
 function dashTargets(root,v){
    if(!targets.has(root))targets.set(root,{
       hub:root.getObjectByName((v.mp421||v.hybrid)?'Rack':v.x01?'UNOwheel':v.formula?'F97wheel':'Wheel'),
       left:root.getObjectByName((v.mp421||v.hybrid)?'HandL':'Left glove'),
       right:root.getObjectByName((v.mp421||v.hybrid)?'HandR':'Right glove')
    });
    return targets.get(root)
 }
 let gSide=0,gLong=0,glance=0,look=0,thump=0,lastSpeed=0,lastGear=0;
 let springDir=0,omega=0,station=-1,bank=0,grade=0,osc=0,previous=0;
 const target=vec(),aim=vec(),eye=vec(),forward=vec(),sky=vec(0,1,0);
 const stations=Math.round(trackLength/54),interval=trackLength/stations;
 const hold=(x,y,k,h)=>mix(x,y,1-Math.exp(-h*k));
 return function place(v,mode,dt,snap){
  if(woodlandTrip)return woodlandTrip.place(dt,snap);
  if(head.id!==null&&(!driving()||snap))release();
  if(mode!==1)focus=detail=0;
  let speed=clamp(Math.abs(v.speed)/(v.formula?87:v.sport?68:48),0,1),jolt=v.impact;
  osc+=dt*(27+Math.abs(v.speed)*1.13);let bob=.0028*speed*Math.sin(osc)+jolt*.022*Math.cos(osc*2.6);
  if(snap){omega=0;springDir=v.yaw;grade=v.slope;bank=v.bank;station=-1;previous=v.brake}
  let error=Math.atan2(Math.sin(v.yaw-springDir),Math.cos(v.yaw-springDir));
  for(let t=dt;t>1e-6;t-=.01){
   const h=Math.min(.01,t);
   omega+=(error*208-omega*27.8)*h;springDir+=omega*h;error-=omega*h;
  }
  previous=hold(previous,v.brake,7,dt);bank=hold(bank,v.bank,9,dt);grade=hold(grade,v.slope,9,dt);
  camera.up.copy(sky);
  let fov,aspect=camera.aspect;
  if(mode===0){
   let dx=Math.sin(springDir),dz=-Math.cos(springDir),dist=(v.r26?6.32:v.x01?6.53:v.rb20?6.57:v.hybrid?6.77:v.formula?5.97:v.sport?6.09:5.79)+.59*speed-previous*.145;
   const lateral=clamp(v.lateral*.034,-.3,.3);
   eye.set(v.x-dx*dist-dz*lateral,v.y+(v.x01?2.08:v.hybrid?2.08:v.formula?1.91:v.sport?2.093:2.155)-dist*grade+bob+speed*.13+v.heave*.42,v.z-dz*dist+dx*lateral);
   // Keep the spring arm on the driver's side of solid barriers, including the pit divider.
   let q=nearRoad(eye.x,eye.z),limitD=limit(q.s,q.d>0?1:-1)-.46,bound=clamp(q.d,-limitD,limitD),ss=relative(q.s);
   if(ss>-82&&ss<112){
     if(v.d<7.5)bound=Math.min(bound,6.94);
     else{
       // Slide along the outer pillar when looking through the door. The
       // front wheels clear it several metres before the chase camera does.
       const access=smooth(PIT.start+.91,PIT.start+4,ss)*(1-smooth(PIT.end-4,PIT.end-.91,ss));
       bound=clamp(q.d,8.29+pitExtension(ss),mix(15.08,PIT.back-.78,access));
       eye.y-=.36*access*smooth(13.5,16.25,bound);
     }
   }
   if(Math.abs(bound-q.d)>.001){let p=sample(q.s);eye.x+=p.rx*(bound-q.d);eye.z+=p.rz*(bound-q.d)}
   eye.y=Math.max(eye.y,roadY(q.s,bound)+1.22);
   const pitch=(v.formula?-.143:-.142)+.91*grade+v.pitch*.21-.011*previous;
   target.set(v.x+dx*7+Math.cos(v.yaw)*v.yawRate*.71,eye.y+Math.tan(pitch)*(dist+7),v.z+dz*7+Math.sin(v.yaw)*v.yawRate*.71);
   fov=Math.max(48.4,2*Math.atan(.63/aspect)*180/Math.PI)+speed*6.5;
  } else if(mode===1){
   // The eye point stays in the sprung chassis frame, including through the
   // crests. A damped neck opposes transverse and longitudinal acceleration.
   let corner=clamp(v.yawRate*v.speed/9.81,-4.5,4.5);
   const a=snap||!dt?0:clamp((v.speed-lastSpeed)/(dt*9.81),-5,2.1);
   const demand=clamp(v.yawRate*.092+v.steer*.118,-.126,.126)*smooth(2,12,Math.abs(v.speed));
   if(snap){gSide=corner;gLong=0;glance=demand;thump=0;lastGear=v.gear}
   lastSpeed=v.speed;
   if(lastGear!==v.gear)thump=1;
   lastGear=v.gear;thump*=Math.exp(-dt*22);
   gSide=hold(gSide,corner,10,dt);gLong=hold(gLong,a,13,dt);glance=hold(glance,demand,8.8,dt);
   const curb=Math.max(curbLoad(v,-1),curbLoad(v,1))*speed;
   const rough=(v.surface==='road'?0:.0036)*speed;
   const vibration=(.00069*speed+rough)*Math.sin(osc*1.27)+curb*.0024*Math.sin(v.s*11.78)
      +(.00017+.00014*speed)*Math.cos(osc*.71)+jolt*.009*Math.cos(osc*2.6)-.0017*thump;
   const driver=car.cabin;
   const watching=held.has('KeyZ'),direction=Number(held.has('KeyE'))-Number(held.has('KeyQ'));
   const toward=head.id!==null?clamp(1.4*head.pan,-1,1):direction;
   focus=snap?Number(watching):hold(focus,Number(watching),13.6,dt);
   detail=snap?toward:hold(detail,watching?toward:0,11.9,dt);
   const want=watching?0:head.id!==null?head.pan:direction*(v.formula?.917:.89);
   look=snap?want:hold(look,want,11.4,dt);
   vertical=snap?0:hold(vertical,head.tilt,13.6,dt);
   if(car.eyeY)eye.set(0,car.eyeY,car.eyeZ);else if(v.formula)eye.set(0,v.x01?.75:v.mp421?.697:v.hybrid?.754:.794,v.x01?-.442:v.mp421?-.25:v.hybrid?-.525:-.015);
   else eye.copy(driver.eye);
   if(v.mac26&&grandPrix)eye.z+=.078;
   if(v.w14&&grandPrix)eye.z+=.052;
   // AMR26 镜面靠近眼位。正赛后移 9 cm，为两侧镜壳留出画幅，单人驾驶沿用模型眼位。
   if(v.amr26&&grandPrix)eye.z+=.09;
   if(v.rb14&&grandPrix)eye.z+=.028;
   eye.x-=clamp(gSide*(v.formula?.0045:.012),-.019,.019);
   eye.x+=.047*Math.sin(look);
   eye.z+=.047*(1-Math.cos(look)*Math.cos(vertical));
   eye.y+=.032*Math.sin(vertical);
   // Rotate around a point just below the ear. At the end of the neck's
   // travel the upper body leans forward to see past the rear halo fairing.
   const turn=smooth(.18,1.235,Math.abs(look));
   const lean=smooth(.075,.578,-vertical);
   eye.z-=turn*(v.hybrid?.124:.054)+lean*(v.mp421?.039:v.hybrid?.029:v.formula?.142:.034);
   eye.z+=clamp(gLong*.0039,-.014,.009);
   eye.y+=vibration+Math.min(gLong*.0018,0);
   car.body.updateWorldMatrix(true,false);eye.applyMatrix4(car.body.matrixWorld);
   const tilt=v.amr26?.116:v.rb14?(grandPrix?.145:.164):v.sf26?.118:v.mac26?(grandPrix?.151:.175):v.w14?(grandPrix?.148:.167):v.r26?.188:v.x01?.159:v.mp421?.165:v.hybrid?.169:v.formula?.126:driver.tilt;
   const headPitch=.72*v.slope+.28*grade+clamp(v.pitch,-.05,.05)*.64-tilt+gLong*.0022-.0022*thump+vertical;
   forward.set(Math.sin(v.yaw+glance+look),Math.tan(headPitch),-Math.cos(v.yaw+glance+look));
   target.copy(eye).addScaledVector(forward,12);
   fov=Math.max(v.amr26?76:v.rb14?84:v.sf26?85:v.x01?69:v.mp421?70:v.hybrid?71:v.formula?66:driver.fov,2*Math.atan((v.hybrid?1.08:v.formula?.97:.93)/aspect)*180/Math.PI)+speed*4.3;
   // On a race grid keep both mirror faces inside the driver's field.
   if(grandPrix)fov=Math.max(fov,2*Math.atan((v.amr26?2.03:v.rb14?1.94:v.sf26?1.678:v.mac26?1.82:v.w14?1.86:v.r26?1.64:v.rb20?1.78:v.w11?1.54:v.mp421?1.31:1.25)/aspect)*180/Math.PI);
   // Hold Z to focus on the instruments. The articulated hand targets
   // follow the driver on steering lock, during a shift and with DAS.
   if(focus>.0002){
     const {hub,left,right}=dashTargets(car.root,v);
     const hand=detail>0?right:left,w=Math.abs(detail);
     hub.updateWorldMatrix(true,false);hand.updateWorldMatrix(true,false);
     gaze.set(0,v.rb14?.01:v.mac26?.012:v.w14?.023:v.mp421?.035:-.009,v.mp421?-.041:.022).applyMatrix4(hub.matrixWorld);
     if(v.sf26)palm.set(detail>0?.121:-.121,.004,.047);
     else if(v.mac26)palm.set(detail>0?.121:-.121,.008,.041);
     else if(v.w14)palm.set(detail>0?.126:-.126,.016,.048);
     else if(v.mp421||v.hybrid)palm.set(detail>0?.137:-.137,.01,.053);
     else palm.set(detail>0?-.003:.003,.005,.037);
     palm.applyMatrix4(hand.matrixWorld);
     gaze.lerp(palm,w);
     const dist=eye.distanceTo(gaze);
     const width=mix(v.mp421?.488:v.hybrid?.466:v.formula?.394:.475,.222,w);
     const lens=2*Math.atan(width/(2*dist*Math.min(1.86,aspect)))*180/Math.PI;
     target.sub(eye).normalize().multiplyScalar(dist).add(eye).lerp(gaze,focus);
     fov=mix(fov,lens,focus)
   }
  } else if(mode===4){
   // Elevated tracking shot. The road tangent smooths out quick corrections.
   const q=sample(v.s),to=sample(v.s+9);
   eye.set(v.x-13*q.tx+5*q.rx,v.y+23,v.z-13*q.tz+5*q.rz);
   target.set(to.x+.35*v.d*to.rx,to.y,to.z+.35*v.d*to.rz);
   fov=Math.max(51,2*Math.atan(.61/aspect)*180/Math.PI)
  } else if(mode===3){

   forward.set(Math.sin(v.yaw),0,-Math.cos(v.yaw));
   eye.set(v.x,v.y+(v.sport?1.052:1.126)+v.heave+bob+v.slope*(v.sport?1.064:.977),v.z).addScaledVector(forward,v.sport?1.064:.969);
   target.copy(eye).addScaledVector(forward,16);target.y+=16*(v.slope+v.pitch*.62-.112);
   fov=65+speed*7;
  } else if(grandPrix&&(
      grandPrix.phase==='ready'||grandPrix.phase==='lights'||
      grandPrix.phase==='formation'&&grandPrix.me.s>trackLength-65||
      grandPrix.phase==='race'&&grandPrix.me.s< -10)){
   // Grandstand camera above the wall, sighted across both staggered rows.
   // Follow the last arrival, then hold the full field for lights out.
   station=-1;
   const tail=Math.max(34,...grandPrix.field.map(a=>clamp(-relative(a.p.s),0,68)));
   const zoom=smooth(35,68,tail);
   eye.set(-6.9,8.35+3.8*zoom,2.8);
   target.set(-.1,.32,19.7+6*zoom);
   fov=Math.max(39+8*zoom,2*Math.atan(.48/aspect)*180/Math.PI)
  } else if(v.pit?.lane&&relative(v.s)>-80&&relative(v.s)<111){
   const t=relative(v.s);
   station=-1;
   // Cameras on the timing wall look down the live lane without shooting
   // through the fence, the gantry or the ceiling of the workshop.
   const pos=t<-45?[14.8,2.38,40]:t<-13?[15.06,2.29,9]:t<16?[9.64,2.22,-19]:
      t<37?[9.8,1.41,-36.7]:t<54?[9.67,2.53,-55]:t<83?[14.8,2.66,-85]:[14.73,2.18,-114];
   eye.set(...pos);
   target.set(v.x,v.y+(v.formula?.55:.79),v.z);
   const r=target.distanceTo(eye);
   fov=2*Math.atan((v.hybrid?2.34:2.08)*Math.max(1,1.74/aspect)/r)*180/Math.PI;
  } else {
   let cell=Math.floor(wrap(v.s+(v.sport?19:13))/interval);
   if(station!==cell){
    station=cell;let s=cell*interval+(v.sport?25:33),p=sample(s),side=Math.abs(relative(s))<165?-1:(p.k>0?-1:1);
    let offset=side*(limit(s,side)-.39);
    eye.set(p.x+p.rx*offset,roadY(s,offset)+4.26+1.07*Math.sin(cell*13.4),p.z+p.rz*offset);
    aim.set(v.x,v.y+.8,v.z);
   }
   target.set(v.x,v.y+.84,v.z);
   aim.lerp(target,1-Math.exp(-dt*21));target.copy(aim);
   const distance=target.distanceTo(eye);
   fov=clamp(2*Math.atan((v.hybrid?5.33:v.formula?4.37:v.sport?3.94:3.55)/distance)*180/Math.PI,8,56);
  }
  camera.position.copy(eye);camera.lookAt(target);
  if(mode!==2&&mode!==4)camera.rotateZ(mode===0?bank*.17+v.roll*.18:mode===1?bank*.81+v.roll*.35-clamp(gSide*.004,-.014,.014):bank+v.roll*.72);
  camera.near=mode===1?.085-.054*smooth(.24,.74,Math.max(Math.abs(look),1.41*Math.abs(vertical))):.085;
  camera.fov=clamp(fov,7,108);camera.updateProjectionMatrix();camera.updateMatrixWorld();
 }
}
