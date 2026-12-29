// All look-aheads and braking passes wrap across T13. The human driver's
// steering inputs are independent of the reference line and speed profile.
const runStart=0,runFinish=trackLength;
function makeGuide(){
 const n=trackLength,path=new Array(n),raw=new Array(n);
 const bowls=[K.joints,K.littleJoints].filter(j=>j?.length>1);
 const point=i=>path[(i+n)%n];
 for(let s=0;s<n;s++){
   const q=krContact.frame(s),left=krOffset(s,'left'),right=krOffset(s,'right');
   let d=(left+right)*.5;
   for(const j of bowls){
     const a=j[0],b=j[j.length-1];
     const weight=smooth(a-47,a+5,s)*(1-smooth(b-5,b+48,s));
     if(weight)d=mix(d,(krOffset(s,'ci')+krOffset(s,'co'))*.5,weight);
   }
   raw[s]={x:q.x+q.rx*d,z:q.z+q.rz*d,q,left,right};
 }
 const weights=Array.from({length:19},(_,i)=>Math.exp(-((i-9)**2)/20));
 const weight=weights.reduce((a,b)=>a+b,0);
 for(let s=0;s<n;s++){
   const {q,left,right}=raw[s];
   let x=0,z=0;
   for(let j=0;j<weights.length;j++){
     const p=raw[(s+j-9+n)%n];
     x+=weights[j]*p.x;z+=weights[j]*p.z;
   }
   const d=clamp((x/weight-q.x)*q.rx+(z/weight-q.z)*q.rz,left+1.35,right-1.35);
   path[s]={s,d,x:q.x+q.rx*d,z:q.z+q.rz*d,y:krContact.height(q,d),speed:0,curve:0};
 }
 function curvature(i,span){
   const a=point(i-span),b=point(i),c=point(i+span);
   const ax=b.x-a.x,az=b.z-a.z,bx=c.x-b.x,bz=c.z-b.z;
   return 2*(ax*bz-bx*az)/Math.max(.001,Math.hypot(ax,az)*Math.hypot(bx,bz)*Math.hypot(ax+bx,az+bz));
 }
 for(let s=0;s<n;s++){
   const v=path[s],k=.64*curvature(s,7)+.36*curvature(s,14);
   v.curve=k;
   const bend=Math.max(Math.abs(k),.79*Math.abs(curvature(s,22)));
   const bank=(roadY(s,v.d+.75)-roadY(s,v.d-.75))/1.5;
   const side=clamp(12.6-8.8*Math.sign(k)*bank,9.4,15.6);
   v.speed=Math.min(87,Math.sqrt(side/Math.max(.001,bend-.00155)));
   for(const j of bowls){
     if(s>=j[0]-3&&s<=j[j.length-1]+2)v.speed=Math.min(v.speed,j===K.joints?19.75:25);
   }
 }
 // The first pass carries the stopping requirement through station zero.
 // A second pass enforces the full boundary condition for the prior lap.
 for(let i=2*n-1;i>=0;i--){
   const p=path[i%n],q=point(i+1);
   const dist=Math.hypot(q.x-p.x,q.z-p.z);
   const decel=9.3+.00165*q.speed*q.speed;
   const energy=2*(decel*dist+9.81*(q.y-p.y));
   p.speed=Math.min(p.speed,Math.sqrt(Math.max(1,q.speed*q.speed+energy)));
 }
 function at(station){
   const s=wrapStation(station),i=Math.floor(s),f=s-i;
   const a=path[i],b=point(i+1);
   if(f===0)return a;
   return {s,d:mix(a.d,b.d,f),x:mix(a.x,b.x,f),y:mix(a.y,b.y,f),z:mix(a.z,b.z,f),
           speed:mix(a.speed,b.speed,f),curve:mix(a.curve,b.curve,f)};
 }
 function pedals(v){
   const speed=Math.max(0,v.speed);
   const goal=at(v.s+speed*.225).speed;
   const brake=clamp((speed-goal)*.24,0,.82);
   return {gas:brake>.01?0:clamp(.16+(goal-speed)*.54,0,1),brake};
 }
 function command(v,chassis){
   const speed=Math.max(0,v.speed);
   const target=at(v.s+clamp(.34*speed+3.65,5.8,32));
   const si=Math.sin(v.yaw),co=Math.cos(v.yaw),rear=chassis.wheelbase-chassis.front;
   const dx=target.x-v.x+si*rear,dz=target.z-v.z-co*rear;
   const lateral=dx*co+dz*si;
   const pursuit=Math.atan2(2*chassis.wheelbase*lateral,Math.max(dx*dx+dz*dz,2));
   // Predict front and rear slip from the live chassis cornering stiffness.
   // Feed forward the steering the driver needs at speed. This changes no
   // forces, grip values, wheel positions or human steering inputs.
   const corner=at(v.s+speed*.13).curve,mass=chassis.mass;
   const load=mass*corner*speed*speed/chassis.wheelbase;
   const flex=.0003*speed*speed;
   const frontSlip=load*rear/(chassis.gripF*(1+.70*flex));
   const rearSlip=load*chassis.front/(chassis.gripR*(1+.81*flex));
   const feed=frontSlip-rearSlip+2*chassis.wheelbase*rearSlip/Math.max(7,.34*speed+3.65+rear);
   const steer=clamp(pursuit*1.08+smooth(20,54,speed)*feed,-.312,.312);
   if(v.speed<-.18)return {gas:0,brake:1,steer:0,drs:false};
   const {gas,brake}=pedals(v);
   return {gas,steer,brake,drs:gas>.9&&Math.abs(steer)<.006&&speed>55};
 }
 path.push({...path[0],s:trackLength});
 return {path,at,command,pedals};
}

function makeGuides(guide){
 const T=THREE;
 function metric(s,d,lift){
   const p=krContact.frame(s);
   return [p.x+p.rx*d,krContact.height(p,d)+lift,p.z+p.rz*d];
 }
 function surface(name,count,opacity){
   const g=new T.BufferGeometry(),id=[];
   for(let i=0;i<count*4;i+=4)id.push(i,i+1,i+2,i,i+2,i+3);
   const xyz=new T.BufferAttribute(new Float32Array(count*12),3);
   const rgb=new T.BufferAttribute(new Float32Array(count*12),3);
   g.setAttribute('position',xyz);g.setAttribute('color',rgb);g.setIndex(id);
   const m=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,depthWrite:false,
     transparent:true,opacity,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
   const mesh=new T.Mesh(g,m);mesh.name=name;scene.add(mesh);
   function quad(i,positions,color){
     for(let j=0;j<4;j++){
       xyz.setXYZ(4*i+j,...positions[j]);rgb.setXYZ(4*i+j,...color);
     }
   }
   return {mesh,xyz,rgb,quad};
 }
 // The T13 timing stripe is already painted by the asphalt material.
 // Keep the moving preview within a bounded draw budget on the full loop.
 const count=26,line=surface('Nordschleife  /  Practice line',count*2,.67);
 line.mesh.frustumCulled=false;
 let first=-1;
 return {update(v,active){
   line.mesh.visible=active;
   const start=Math.floor(v.s/4)*4;
   if(!active||first===start)return;
   first=start;
   for(let i=0;i<count;i++){
     const s=first+4+i*4,a=guide.at(s),b=guide.at(s+1.24),c=guide.at(s+.8);
     const color=a.speed>guide.at(s+8).speed+.62?[1,.075,.018]:a.speed<23?[1,.55,.038]:[.085,.96,.52];
     for(const side of [-1,1]){
       line.quad(i*2+(side+1)/2,[metric(s,a.d+side*.284,.03),metric(s,a.d+side*.426,.03),
         metric(s+1.24,b.d,.03),metric(s+.8,c.d,.03)],color);
     }
   }
   line.xyz.needsUpdate=line.rgb.needsUpdate=true;
 }};
}
