function makeW17(remote=false){
 const T=THREE,rig={},schema=/*ASSEMBLIES*/null;
 for(const [name,[parent,pos,rot]] of Object.entries(schema)){
   const o=rig[name]=new T.Group();o.name=name;o.position.fromArray(pos);
   if(rot)o.quaternion.fromArray(rot);
   if(parent)rig[parent].add(o)
 }
 const root=rig.W17,body=rig.Chassis,rack=rig.Rack,helmet=rig.Helmet;
 root.name='Mercedes-AMG W17 • 63';
 for(const t of ['FL','FR','RL','RR']){
   rig['Spin'+t].name='Rotor'+t;rig['Carrier'+t].name='Spin'+t
 }
 const lamp=[],rain=[],items=[],display=w17Display();
 /*FLEX*/
 /*ARM_KINEMATICS*/
 /*CONTACT*/
 // 主销、外倾和滚动分层，换胎时仅移走轮辋和胎体。
 const hinges=Object.entries(w17Axes.hinges).map(([name,h])=>[rig[name],new T.Vector3(...h.axis).normalize(),h.degrees*Math.PI/180]);
 const wheels=['FL','FR','RL','RR'].map(t=>({t,front:t[0]==='F',pivot:rig['King'+t],rest:rig['King'+t].position.clone(),spin:rig['Spin'+t]}));
 let mode=2,prev=-1,prior=remote?Infinity:0,gear=1,up=1,down=1;
 const result={root,body,helmet,rig,opponent:()=>makeW17(true),eyeY:w17Eye[1],eyeZ:w17Eye[2],ready:false,update,
  get mode(){return mode},reflectionDetail(on){select(on?0:mode)}};
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:13px 22px;color:#fff;background:#10151deb;font:600 13px system-ui;border-radius:5px;z-index:501;pointer-events:none';
 note.textContent='W17   /   63     ·     LOADING';document.body.append(note);
 function select(n){
    if(prev===n)return;
    for(const part of items)part.m.geometry=part.lod[n];
    prev=n
 }
 function setup(asset){
   for(const {node,tag,mat,lod} of asset.parts){
     const light=node.startsWith('Rev'),sleeve=node.startsWith('Sleeve');
     // 静态顶点保持只读。每辆车的三个精度级别共用本车的动态位置和浮点法线。
     let variants=lod,binding;
     if(sleeve){
       const attrs=lod[2].attributes,rest=attrs.position.array;
       const normal=Float32Array.from(attrs.normal.array,v=>Math.max(-1,v/32767));
       const position=attrs.position.clone().setUsage(T.DynamicDrawUsage);
       const live=new T.BufferAttribute(normal.slice(),3).setUsage(T.DynamicDrawUsage);
       binding={rest,normal,binding:bindSleeve(rest)};
       variants=lod.map(g=>{
         const v=new T.BufferGeometry();
         v.attributes={...g.attributes,position,normal:live};v.setIndex(g.index);
         v.boundingSphere=g.boundingSphere.clone();v.boundingSphere.radius+=.28;
         return v
       })
     }
     const material=mat.name==='Red diode'||mat.name==='Mint'?mat.clone():tag==='LCD'?display.mat:light?mat.clone():mat;
     const m=new T.Mesh(variants[2],material);m.name=tag||node+' · '+mat.name;
     m.receiveShadow=true;m.castShadow=!mat.alphaTest&&!light&&tag!=='LCD';
     if(node.startsWith('Carrier')&&(mat.name==='Sidewall'||mat.name==='Slick'))tread(node.slice(-2),mat,m);
     if(node.startsWith('Hand')&&mat.name==='Glove1')gripMotion(m,mat,node==='HandR');
     if(light){
       const i=Number(node.slice(-2));lamp[i]=material;
       material.color.set(i<5?0x00e587:i<10?0xff2340:0x2775ff);material.emissive.copy(material.color)
     }
     if(mat.name==='Mint'){material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;material.emissive.copy(material.color)}
     if(mat.name==='Red diode'){material.onBeforeCompile=mat.onBeforeCompile;material.customProgramCacheKey=mat.customProgramCacheKey;rain.push(material)}
     if(tag.startsWith('Mirror ')){m.name='W17Mirror'+(tag.endsWith('L')?-1:1);m.castShadow=false}
     if(sleeve)m.userData=binding;
     rig[node].add(m);items.push({m,lod:variants})
   }
   if(!remote)result.mirrors=w17Mirrors(body);
   result.patches=patches;result.display=display;result.ready=true;result.counts=asset.counts;note.remove();snap=dirty=true;
 }
 if(w17Asset)setup(w17Asset);else prepareW17().then(setup).catch(e=>{note.textContent='W17 · Missing Garage/data/mercedes_w17_detail.js';console.error(e)});
 function update(dt,s,t,showInterior=true){
    if(!result.ready){note.hidden=!root.parent;return}
    w17Track.value=options.inspect&&options.studio?0:1;
    const viewing=!remote&&options.inspect,fp=!remote&&!viewing&&options.view===1;
    mode=remote?0:viewing||(!s.started&&!options.watch)||fp&&quality===2?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
    select(mode);
    body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.022,.022));
    body.position.y=clamp(s.heave,-.017,.024);
    const steering=clamp(s.steer,-Math.PI/10,Math.PI/10),steer=Math.tan(steering);
    for(const w of wheels){
      const x=w.rest.x,a=w.front?Math.atan(steer/(1-x*steer/w17Axes.wheelbase)):0;
      if(w.front){
        const d=Math.sign(x)*w17Axes.kingpin_inset,h=w17Axes.kingpin_trail;
        w.pivot.position.x=x+d*(Math.cos(a)-1)+h*Math.sin(a);
        w.pivot.position.z=w.rest.z+d*Math.sin(a)-h*(Math.cos(a)-1);
      }
      w.pivot.rotation.y=-a;
      const speed=(s.speed-x*s.yawRate)/Math.cos(a)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
      w.spin.rotation.x=s.started&&!viewing?(w.spin.rotation.x-dt*speed/.354)%(Math.PI*2):0
      moveTyre(w,s,x,speed,dt);
    }
    rack.rotation.z=-1.4*Math.atan(6.57*steering);
    const interior=!remote||showInterior;
    // 镜头重新看到驾驶舱的当帧，按当前转向重新计算袖口。
    if(!interior)prior=Infinity;
    else if(Math.abs(rack.rotation.z-prior)>.0005){suit();prior=rack.rotation.z}
    for(const [flap,axis,radians] of hinges)flap.quaternion.setFromAxisAngle(axis,s.drs*radians);
    rig.AeroLink.rotation.x=.0815*s.drs;
    rig.AeroButton.position.z=.024-.00123*Math.max(0,(s.drs-.72)/.28);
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
    for(let i=0;i<15;i++)lamp[i].emissiveIntensity=s.rpm>9550+232*i?2.56:.018;
    for(const m of rain)m.emissiveIntensity=viewing?1.86:s.brake>.1?4.3:.52+.45*Math.cos(t*13);
    if(interior)display.draw(s,remote?Math.floor(t*4)/4:t);
    ao.visible=remote||!s.pit?.service
 }
 return result
}
