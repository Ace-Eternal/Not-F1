// Codex · 2026-12-26。W14 以米为单位。每辆车分别持有玻璃、灯光、形变与可动机构。
function makeW14(remote=false){
 const T=THREE,rig={},schema=/*ASSEMBLIES*/null;
 for(const [name,[parent,pos,quat,scale]] of Object.entries(schema)){
   const o=rig[name]=new T.Group();
   o.name=name;o.position.fromArray(pos);o.quaternion.fromArray(quat);o.scale.fromArray(scale);
   if(parent)rig[parent].add(o)
 }
 const root=rig.W14,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name='W14 • 44';
 const lamp=[],rain=[],items=[],drums=[],display=w14Display();
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 const wheels=Object.entries(w14Wheels).map(([t,spec])=>{
    // 游戏的 Spin 是可拆车轮。实际滚动父级携带半轴和制动盘，始终留在立柱上。
    const pivot=rig['King'+t],spin=rig['Spin'+t],carrier=rig['Carrier'+t];
    spin.name='Rotor'+t;carrier.name='Spin'+t;
    return {t,pivot,spin,carrier,x:spec.center[0],z:spec.center[2],front:t[0]==='F',
            restY:pivot.position.y,radius:spec.belt_radius,steering:rig['Steer'+t[1]]}
 });
 let mode=2,prev=-1,prior=remote?Infinity:0,gear=1,up=1,down=1;
 const result={root,body,helmet,rig,opponent:()=>makeW14(true),eyeY:.757,eyeZ:-.486,ready:false,update,
   servicing:false,hideHead:false,patches,wheels,display,lamps:lamp,rain,
   reflectionDetail(on){select(on?0:mode)}};
 function select(n){
   if(prev===n)return;
   for(const part of items)part.m.geometry=part.lod[n];
   prev=result.level=n
 }
 function movingSleeve(lods){
   // 静态顶点保持只读。每辆车的三个精度级别共用本车的动态位置和浮点法线。
   const attrs=lods[2].attributes,rest=attrs.position.array;
   const normal=Float32Array.from(attrs.normal.array,v=>Math.max(-1,v/32767));
   const position=attrs.position.clone().setUsage(T.DynamicDrawUsage);
   const live=new T.BufferAttribute(normal.slice(),3).setUsage(T.DynamicDrawUsage);
   const lod=lods.map(base=>{
     const geo=new T.BufferGeometry();
     geo.attributes={...base.attributes,position,normal:live};
     geo.setIndex(base.index);geo.boundingSphere=base.boundingSphere.clone();geo.boundingSphere.radius+=.32;
     return geo
   });
   return {lod,binding:{rest,normal,binding:bindSleeve(rest)}}
 }
 function setup(asset){
   for(const {node,tag,mat,lod:variants} of asset.parts){
     const light=tag==='LED',sleeve=node.startsWith('Sleeve'),diode=mat.name==='Red diode';
     const {lod,binding}=sleeve?movingSleeve(variants):{lod:variants};
     const material=tag==='LCD'?display.mat:diode||light?mat.clone():mat;
     const m=new T.Mesh(lod[2],material);m.name=tag||node+' · '+mat.name;
     m.receiveShadow=true;m.castShadow=!mat.alphaTest&&!mat.transparent&&!light&&tag!=='LCD';
     if(node.startsWith('Carrier')&&(mat.name==='Sidewall'||mat.name==='Slick'))tread(node.slice(-2),mat,m);
     if(node.startsWith('Hand')&&mat.name==='Glove1')gripMotion(m,mat,node==='HandR');
     if(tag==='Drum'&&node==='AxleFL')drums.push(m);
     if(diode||light){
       material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey
     }
     if(light){
       const i=Number(node.slice(-2));lamp[i]=material;
       material.emissive.set(i<5?0x00e890:i<10?0xff2316:0x4273ff);material.color.copy(material.emissive).multiplyScalar(.112)
     }
     if(diode)rain.push(material);
     if(tag.startsWith('Mirror ')){m.name='W14Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
     if(sleeve)m.userData=binding;
     rig[node].add(m);items.push({m,lod})
   }
   if(!remote)result.mirrors=w14Mirrors(body);
   result.ready=true;result.counts=asset.counts;snap=dirty=true
 }
 if(w14Asset)setup(w14Asset);else prepareW14().then(setup).catch(e=>console.error('W14 · Garage/data/mercedes_w14_detail.js',e));
 function update(dt,s,t,showInterior=true){
    if(!result.ready)return;
    w14Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    const part=viewing?inspection.w14Part():-1;
    result.servicing=part===16;
    rig.CarrierFL.visible=!result.servicing;
    for(const m of drums)m.visible=!result.servicing;
    mode=remote?0:viewing||(!s.started&&!options.watch)||fp&&quality===2?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.022,.022));
    body.position.y=clamp(s.heave,-.017,.024);
    const command=clamp(s.steer,-Math.PI/10,Math.PI/10),steer=Math.tan(command);
    for(const w of wheels){
      const x=w.x,a=w.front?Math.atan(steer/(1-x*steer/3.5904123)):0;
      if(w.front)w.steering.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/w.radius)%(Math.PI*2):0;
      moveTyre(w,s,x,speed,dt)
    }
    rack.rotation.z=-1.4*Math.atan(6.57*command);
    const interior=!remote||showInterior;
    // 镜头重新看到驾驶舱的当帧，按当前转向重新计算袖口。
    if(!interior)prior=Infinity;
    else if(Math.abs(rack.rotation.z-prior)>(remote?.006:.00025)){suit();prior=rack.rotation.z}
    // 只有后翼上片运动。铰轴和液压缸的相对位移与原生工程一致。
    const drs=clamp(s.drs,0,1)*Math.max(0,1-s.brake*40),a=drs*Math.PI/6;
    rig.RearFlap.rotation.x=a;rig.RearFlap.scale.x=1-.0005*Math.min(1,80*drs);
    const dy=.06151794,dz=.05024067,Y=dy*(1-Math.cos(a))+dz*Math.sin(a),Z=.14624067-dz*Math.cos(a)-dy*Math.sin(a);
    rig.Actuator.rotation.x=rig.HydraulicDRS.rotation.x=-Math.atan2(Y,Z);
    rig.Actuator.scale.z=Math.hypot(Y,Z)/.096;
    rig.DRSButton.position.z=.02723-.00095*Math.max(0,(drs-.68)/.32);
    if(gear!==s.gear){if(s.gear>gear)up=0;else down=0;gear=s.gear}
    up+=dt;down+=dt;
    const pull=a=>smooth(0,.031,a)*(1-smooth(.05,.15,a));
    for(const finger of fingers){
      finger.lever.value=pull(finger.right?up:down);finger.thumb.value=finger.right?drs:0
    }
    rig.PaddleR.rotation.y=-.154*pull(up);rig.PaddleL.rotation.y=.154*pull(down);
    rig.PedalR.rotation.x=-.079*s.throttle;rig.PedalL.rotation.x=-.089*s.brake;
    rig.AnkleR.rotation.x=-.16*s.throttle;rig.AnkleL.rotation.x=-.178*s.brake;
    helmet.rotation.y=clamp(-s.steer*.38,-.13,.13);helmet.rotation.z=clamp(-s.yawRate*.078,-.075,.075);
    result.hideHead=part===7;
    helmet.visible=rig.SuitTorso.visible=!(fp||result.hideHead);
    for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>9475+223*i?2.75:.014;
    for(const m of rain)m.emissiveIntensity=viewing?1.86:s.brake>.1?4.3:.52+.45*Math.cos(t*13);
    if(remote?interior:fp||viewing||!s.started)display.draw(s,remote?Math.floor(t*4)/4:t);
    ao.visible=!result.servicing&&(remote||!s.pit?.service)
 }
 return result
}
