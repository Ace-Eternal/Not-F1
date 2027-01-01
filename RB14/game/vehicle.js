// Each car has its own joints, live gauges, rubber and dynamic sleeve buffers.
// Base geometry, static materials and texture maps stay read-only.
function makeRB14(key,remote=false){
 const T=THREE,asset=rb14Assets.get(key),rig={},disrupt=key==='rb14d';
 if(!asset)throw Error('RB14 vehicle must be prepared before mounting');
 for(const [name,[parent,pos]] of Object.entries(asset.groups)){
   const node=rig[name]=new T.Group();node.name=name;node.position.fromArray(pos);
   if(parent)rig[parent].add(node)
 }
 const root=rig.RB14,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name=disrupt?'RB14 Disruptobull · 3':'RB14 · 33';
 const lamp=[],rain=[],items=[],shrouds=[],display=rb14Display(key,remote);
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 const wheels=['FL','FR','RL','RR'].map((t,i)=>{
   const pivot=rig['King'+t],spin=rig['Spin'+t];
   // Pit crews remove only the wheel. The ventilated disc remains on its axle.
   spin.name='Rotor'+t;rig['Carrier'+t].name='Spin'+t;
   return {i,t,front:t[0]==='F',pivot,spin,restY:pivot.position.y}
 });
 // Linkage endpoints are measured in the neutral body frame. The inner
 // joint stays on the shell, the outer joint follows the moving upright or
 // DRS flap. Stretch only along the link's longitudinal axis.
 const links=Object.entries(asset.links).map(([name,[start,end,target]])=>{
   const joint=rig[name],base=vec().fromArray(start),tip=vec().fromArray(end);
   const direction=tip.clone().sub(base),length=direction.length(),part=rig[target];
   joint.matrixAutoUpdate=false;
   return {joint,base,part,tip:tip.sub(part.position),length,axis:direction.normalize(),world:part.parent===root}
 });
 const inverse=new T.Quaternion(),rotation=new T.Quaternion(),delta=vec(),from=vec();
 function moveLinks(){
   inverse.copy(body.quaternion).invert();
   for(const {joint,base,part,tip,length,axis,world} of links){
     delta.copy(tip).applyQuaternion(part.quaternion).add(part.position);
     if(world)delta.sub(body.position).applyQuaternion(inverse);
     delta.sub(base);
     const stretch=delta.length()/length-1;
     rotation.setFromUnitVectors(axis,delta.normalize());
     const matrix=joint.matrix.makeRotationFromQuaternion(rotation);
     const a=matrix.elements;
     for(let j=0;j<3;j++){
       const expansion=stretch*(a[j]*axis.x+a[4+j]*axis.y+a[8+j]*axis.z);
       a[j]+=expansion*axis.x;a[4+j]+=expansion*axis.y;a[8+j]+=expansion*axis.z
     }
     from.copy(base).applyMatrix4(matrix);
     matrix.setPosition(base.x-from.x,base.y-from.y,base.z-from.z);
     joint.matrixWorldNeedsUpdate=true
   }
 }
 let mode=2,previous=-1,lastSteer=0,gear=1,up=1,down=1;
 function select(n){
    if(previous===n)return;
    for(const part of items)part.m.geometry=part.lod[n];
    previous=n
 }
 const result={root,body,key,helmet,rig,opponent:()=>makeRB14(key,true),eyeY:.79,eyeZ:-.238,
    ready:true,counts:asset.counts,update,reflectionDetail(on){select(on?0:mode)}};
 for(const {node,tag,mat,lod:levels} of asset.parts){
   const led=tag==='LED',sleeve=node.startsWith('Sleeve'),lampBody=mat.name==='Rain'&&node==='Chassis';
   let lod=levels,binding;
   if(sleeve){
     const attrs=levels[0].attributes,rest=attrs.position.array;
     const normal=Float32Array.from(attrs.normal.array,v=>Math.max(-1,v/32767));
     const pos=attrs.position.clone().setUsage(T.DynamicDrawUsage);
     const live=new T.BufferAttribute(normal.slice(),3).setUsage(T.DynamicDrawUsage);
     binding={rest,normal,binding:bindSleeve(rest)};
     lod=levels.map(g=>{
       const mesh=new T.BufferGeometry();
       mesh.attributes={...g.attributes,position:pos,normal:live};
       mesh.setIndex(g.index);mesh.boundingSphere=g.boundingSphere.clone();
       mesh.boundingSphere.radius+=.32;
       return mesh
     })
   }
   const material=tag==='LCD'?display.mat:led||lampBody?mat.clone():mat;
   const m=new T.Mesh(lod[2],material);m.name=tag||node+' · '+mat.name;
   m.receiveShadow=true;m.castShadow=!mat.alphaTest&&!mat.transparent&&!led&&tag!=='LCD';
   if(node.startsWith('Carrier')&&(mat.name==='Sidewall'||mat.name==='Slick'))tread(node.slice(-2),mat,m);
   if(node.startsWith('Hand')&&mat.name==='Glove1')gripMotion(m,mat,node==='HandR');
   if(tag==='Shroud')shrouds.push(m);
   if(led||lampBody){
     material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey
   }
   if(led){
     const i=Number(node.slice(-2));lamp[i]=material;
     material.emissive.set(i<5?0x0ed379:i<10?0xe81f38:0x145ada);
     material.color.copy(material.emissive).multiplyScalar(.14)
   }
   if(lampBody)rain.push(material);
   if(tag.startsWith('Mirror ')){m.name='RB14Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
   if(sleeve)m.userData=binding;
   rig[node].add(m);items.push({m,lod})
 }
 if(!remote)result.mirrors=rb14Mirrors(body,asset.mirrors);
 function update(dt,s,t,near=true){
    rb14Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    const lens=viewing?inspection.rb14Part():-1;
    result.servicing=lens===16;
    rig.CarrierFL.visible=!result.servicing;
    for(const m of shrouds)m.visible=!result.servicing;
    mode=remote?0:viewing||(!s.started&&!options.watch)||fp&&quality===2?2:
      quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.013,.01),0,clamp(s.roll,-.019,.019));
    body.position.y=clamp(s.heave,-.017,.024);
    const command=clamp(s.steer,-Math.PI/10,Math.PI/10),steer=Math.tan(command);
    for(const w of wheels){
      const x=w.pivot.position.x,a=w.front?Math.atan(steer/(1-x*steer/3.55)):0;
      w.pivot.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/.335)%(Math.PI*2):0;
      moveTyre(w,s,x,speed,dt)
    }
    // Only the upper rear flap opens. Neutral/open gap ≈ 11.65 / 64.34 mm.
    const drs=clamp(s.drs,0,1);
    rig.RearFlap.rotation.x=drs*.625;
    moveLinks();
    rack.rotation.z=-1.4*Math.atan(6.57*command);
    const interior=!remote||near;
    if(!interior)lastSteer=Infinity;
    else if(Math.abs(rack.rotation.z-lastSteer)>(remote?.006:.00025)){
      suit();lastSteer=rack.rotation.z
    }
    if(gear!==s.gear){if(s.gear>gear)up=0;else down=0;gear=s.gear}
    up+=dt;down+=dt;
    const pull=a=>smooth(0,.031,a)*(1-smooth(.05,.15,a));
    for(const finger of fingers){
      finger.lever.value=pull(finger.right?up:down);
      finger.paddle.value=finger.right?drs:0
    }
    rig.DRSPaddleR.rotation.y=-.18*drs;
    rig.PaddleR.rotation.y=-.23*pull(up);rig.PaddleL.rotation.y=.23*pull(down);
    const clutch=s.started&&s.gear>0?1-smooth(.2,9,Math.max(0,s.speed)):0;
    rig.ClutchL.rotation.y=.13*clutch;rig.ClutchR.rotation.y=-.13*clutch;
    rig.PedalR.rotation.x=-.079*s.throttle;rig.PedalL.rotation.x=-.089*s.brake;
    rig.AnkleR.rotation.x=-.16*s.throttle;rig.AnkleL.rotation.x=-.178*s.brake;
    helmet.rotation.y=clamp(-s.steer*.38,-.13,.13);helmet.rotation.z=clamp(-s.yawRate*.078,-.075,.075);
    result.hideHead=lens===7;
    helmet.visible=rig.SuitTorso.visible=!(fp||result.hideHead);
    for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>=9400+216*i?3.14:.019;
    for(const m of rain)m.emissiveIntensity=viewing?1.9:s.brake>.08?5.1:s.harvest>55||s.wet>.38?2.9+2.25*Math.cos(t*19):.28;
    if(remote?near:fp||viewing||!s.started)display.draw(s,t);
    ao.visible=!result.servicing&&(remote||!s.pit?.service)
 }
 return result
}
