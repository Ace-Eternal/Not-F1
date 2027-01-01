// RB22 driver, articulated hardware and compressed render model are one assembly.
// Wheel hubs exist synchronously so the pit wall can clone the correct wheel
// even during an offline script load.
function makeRB22(remote=false){
 const T=THREE,rig={},schema=/*ASSEMBLIES*/null;
 for(const [name,[parent,pos]] of Object.entries(schema)){
   const o=rig[name]=new T.Group();o.name=name;o.position.fromArray(pos);
   if(parent)rig[parent].add(o)
 }
 const root=rig.RB22,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name='RB22 • 03';
 // The pit crew removes the rim, not the carbon rotor.
 for(const t of ['FL','FR','RL','RR']){
   rig['Spin'+t].name='Rotor'+t;rig['Carrier'+t].name='Spin'+t
 }
 const lamp=[],rain=[],items=[],display=rb22Display();
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 const wheels=['FL','FR','RL','RR'].map(t=>({t,front:t[0]==='F',pivot:rig['King'+t],spin:rig['Spin'+t]}));
 let mode=2,prev=-1,prior=0,gear=1,up=1,down=1;
 const result={root,body,helmet,rig,opponent:()=>makeRB22(true),eyeY:.802,eyeZ:-.355,ready:false,update,
  reflectionDetail(on){select(on?0:mode)}};
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:13px 22px;color:#fff;background:#10151deb;font:600 13px system-ui;border-radius:5px;z-index:501;pointer-events:none';
 note.textContent='RB22   /   03     ·     LOADING';document.body.append(note);
 function select(n){
    if(prev===n)return;
    for(const part of items)part.m.geometry=part.lod[n];
    prev=n
 }
 function setup(asset){
   for(const {node,tag,mat,lod:levels} of asset.parts){
     if(remote&&/^(Sleeve|Hand|Rev|LCD|Paddle|Ankle|Pedal|Rack|DRSButton)/.test(node))continue;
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
       material.color.set(i<5?0x00e587:i<10?0xff2340:0x2775ff);material.emissive.copy(material.color)
     }
     if(mat.name==='Red diode'){material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;rain.push(material)}
     if(tag.startsWith('Mirror ')){m.name='RB22Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
     if(sleeve)m.userData=binding;
     rig[node].add(m);items.push({m,lod})
   }
   if(!remote)result.mirrors=rb22Mirrors(body,.608,.768,-.667);
   result.ready=true;result.counts=asset.counts;note.remove();snap=dirty=true;
 }
 if(rb22Asset)setup(rb22Asset);else prepareRB22().then(setup).catch(e=>{note.textContent='RB22 · Missing Garage/data/rb22_03.js';console.error(e)});
 function update(dt,s,t){
    if(!result.ready){note.hidden=!root.parent;return}
    rb22Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    mode=remote?0:viewing||(!s.started&&!options.watch)||fp&&quality===2?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.022,.022));
    body.position.y=clamp(s.heave,-.017,.024);
    const steer=Math.tan(clamp(s.steer,-.314159,.314159));
    for(const w of wheels){
      const x=w.pivot.position.x,a=w.front?Math.atan(steer/(1-x*steer/3.4)):0;
      w.pivot.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/.354)%(Math.PI*2):0
      moveTyre(w,s,x,speed,dt);
    }
    rack.rotation.z=-1.4*Math.atan(6.57*steer);
    if(!remote&&Math.abs(rack.rotation.z-prior)>.0005){suit();prior=rack.rotation.z}
    rig.FrontFlapL.rotation.x=rig.FrontFlapR.rotation.x=s.drs*.0872665;
    rig.RearFlap.rotation.x=s.drs*.18326;
    rig.DRSButton.position.z=.026-.00123*s.drs;
    if(gear!==s.gear){if(s.gear>gear)up=0;else down=0;gear=s.gear}
    up+=dt;down+=dt;
    const pull=a=>smooth(0,.031,a)*(1-smooth(.05,.15,a));
    for(const finger of fingers){
      finger.lever.value=pull(finger.right?up:down);finger.thumb.value=finger.right?s.drs:0
    }
    rig.PaddleR.rotation.y=-.23*pull(up);rig.PaddleL.rotation.y=.23*pull(down);
    rig.PedalR.rotation.x=-.079*s.throttle;rig.PedalL.rotation.x=-.089*s.brake;
    rig.AnkleR.rotation.x=-.16*s.throttle;rig.AnkleL.rotation.x=-.178*s.brake;
    helmet.rotation.y=clamp(-s.steer*.38,-.13,.13);helmet.rotation.z=clamp(-s.yawRate*.078,-.075,.075);
    rig.SuitTorso.visible=!fp;
    if(!remote)for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>9550+232*i?2.56:.018;
    for(const m of rain)m.emissiveIntensity=viewing?1.86:s.brake>.1?4.3:.52+.45*Math.cos(t*13);
    if(fp||viewing)display.draw(s,t);
    ao.visible=remote||!s.pit?.service
 }
 return result
}
