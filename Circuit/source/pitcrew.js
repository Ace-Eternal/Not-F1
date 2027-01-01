// The spares use the vehicle's own tyre, lettering, wheel and fasteners.
// The moving assemblies are attached to the car, outside the static export.
function serviceLift(s){
 const t=s.pit.service;
 return .053*smooth(.08,.46,t)*(1-smooth(2.68,3.08,t))
}
function servicedCorner(t,front,side){
 // A stagger of a few hundredths prevents four mechanically identical poses.
 t-=Number(!front)*.072+Number(side<0)*.039;
 const off=smooth(.62,1.18,t),stow=smooth(.97,1.73,t),swap=smooth(1.29,1.98,t),fit=smooth(1.85,2.39,t);
 const sign=front?-1:1;
 return {
   used:[.77*off+.57*stow,.053*(1-stow)+.09*Math.sin(stow*Math.PI),-sign*1.15*stow],
   fresh:[1.27-.52*swap-.75*fit,.053*swap+.075*Math.sin(Math.PI*swap),1.08*sign*(1-swap)],
   work:smooth(0,.453,t)*(1-smooth(2.41,2.99,t)),undo:off,install:fit,
   wrench:smooth(.12,.47,t)*(1-smooth(.56,.84,t))+smooth(2.11,2.4,t)*(1-smooth(2.64,2.88,t))
 }
}
// A spare shares the actual rim, tread, fasteners and UVs with its wheel.
// It never inherits steering, angular exposure or contact deformation.
function borrowRim(src,dst){
  if(dst.source===src.children[0]&&dst.children.length)return;
  dst.clear();dst.source=src.children[0];
  for(const part of src.children){
    const m=part.clone();
    if(part.unloadedRubber){
      m.material=part.unloadedRubber;m.customDepthMaterial=undefined
    }
    if(part.unloadedMetal)m.material=part.unloadedMetal;
    dst.add(m)
  }
}
function serviceWheelSites(contact){
  return ['FL','FR','RL','RR'].map(tag=>{
    const f=tag[0]==='F',side=tag[1]==='L'?-1:1;
    const axle=f&&contact.front||contact,sign=f?-1:1;
    return {tag,side,x:PIT.stall+side*(axle.x+1.27),y:axle.r,
      z:-PIT.stop+sign*(Math.abs(axle.z)+1.08)}
  })
}
function wheelService(){
 const sets=new WeakMap(),T=THREE,M=new T.Matrix4(),inverse=new T.Matrix4(),d=vec(),turn=vec();
 const rotation=new T.Quaternion();
 const names=['FL','FR','RL','RR'];
 function prepare(car){
   const items=names.map(tag=>{
     const spin=car.root.getObjectByName('Spin'+tag);
     if(!spin)throw Error('Missing service hub '+tag);
     const spare=new T.Group();
     spare.name='Reserve '+tag;spare.visible=false;
     // The first group is a visual copy only. Keep the real axle at the hub.
     car.root.add(spare);
     return {spin,spare,home:spin.position.clone(),front:tag[0]==='F',side:tag[1]==='L'?-1:1,
       parked:{position:vec(),rotation:new T.Quaternion(),set:0}}
   });
   sets.set(car,items);return items
 }
 let mounted=null;
 return function wheels(v,active){
   if(mounted&&mounted!==car){
     // Switching cars from pause or watching a pro lap may unmount a car
     // mid-service. Never retain loose wheels in the garage cache.
     for(const {spin,spare,home,parked} of sets.get(mounted)){
       spin.position.copy(home);spare.visible=false;parked.set=0
     }
     mounted=null
   }
   const list=sets.get(car)||(active?prepare(car):null);
   if(!list)return;
   mounted=active?car:null;
   for(const {spin,home,spare,front,side,parked} of list){
     spin.position.copy(home);
     spare.visible=active;
     if(!active){parked.set=0;continue}
     borrowRim(spin,spare);
     const t=v.pit.service,phase=servicedCorner(t,front,side);
     const lift=serviceLift(v),real=t<1.56?phase.used:phase.fresh,loose=t<1.56?phase.fresh:phase.used;
     // Transform chassis-space displacement into upright space, including
     // the left side's mirrored front hub and any residual steering lock.
     spin.updateWorldMatrix(true,false);
     M.copy(car.root.matrixWorld).invert().multiply(spin.matrixWorld);
     M.decompose(spare.position,spare.quaternion,spare.scale);
     if(t>.1&&t<3.07){
       inverse.copy(spin.parent.matrixWorld).invert().multiply(car.root.matrixWorld);
       inverse.setPosition(0,0,0);
       const y=(t<1.56?phase.undo:1-phase.install)*(real[1]-lift);
       d.set(side*real[0],y,real[2]).applyMatrix4(inverse);
       spin.position.add(d)
     }
     const align=smooth(0,.39,t)*(1-smooth(2.92,3.36,t));
     if(align<1){
       turn.copy(spare.position);
       turn.x+=loose[0]*side;turn.z+=loose[2];
       // Freeze both the centre and the tread. A moving, steering hub
       // must have no influence on a loose wheel resting on the apron.
       const which=t<1.56?1:2;
       if(parked.set!==which){
         parked.set=which;
         parked.position.set(PIT.stall+turn.x,v.amr26&&front?amr26Contact.front.r:v.w14?w14Wheels[spin.name.slice(-2)].center[1]:contactFor(v).r,-PIT.stop+turn.z);
         parked.rotation.copy(spare.quaternion)
       }
       car.root.worldToLocal(d.copy(parked.position));
       spare.position.set(turn.x,turn.y+loose[1]-lift,turn.z).lerp(d,1-align);
       rotation.copy(car.root.quaternion).invert().multiply(parked.rotation);
       spare.quaternion.slerp(rotation,1-align);
     }else{
       spare.position.x+=side*loose[0];spare.position.y+=loose[1]-lift;spare.position.z+=loose[2]
     }
   }
 }
}

function makePitTeam(parent){
 const T=THREE,pi=Math.PI,g=new T.Group();g.name='Box 12 / wheel crew';parent.add(g);
 const black=0x13171e,grey=0x939a9d;
 const rubber=new T.MeshStandardMaterial({roughness:.834}),fabric=new T.MeshStandardMaterial({roughness:.746});
 const visor=new T.MeshStandardMaterial({roughness:.17,metalness:.53,envMapIntensity:1.4});
 const hard=new T.MeshStandardMaterial({roughness:.36,metalness:.3});
 const look=vec(),up=vec(0,1,0),dummy=new T.Object3D(),tint=new T.Color();
 const kit=[],wheels=wheelService();
 // On the apron, share the active car's wheel geometry. Keep the holders
 // fixed to the garage floor while the selected car accelerates elsewhere.
 const parked=new T.Group();parked.name='Box 12 / staged service wheels';
 parked.userData.serviceDisplay=true;g.add(parked);
 let vehicle=null,stations=[];
 function stands(v){
   if(vehicle!==car){
     vehicle=car;parked.clear();stations=serviceWheelSites(contactFor(v));
     for(const q of stations){
       const obj=q.obj=new T.Group();
       obj.name='Stand '+q.tag;
       obj.position.set(q.x,q.y,q.z);
       if(!v.hybrid&&!v.x01){
         if(v.sport)obj.rotation.y=q.side<0?pi:0;
         else obj.scale.x=q.side
       }
       q.from=car.root.getObjectByName('Spin'+q.tag);
       parked.add(obj)
     }
   }
   for(const q of stations)borrowRim(q.from,q.obj)
 }
 function batch(geo,material,n,tag,shadows=true){
   const o=new T.InstancedMesh(geo,material,n);
   o.name='Pit service / '+tag;o.frustumCulled=false;o.castShadow=shadows;o.receiveShadow=true;
   o.instanceMatrix.setUsage(T.DynamicDrawUsage);
   const b={n:0,o};kit.push(b);g.add(o);return b
 }
 const sphere=new T.SphereGeometry(.5,14,10),tube=new T.CylinderGeometry(.5,.5,1,10);
 const skin=batch(sphere,fabric,420,'armour and joints'),plastic=batch(sphere,hard,100,'helmet shells');
 const suits=batch(tube,fabric,240,'suits'),metal=batch(tube,hard,96,'wheel guns');
 const glass=batch(sphere,visor,32,'tinted visors'),pads=batch(new T.BoxGeometry(),rubber,114,'boots and harnesses');
 const shade=tex(64,64,(c,w,h)=>{
    let a=c.createRadialGradient(32,32,0,32,32,32);a.addColorStop(0,'#101820e8');a.addColorStop(.47,'#0d111987');a.addColorStop(1,'#03071000');
    c.fillStyle=a;c.fillRect(0,0,w,h)
 });
 const ao=batch(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:shade,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3}),48,'contact',false);
 ao.o.renderOrder=2;
 function emit(b,c){
   const i=b.n++;
   dummy.updateMatrix();b.o.setMatrixAt(i,dummy.matrix);b.o.setColorAt(i,tint.setHex(c))
 }
 let X,Z,ux,uz,vx,vz,heading;
 // Local +x points outboard. +z points aft on the right side and
 // forward on the left. No negative instance scales in shadow passes.
 function locate(p,x,y,z){
   return p.set(X+x*ux+z*vx,y,Z+x*uz+z*vz)
 }
 function piece(b,c,x,y,z,w,h,l,rx=0,rz=0){
   locate(dummy.position,x,y,z);dummy.rotation.set(rx,heading,rz,'YXZ');dummy.scale.set(w,h,l);emit(b,c)
 }
 function link(b,c,A,B,w,h=w){
   const [a,y,z]=A,[i,j,k]=B;
   locate(dummy.position,(a+i)/2,(y+j)/2,(z+k)/2);
   look.set((i-a)*ux+(k-z)*vx,j-y,(i-a)*uz+(k-z)*vz);
   const len=look.length();if(len<.0001)return;
   dummy.quaternion.setFromUnitVectors(up,look.multiplyScalar(1/len));
   dummy.scale.set(w,len,h);emit(b,c)
 }
 const mix3=(A,B,u)=>[mix(A[0],B[0],u),mix(A[1],B[1],u),mix(A[2],B[2],u)];
 function band(b,c,A,B,u,a,d){link(b,c,mix3(A,B,u-a),mix3(A,B,u+a),d)}
 function joint(c,A,r=.159){piece(skin,c,...A,r,r,r)}
 function shadow(x,z,w,h){piece(ao,0xeeeeee,x,.016,z,w,h,1,-pi/2)}
 function mechanic(base,z,phase,front,side,carrier,clock,axle,rim,station){
   const ferrari=car?.modelKey==='sf26';
   const [navy,blue,red,yellow,white]=car?.modelKey==='amr26'?[0x00463d,0x006f62,0xb6ed36,0xc5f345,0xe3f5ec]:
     ferrari?[0xba0b18,0xea1623,0xf2f2e9,0xfdd032,0x191a20]:[0x10213b,0x1c3458,0xd83823,0xfcc442,0xf4eee3];
   const driveReach=ferrari?(front?.369:.354):.242;
   const f=front?-1:1,handed=side*f,t=phase.work;
   const loading=carrier?smooth(.35,1.24,station)*(1-smooth(2.1,3.16,station)):t;
   const weight=carrier?.675:.477;
   const breath=.006*Math.sin(clock*3.6+side+f+carrier);
   const bend=carrier?loading*.138:t*.051;
   const shift=carrier?-.144*loading:0;
   const hip=[base+shift,weight-bend+breath,z];
   const neck=[hip[0]-.164-.162*loading,hip[1]+.508-.084*loading,z];
   const middle=mix3(hip,neck,.505);
   // Shaped shoulders and fireproof overalls, contrasting yoke and waist belt.
   piece(skin,navy,...middle,.351,.631,.476,0,.325+.31*loading);
   piece(skin,blue,...mix3(hip,neck,.782),.339,.345,.522,0,.35+.286*loading);
   piece(skin,navy,...hip,.341,.239,.401);
   piece(skin,black,...mix3(hip,neck,.139),.374,.104,.416,0,.35);
   piece(pads,red,middle[0]+.147,middle[1],z,.061,.056,.34,0,.37);
   piece(pads,white,middle[0]+.131,middle[1]+.065,z,.052,.031,.231,0,.37);
   // Helmet with visor opening, sealing strip, ear pods and chin guard.
   const hx=neck[0]-.098-.04*loading,hy=neck[1]+.143;
   piece(skin,black,neck[0],neck[1]-.006,z,.221,.192,.225);
   piece(plastic,front?navy:blue,hx,hy,z,.357,.364,.307,0,.324);
   piece(plastic,carrier?red:yellow,hx+.025,hy+.056,z,.366,.197,.313,0,.332);
   piece(glass,0x111d2a,hx-.076,hy-.019,z,.274,.154,.301,0,.343);
   piece(glass,0x477080,hx-.115,hy+.002,z,.215,.051,.278,0,.32);
   piece(plastic,navy,hx-.087,hy-.102,z,.228,.129,.271,0,.235);
   piece(plastic,front?white:yellow,hx-.122,hy-.137,z,.178,.038,.217,0,.26);
   shadow(base,z,.97,1.23);
   for(let s of [-1,1]){
     piece(plastic,black,hx+.015,hy-.015,z+s*.143,.139,.144,.054);
     piece(plastic,carrier?yellow:red,hx+.017,hy-.014,z+s*.169,.074,.087,.012);
     const planted=front?s<0:s>0;
     const knee=carrier?[hip[0]-.213,hip[1]-.265,z+.205*s]:
        [hip[0]-(planted?.295:.198),planted?.384:.124,z+s*.22];
     const shoe=carrier?[base+(planted?-.066:.183),.097,z+.25*s]:
        [base+(planted?-.11:.259),.084,z+.259*s];
     const thigh=[hip[0],hip[1],z+s*.113];
     link(suits,blue,thigh,knee,.191);joint(blue,knee,.189);
     link(suits,navy,knee,shoe,.151);
     band(suits,red,knee,shoe,.624,.073,.154);
     piece(skin,black,knee[0]-.064,knee[1],knee[2],.115,.173,.185);
     piece(skin,black,shoe[0]-.054,.083,shoe[2],.309,.163,.14);
     piece(pads,0x222629,shoe[0]-.064,.037,shoe[2],.263,.049,.137);
     piece(pads,red,shoe[0]-.143,.075,shoe[2],.047,.028,.141);
     const shoulder=[neck[0]+.036,neck[1]-.072,z+.2*s];
     let hand;
     if(carrier){
       const part=station<1.66?phase.fresh:phase.used;
       const dx=part[0]+axle,dz=part[2]*side;
       const take=smooth(.66,1.39,station)*(1-smooth(1.44,2.47,station));
       const reach=mix(base-.367,Math.max(base-.681,dx+.12),.78);
       hand=[reach,rim+.157+part[1]+.061*(1-loading),mix(z+.146*s,dz+.16*s,.8)-handed*.035*take]
     }else hand=[mix(base-.481,axle+driveReach,phase.wrench)+.069*s,rim+.144*(1-t)-.057*s,z+.065*s];
     // Two-segment reach, with the elbow bending out of the line of the tool.
     const elbow=mix3(shoulder,hand,.497);elbow[0]+=.135;elbow[1]-=.091;elbow[2]+=.111*s;
     link(suits,navy,shoulder,elbow,.158);joint(blue,shoulder,.177);
     band(suits,red,shoulder,elbow,.358,.113,.162);
     band(suits,yellow,shoulder,elbow,.532,.037,.163);
     joint(navy,elbow,.142);
     link(suits,blue,elbow,hand,.121);band(suits,white,elbow,hand,.65,.053,.125);
     band(suits,black,elbow,hand,.875,.112,.13);joint(black,hand,.135)
   }
   if(!carrier){
     const u=mix(base-.493,axle+driveReach,phase.wrench),y=rim+.144*(1-t);
     link(metal,grey,[u-.16,y,z],[u+.147,y,z],.096);
     link(metal,red,[u-.064,y,z],[u+.118,y,z],.152);
     link(metal,black,[u+.083,y,z],[u+.128,y-.171,z],.046);
     link(metal,black,[u-.208,y,z],[u-.125,y,z],.079)
     // Retracting air line. Keep the first loop behind the operator and the
     // free span against the outside of the station when the car departs.
     let pt=[u+.119,y-.15,z];
     for(let k=1;k<=13;k++){
       const q=k/13;
       const point=[mix(u+.119,side>0?2.06:2.31,q)+.32*Math.sin(q*pi),
         mix(y-.15,2.89,q*q),mix(z,-handed*.21,q)-handed*.74*Math.sin(q*pi)];
       link(suits,k===12?yellow:black,pt,point,.025);pt=point
     }
   }
 }
 let shown=false;
 return function crew(v,time,camera){
   const z=relative(v.s),a=v.pit;
   const close=camera&&camera.position.distanceToSquared(vec(PIT.stall,1,-PIT.stop))<110*110;
   const ready=!!(a.lane||a.guiding)&&z<91&&z> -58;
   g.visible=close;parked.visible=!ready;
   if(ready||shown)wheels(v,ready);
   shown=ready;
   if(!close)return;
   if(!ready)stands(v);
   for(const b of kit)b.n=0;
   const elapsed=a.service,aligned=smooth(0,.43,elapsed)*(1-smooth(2.78,3.34,elapsed));
   const atX=mix(PIT.stall,v.x,aligned),atZ=mix(-PIT.stop,v.z,aligned),yaw=v.yaw*aligned;
   const radius=v.rb14?rb14Contact.r:v.sf26?.35792:v.w14?.363:v.r26?.354:v.x01?.336:v.mp421?.33:v.rb20?.36:v.w11?.335:v.formula?.326:v.sport?.321:.294;
   for(const front of [true,false])for(const side of [-1,1]){
     const amr=v.amr26&&(front?amr26Contact.front:amr26Contact);
     const axle=amr?amr.x:v.rb14?(front?rb14Contact.front.x:rb14Contact.x):v.sf26?(front?.800125:.763569):v.w17?(front?.778849403:.736575983):v.mac26?(front?.772688:.734013):v.w14?(front?.836725:.8129088):v.rb22?(front?.791:.736):v.r26?(front?.804:.762):v.x01?(front?.85554:.83614):v.mp421?(front?.724:.7095):v.hybrid?(front?.845:v.rb20?.798:.795):v.formula?(front?.83:.795):v.sport?.783:.714;
     const offset=amr?amr.z:v.rb14?(front?rb14Contact.front.z:rb14Contact.z):v.sf26?(front?-1.521979:2.010998):v.w17?(front?-1.615315923:1.784913652):v.mac26?(front?-1.7000355:1.7000355):v.w14?(front?-1.9956338:1.5947785):v.r26?(front?-1.7:1.7):v.x01?(front?-1.55:1.49):v.mp421?(front?-1.68:1.48):v.rb20?(front?-1.9:1.7):v.w11?(front?-2:1.726):v.formula?(front?-1.6:1.36):(front?-1:1)*(v.sport?1.26:1.18);
     heading=-yaw+(side<0?pi:0);ux=Math.cos(heading);uz=-Math.sin(heading);vx=Math.sin(heading);vz=ux;
     X=atX-Math.sin(yaw)*offset;Z=atZ+Math.cos(yaw)*offset;
     const phase=servicedCorner(elapsed,front,side);
     const r=phase.work,s=(front?-1:1)*side;
     const reach=phase.wrench;
     const idle=side>0?2.49:2.8;
     const base=mix(idle,mix(1.973,axle+.976,reach),r);
     const step=smooth(.74,1.19,elapsed)*(1-smooth(2.12,2.53,elapsed));
     const carrierZ=s*(1.142-2.284*smooth(1.42,2.17,elapsed));
     const carry=side>0?2.69:2.82;
     // During an unassisted pass leave room for a missed stop.
     const clear=!a.done&&!elapsed&&Math.abs(v.z-Z)<5.5?clamp(1.9-side*(X+side*base-v.x),0,.91):0;
     const high=(amr?amr.r:radius)+.053*r;
     mechanic(base+clear,-s*step*.46,phase,front,side,0,time,axle,high,elapsed);
     mechanic(carry+clear-.21*step,carrierZ,phase,front,side,1,time,axle,high,elapsed);
     if(ready){
       const carried=elapsed<1.59?phase.fresh:phase.used;
       shadow(axle+carried[0],side*carried[2],.649,.905)
     }else shadow(axle+1.27,side*(front?-1.08:1.08),.649,.905)
   }
   for(const b of kit){
     if(b.n>b.o.instanceMatrix.count)throw Error('Pit detail overflow '+b.o.name);
     b.o.count=b.n;b.o.instanceMatrix.needsUpdate=true;b.o.instanceColor.needsUpdate=true
   }
 }
}
