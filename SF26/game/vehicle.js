// SF26 driver, articulated hardware and compressed render model are one assembly.
// Wheel hubs exist synchronously so the pit wall can clone the correct wheel
// even during an offline script load.
function makeSF26(remote=false){
 const T=THREE,rig={},schema=/*ASSEMBLIES*/null;
 for(const [name,[parent,pos,q]] of Object.entries(schema)){
   const o=rig[name]=new T.Group();o.name=name;o.position.fromArray(pos);o.quaternion.fromArray(q);
   if(parent)rig[parent].add(o)
 }
 const root=rig.SF26,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name='SF-26 • 44';
 // The pit crew removes the rim, not the carbon rotor.
 for(const t of ['FL','FR','RL','RR']){
   rig['Spin'+t].name='Rotor'+t;rig['Carrier'+t].name='Spin'+t
 }
 const lamp=[],rain=[],items=[],display=sf26Display();
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 const wheels=['FL','FR','RL','RR'].map(t=>({t,front:t[0]==='F',pivot:rig['King'+t],spin:rig['Spin'+t],x:rig['King'+t].position.x,z:rig['King'+t].position.z}));
 let mode=2,prev=-1,prior=NaN,gear=1,up=1,down=1;
 const result={root,body,helmet,rig,patches,display,modelKey:'sf26',opponent:()=>makeSF26(true),eyeY:.846,eyeZ:-.026,ready:false,update,
  reflectionDetail(on){select(on?0:mode)}};
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:13px 22px;color:#fff;background:#10151deb;font:600 13px system-ui;border-radius:5px;z-index:501;pointer-events:none';
 note.textContent='SF-26   /   44     ·     LOADING';document.body.append(note);
 function select(n){
    if(prev===n)return;
    for(const part of items)part.m.geometry=part.lod[n];
    prev=n
 }
 let linkage=[];
 function connect(aero){
   linkage=aero.links.map(({key,base,tip,rail,slide})=>{
     const O=rig[key].position,A=new T.Vector3().fromArray(base),B=new T.Vector3().fromArray(tip);
     const dy=B.y-O.y,dz=B.z-O.z,ey=O.y-A.y,ez=O.z-A.z;
     const rest=B.clone().sub(A).normalize(),start=Math.atan2(-rest.y,rest.z);
     const beam=rig[rail],piston=rig[slide],wing=rig[key];
     return ()=>{
        const a=wing.rotation.x,c=Math.cos(a),s=Math.sin(a),y=ey+dy*c-dz*s,z=ez+dy*s+dz*c;
        beam.rotation.x=Math.atan2(-y,z)-start;
        piston.position.copy(rest).multiplyScalar(Math.hypot(y,z))
     }
   })
 }
 function setup(asset){
   arms=asset.arms;matrices=new Float32Array(arms.bones.length*12);
   connect(asset.aero);
   for(const {node,tag,mat,lod:levels} of asset.parts){
     if(remote&&/^(Rev|Ankle|Pedal|Footwell)/.test(node))continue;
     const light=node.startsWith('Rev'),sleeve=node.startsWith('Sleeve');
     // Keep compressed normals on the static car. Live sleeves stream three
     // floats per normal, sharing one set of writable attributes across LODs.
     // The bind pose and all index buffers stay immutable and reusable.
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
         mesh.setIndex(g.index);mesh.boundingSphere=g.boundingSphere;
         return mesh
       })
     }
     const material=mat.name==='Red diode'?mat.clone():tag==='LCD'?display.mat:light?mat.clone():mat;
     const m=new T.Mesh(lod[2],material);m.name=tag||node+' · '+mat.name;
     m.receiveShadow=true;m.castShadow=!mat.alphaTest&&!light&&tag!=='LCD';
     if(node.startsWith('Carrier')&&(mat.name==='Sidewall'||mat.name==='Slick'))tread(node.slice(-2),mat,m);
     if(node.startsWith('Hand')&&mat.name==='Glove1')gripMotion(m,mat,node==='HandR');
     if(light){
       const i=Number(node.slice(-2));lamp[i]=material;
       material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;
       material.color.set(i<5?0x00e587:i<10?0xff2340:0x2775ff);material.emissive.copy(material.color);material.color.multiplyScalar(.037);material.roughness=.39
     }
     if(mat.name==='Red diode'){material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;rain.push(material)}
     if(tag.startsWith('Mirror ')){m.name='SF26Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
     if(sleeve)m.userData=binding;
     rig[node].add(m);items.push({m,lod})
   }
   if(!remote)result.mirrors=sf26Mirrors(body,.610,.816,-.406);
   result.ready=true;result.counts=asset.counts;note.remove();snap=dirty=true;
 }
 if(sf26Asset)setup(sf26Asset);else prepareSF26().then(setup).catch(e=>{note.textContent='SF26 · Missing Garage/data/ferrari_sf26_44.js';console.error(e)});
 function update(dt,s,t){
    if(!result.ready){note.hidden=!root.parent;return}
    sf26Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    mode=remote?0:viewing||(!s.started&&!options.watch)?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.022,.022));
    body.position.y=clamp(s.heave,-.017,.024);
    const steer=Math.tan(clamp(s.steer,-Math.PI/10,Math.PI/10));
    for(const w of wheels){
      const x=w.x,a=w.front?Math.atan(steer/(1-x*steer/sf26Wheelbase)):0;
      w.pivot.position.x=x+.081*Math.sin(a);
      w.pivot.position.z=w.z+.081*(1-Math.cos(a));
      w.pivot.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/.35763)%(Math.PI*2):0
      moveTyre(w,s,w.pivot.position.x,speed,dt);
    }
    rack.rotation.z=-1.4*Math.atan(6.57*Math.atan(steer));
    const near=!remote||root.position.distanceToSquared(car.root.position)<400;
    if(near&&(!Number.isFinite(prior)||Math.abs(rack.rotation.z-prior)>(remote?.012:.0005))){suit();prior=rack.rotation.z}
    rig.FrontFlap.rotation.x=s.drs*sf26Asset.aero.front;
    rig.RearFlap.rotation.x=s.drs*sf26Asset.aero.rear;
    for(const follow of linkage)follow();
    rig.DRSButton.position.z=.028-.00021*Math.max(0,(s.drs-.88)/.12);
    if(gear!==s.gear){if(s.gear>gear)up=0;else down=0;gear=s.gear}
    up+=dt;down+=dt;
    const pull=a=>smooth(0,.031,a)*(1-smooth(.05,.15,a));
    for(const finger of fingers){
      finger.lever.value=pull(finger.right?up:down);finger.thumb.value=finger.right?s.drs:0
    }
    rig.PaddleR.rotation.y=-.141*pull(up);rig.PaddleL.rotation.y=.141*pull(down);
    rig.PedalR.rotation.x=-.079*s.throttle;rig.PedalL.rotation.x=-.089*s.brake;
    rig.AnkleR.rotation.x=-.16*s.throttle;rig.AnkleL.rotation.x=-.178*s.brake;
    helmet.rotation.y=clamp(-s.steer*.38,-.13,.13);helmet.rotation.z=clamp(-s.yawRate*.078,-.075,.075);
    helmet.visible=!fp;rig.SuitTorso.visible=!fp;
    if(!remote)for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>9550+232*i?2.8:.003;
    for(const m of rain)m.emissiveIntensity=viewing?1.86:s.brake>.1?4.3:.52+.45*Math.cos(t*13);
    if(fp||viewing||remote&&near)display.draw(s,t);
    ao.visible=remote||!s.pit?.service
 }
 return result
}
