// 轮轴同步创建供进站拆轮，旋转制动盘和不旋转的卡钳都留在车上。
function makeMAC26(remote=false){
 const T=THREE,rig={},schema=/*ASSEMBLIES*/null;
 for(const [name,[parent,pos,rotation]] of Object.entries(schema)){
   const o=rig[name]=new T.Group();o.name=name;o.position.fromArray(pos);
   if(rotation)o.quaternion.fromArray(rotation);
   if(parent)rig[parent].add(o)
 }
 const root=rig.MAC26,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name='Cadillac MAC-26 • 11';
 for(const t of ['FL','FR','RL','RR']){
   rig['Spin'+t].name='Rotor'+t;rig['Carrier'+t].name='Spin'+t
 }
 const lamp=[],rain=[],items=[],display=mac26Display();
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 const frontAxes=[-1,1].map(s=>new T.Vector3(.892842307,s*.174669416,s*.415118308).normalize());
 const buttonZ=rig.AeroButton.position.z;
 const wheels=['FL','FR','RL','RR'].map(t=>({t,front:t[0]==='F',pivot:rig['King'+t],spin:rig['Spin'+t]}));
 let mode=2,prev=-1,prior=remote?Infinity:0,gear=1,up=1,down=1,press=0;
 const result={root,body,helmet,rig,get detailLevel(){return prev},opponent:()=>makeMAC26(true),eyeY:.822,eyeZ:-.175,ready:false,update,
  reflectionDetail(on){select(on?0:mode)}};
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:13px 22px;color:#fff;background:#10151deb;font:600 13px system-ui;border-radius:5px;z-index:501;pointer-events:none';
 note.textContent='MAC-26   /   11     ·     LOADING';document.body.append(note);
 function select(n){
    if(prev===n)return;
    for(const part of items)part.m.geometry=part.lod[n];
    prev=n
 }
 function setup(asset){
   for(const {node,tag,mat,lod:source} of asset.parts){
     let lod=source,binding;
     const light=node.startsWith('Rev'),sleeve=node.startsWith('Sleeve');
     const material=mat.name==='Red diode'?mat.clone():tag==='LCD'?display.mat:light?mat.clone():mat;
     if(sleeve){
       // 静态顶点保持只读。每辆车的三个精度级别共用本车的动态位置和浮点法线。
       const attrs=source[2].attributes,rest=attrs.position.array;
       const normal=Float32Array.from(attrs.normal.array,v=>Math.max(-1,v/32767));
       const position=attrs.position.clone().setUsage(T.DynamicDrawUsage);
       const live=new T.BufferAttribute(normal.slice(),3).setUsage(T.DynamicDrawUsage);
       binding={rest,normal,binding:bindSleeve(rest)};
       lod=source.map(src=>{
         const local=new T.BufferGeometry();
         local.attributes={...src.attributes,position,normal:live};local.index=src.index;
         local.boundingSphere=src.boundingSphere.clone();local.boundingSphere.radius+=.3;
         return local
       })
     }
     const m=new T.Mesh(lod[2],material);m.name=tag||node+' · '+mat.name;
     m.receiveShadow=true;m.castShadow=!mat.transparent&&!mat.alphaTest&&!light&&tag!=='LCD';
     if(node.startsWith('Carrier')&&(mat.name==='Sidewall'||mat.name==='Slick'))tread(node.slice(-2),mat,m);
     if(node.startsWith('Hand')&&mat.name==='Glove1')gripMotion(m,mat,node==='HandR');
     if(light){
       const i=Number(node.slice(-2));lamp[i]=material;
       material.color.set(i<5?0x00e587:i<10?0xff2340:0x2775ff);material.emissive.copy(material.color)
     }
     if(mat.name==='Red diode'&&!light){material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;rain.push(material)}
     if(tag.startsWith('Mirror ')){m.name='MAC26Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
     if(sleeve)m.userData=binding;
     rig[node].add(m);items.push({m,lod})
   }
   if(!remote)result.mirrors=mac26Mirrors(body,.5746867,.785095,-.4927268);
   result.ready=true;result.counts=asset.counts;note.remove();snap=dirty=true;
 }
 if(mac26Asset)setup(mac26Asset);else prepareMAC26().then(setup).catch(e=>{note.textContent='MAC26 · Missing Garage/data/cadillac_mac26_detail.js';console.error(e)});
 function update(dt,s,t,showInterior=true){
    if(!result.ready){note.hidden=!root.parent;return}
    mac26Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    mode=remote?0:viewing||(!s.started&&!options.watch)||fp&&quality===2?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.022,.022));
    body.position.y=clamp(s.heave,-.017,.024);
    const steering=clamp(s.steer,-.314159,.314159),steer=Math.tan(steering);
    for(const w of wheels){
      const x=Math.sign(w.pivot.position.x)*(w.front?.772688:.734013),a=w.front?Math.atan(steer/(1-x*steer/3.400071)):0;
      w.pivot.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/.354)%(Math.PI*2):0
      moveTyre(w,s,x,speed,dt);
    }
    rack.rotation.z=-1.4*Math.atan(6.57*steering);
    const interior=!remote||showInterior;
    // 镜头重新看到驾驶舱的当帧，按当前转向重新计算袖口。
    if(!interior)prior=Infinity;
    else if(Math.abs(rack.rotation.z-prior)>(remote?.014:.0005)){suit();prior=rack.rotation.z}
    rig.FrontFlapL.setRotationFromAxisAngle(frontAxes[0],s.drs*.138754);
    rig.FrontFlapR.setRotationFromAxisAngle(frontAxes[1],s.drs*.138754);
    rig.RearFlap.rotation.x=s.drs*.18326;
    const active=remote?s.boost>205:held.has('KeyX')||s.boost>205||viewing&&s.drs>.5;
    press=clamp(press+dt*(active?7.4:-8.6),0,1);
    rig.AeroButton.position.z=buttonZ-.00123*smooth(.72,1,press);
    if(gear!==s.gear){if(s.gear>gear)up=0;else down=0;gear=s.gear}
    up+=dt;down+=dt;
    const pull=a=>smooth(0,.031,a)*(1-smooth(.05,.15,a));
    for(const finger of fingers){
      finger.lever.value=pull(finger.right?up:down);finger.thumb.value=finger.right?press:0
    }
    rig.PaddleR.rotation.y=-.23*pull(up);rig.PaddleL.rotation.y=.23*pull(down);
    rig.PedalR.rotation.x=-.079*s.throttle;rig.PedalL.rotation.x=-.089*s.brake;
    rig.AnkleR.rotation.x=-.16*s.throttle;rig.AnkleL.rotation.x=-.178*s.brake;
    helmet.rotation.y=clamp(-s.steer*.38,-.13,.13);helmet.rotation.z=clamp(-s.yawRate*.078,-.075,.075);
    helmet.visible=rig.SuitTorso.visible=!fp;
    for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>9550+232*i?2.56:.018;
    for(const m of rain)m.emissiveIntensity=viewing?1.86:s.brake>.1?4.3:.52+.45*Math.cos(t*13);
    if(interior)display.draw(s,remote?Math.floor(t*4)/4:t);
    ao.visible=!s.pit?.service
 }
 return result
}
