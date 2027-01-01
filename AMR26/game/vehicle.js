// 2026-12-26 · Codex · AMR26 14 号。Dave Love / Tyler_Dave，CC BY 4.0，详见 Garage/CREDITS.md。
const amr26Link=/^#amr26(?:-(inspect|cockpit|pit|wing|tail|tyre|controls|studio))?$/.exec(location.hash);
let amr26Asset,amr26Pending,amr26Studio;
async function prepareAMR26(){
 if(amr26Asset)return;
 if(amr26Pending)return amr26Pending;
 amr26Pending=(async()=>{
   const spec=additions.find(a=>a[0]==='amr26');
   const packed=await getGLB(spec[1]);
   const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const glb=await new VDGLTF.GLTFLoader().parseAsync(raw,'');
   const model=glb.scene.getObjectByName('AMR26'),parser=glb.parser;
   const levels=new Map(),tasks=[],configured=new Set();
   model.traverse(o=>{
     if(!o.isMesh)return;
     const m=o.material,g=o.geometry;
     // 所有车共享静态几何和图集。颜色、灯和仪表等会变化的部分在车辆实例中独立。
     if(!configured.has(m)){
       configured.add(m);
       if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
       if(/^force_india_carbon/.test(m.name)){
         m.envMapIntensity=.52;m.specularIntensity=.73;m.clearcoat*=.68
       }
       if(/^force_india_(sw_decals|decals|number_14)$/.test(m.name)){
         Object.assign(m,{alphaTest:.26,transparent:false,depthWrite:true,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})
       }
       if(m.name==='glass.003'||m.transmission>0){
         Object.assign(m,{transmission:0,transparent:true,opacity:.23,depthWrite:false})
       }
     }
     o.receiveShadow=true;
     o.castShadow=!m.transparent&&!m.alphaTest&&!/^(LED_|LCD_|mirror_|FLAG_)/.test(m.name);
     const id=parser.associations.get(o)?.meshes;
     const list=parser.json.meshes[id]?.extras?.amrLevels;
     if(!list||list.every(i=>i===list[2]))return;
     tasks.push(Promise.all(list.map(async i=>{
       if(i===list[2])return g;
       const v=new THREE.BufferGeometry();
       v.attributes={...g.attributes};v.boundingSphere=g.boundingSphere;v.boundingBox=g.boundingBox;
       v.setIndex(await parser.getDependency('accessor',i));return v
     })).then(variants=>levels.set(g,variants)))
   });
   await Promise.all(tasks);
   if(!levels.size)throw Error('AMR26 · 缺少分级索引');
   const shadow=amr26Viewer.ground(model).surface;
   shadow.name='Ground contact';shadow.position.y=.012;shadow.rotateZ(Math.PI);
   shadow.material.polygonOffset=true;shadow.material.polygonOffsetFactor=-3;shadow.material.polygonOffsetUnits=-2;
   amr26Asset={model,levels,shadow,counts:parser.json.asset.extras.triangles}
 })().finally(()=>{amr26Pending=null});
 return amr26Pending
}
async function selectAMR26(){
 const msg=document.createElement('div');
 msg.style.cssText='position:fixed;z-index:200;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#003a35ed;border-bottom:2px solid #cded35;font:600 13px system-ui;border-radius:6px;pointer-events:none';
 msg.textContent='ASTON MARTIN  /  AMR26  14  ·  LOADING';document.body.append(msg);
 audiSwitching=true;
 try{await prepareAMR26();msg.remove();return true}
 catch(e){
   console.error(e);msg.textContent='AMR26 · 请检查 Garage/data/aston_martin_amr26_14.js';
   setTimeout(()=>msg.remove(),5000);return false
 }finally{audiSwitching=false}
}
// 0 为整车，7 在舱内，11 和 12 是前后翼。末三项供游戏 Y 键查看轮组。
function amr26Views(){
 return [[-2.423,.29,36.3,0,.463,-.782],[-Math.PI/2,.104,35.4,0,.478,-.026],
   [.879,.26,36.3,0,.471,.735],[Math.PI,.14,19.1,0,.433,-2.13],
   [-2.19,.28,11.5,-.62,.414,-1.35],[-2.33,.331,12.2,-.42,.551,-.201],
   [-.88,.56,13.84,-.181,.732,-.179],[0,.142,41.6,0,.635,-.411],
   [0,.104,16.5,0,.47,2.19],[1.38,.129,15.7,.295,.517,.72],
   [Math.PI,1.566,56,0,.354,-.008],[-2.57,.383,13.97,-.135,.2,-2.245],
   [.545,.284,13.12,0,.819,2.289],[-1.095,.422,10.7,-.098,.639,.342],
   [.641,.144,12.6,.036,.347,2.372],[-2.089,.255,9.99,-.78,.354,-1.49],
   [-2.331,.534,6.67,-.612,.475,-1.395],[-.997,.212,10.45,-.765,.352,1.936]]
}
function amr26Mirrors(body){
 const T=THREE,back=new T.PerspectiveCamera(14.5,3.6,.032,1200),faces=[];
 const target=vec(),up=vec();
 body.updateWorldMatrix(true,true);
 const inverse=body.matrixWorld.clone().invert();
 body.traverse(o=>{
   if(!o.isMesh||!/^mirror_[LR]$/.test(o.material.name))return;
   const center=new T.Box3().setFromObject(o).getCenter(vec()).applyMatrix4(inverse);
   const normals=o.geometry.attributes.normal,n=vec();
   for(let j=0;j<normals.count;j++)n.add(target.fromBufferAttribute(normals,j));
   n.normalize().transformDirection(new T.Matrix4().multiplyMatrices(inverse,o.matrixWorld));
   const rt=new T.WebGLRenderTarget(432,120,{type:hdr,depthBuffer:true});
   rt.texture.repeat.set(-1,-1);rt.texture.offset.set(1,1);
   const feed=new T.MeshBasicMaterial({map:rt.texture,side:T.DoubleSide,toneMapped:false});
   faces.push({screen:o,center,n,chrome:o.material,feed,rt,ray:vec(),passes:0})
 });
 if(faces.length!==2)throw Error('AMR26 · 镜面不完整');
 let step=0;
 function draw(active,force,cycle=2,defer=false){
   let mask=0;
   for(const [i,m] of faces.entries()){
     m.screen.material=active?m.feed:m.chrome;
     if(active&&visibleMirror(m.screen))mask|=1<<i
   }
   if(!mask||!force&&(defer||frame%(quality?cycle:4)))return;
   const prior=renderer.getRenderTarget(),shadows=renderer.shadowMap.needsUpdate;
   renderer.shadowMap.needsUpdate=false;
   const matrix=body.matrixWorld,which=mask===3&&!force?1<<(step++%2):mask;
   for(const {screen} of faces)screen.visible=false;
   car.reflectionDetail(true);
   try{
     for(const [i,m] of faces.entries()){
       if(!(which&(1<<i)))continue;
       back.position.copy(m.center).applyMatrix4(matrix);
       back.up.copy(up.set(0,1,0).transformDirection(matrix));
       const normal=target.copy(m.n).transformDirection(matrix);
       m.ray.subVectors(back.position,camera.position).normalize().reflect(normal);
       back.lookAt(target.copy(back.position).add(m.ray));
       renderer.setRenderTarget(m.rt);renderer.render(scene,back);m.passes++
     }
   }finally{
     for(const {screen} of faces)screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(prior)
   }
 }
 draw.faces=faces;
 return draw
}
function makeAMR26(spec,remote=false){
 const T=THREE,asset=amr26Asset,model=asset.model.clone();
 const root=new T.Group(),body=new T.Group(),running=new T.Group(),rack=new T.Group();
 root.name=spec[2];body.name='Chassis';running.name='Axles';rack.name='Rack';
 root.add(body,running);body.add(model,rack);
 // 原作者车头沿 +Z，赛道沿 −Z。轮心保持地面高度，只让簧上部分随车身升沉。
 model.rotation.y=running.rotation.y=Math.PI;
 const rig={};
 for(const name of ['steering_wheel','steer_fl','steer_fr','front_flap','drs_flap','suspension','rear_linkage','front_linkage']){
   rig[name]=model.getObjectByName(name)
 }
 const control=rig.steering_wheel;
 rack.position.set(0,control.position.y,-control.position.z);
 const lod=[],rain=[],links=[];
 let mode=-1,selected=-1;
 model.traverse(o=>{
   if(!o.isMesh)return;
   const levels=asset.levels.get(o.geometry);
   if(levels)lod.push({o,levels});
   if(remote)o.castShadow=false;
   if(o.morphTargetInfluences)links.push(o);
   if(/Rain.*ruby/i.test(o.material.name)){
     o.material=o.material.clone();rain.push(o.material)
   }
 });
 const wheels=['fl','fr','rl','rr'].map(tag=>{
   const front=tag[0]==='f',sign=tag[1]==='l'?-1:1;
   const axle=front?amr26Contact.front:amr26Contact;
   const wheel=model.getObjectByName('wheel_'+tag);
   const steer=rig['steer_'+tag];
   running.add(front?steer:wheel);
   if(!front)running.add(model.getObjectByName('upright_'+tag));
   // 只把内外胎、轮辋和轮锁交给换胎系统，主轴及制动件留在车上。
   const spin=new T.Group();
   spin.name='Spin'+tag.toUpperCase();rig[spin.name]=spin;
   for(const part of wheel.children.slice())if(part.userData.wheel_role==='rim_tyre')spin.add(part);
   wheel.add(spin);
   return {wheel,steer,front,sign,axle}
 });
 if(remote)control.visible=false;
 const display=remote?null:amr26Viewer.instruments(control);
 const mirrors=remote?null:amr26Mirrors(body);
 const pilot=makeAMR26Pilot(body,rack,remote);
 const shadow=asset.shadow.clone();
 root.add(shadow);
 function select(level){
   if(selected===level)return;
   for(const part of lod)part.o.geometry=part.levels[level];
   selected=level
 }
 let tick=-1,gear=-2;
 function update(dt,s,t){
   const inspect=!remote&&options.inspect,fp=!remote&&!inspect&&options.view===1;
   mode=remote?0:inspect||!s.started||fp&&quality===2?2:quality===0&&!fp||options.view===2&&camera.position.distanceTo(root.position)>16?0:1;
   select(mode);
   body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.021,.021));
   body.position.y=clamp(s.heave,-.017,.024);
   const steer=clamp(s.steer,-17*Math.PI/180,17*Math.PI/180);
   const amount=steer/(17*Math.PI/180);
   control.rotation.z=2.16*amount;rack.rotation.z=-control.rotation.z;
   for(const {wheel,steer:pivot,front,sign,axle} of wheels){
     const angle=front?steer*(1+sign*.0578*amount):0;
     if(front)pivot.rotation.y=-angle;
     const speed=(s.speed-sign*axle.x*s.yawRate)/Math.cos(angle)*(front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
     wheel.rotation.x=s.started&&!inspect?(wheel.rotation.x+dt*speed/axle.r)%(Math.PI*2):0
   }
   rig.front_flap.rotation.x=-.15*s.drs;rig.drs_flap.rotation.x=-.25*s.drs;
   for(const part of links){
     const d=part.morphTargetDictionary,v=part.morphTargetInfluences;
     if(d.Travel!==undefined)v[d.Travel]=s.drs;
     if(d.Left!==undefined)v[d.Left]=Math.max(0,-amount);
     if(d.Right!==undefined)v[d.Right]=Math.max(0,amount)
   }
   for(const light of rain)light.emissiveIntensity=inspect?1.65:s.brake>.1?4.3:.76+.65*Math.cos(t*14);
   if((fp||inspect)&&(t<tick||t-tick>=.04||gear!==s.gear||snap)){
     gear=s.gear;tick=t;
     const speed=Math.round(Math.abs(s.speed)*3.6),rpm=Math.round(s.rpm),aero=Math.round(100*s.drs);
     display.paint(speed,aero,{speed,rpm,aero,gear:!s.started?'N':gear<0?'R':gear,
       lit:clamp(Math.floor((rpm-8500)/265),0,15),soc:Math.round(25*s.energy),
       brake:Math.round(100*s.brake),lap:s.lap,
       delta:s.best&&s.timing&&Number.isFinite(s.delta)?(s.delta>0?'+':'')+clamp(s.delta,-99,99).toFixed(3):'--.---',
       mode:s.pit?.lane?'PIT':s.harvest>0?'REGEN':s.boost>205?'BOOST':'ALO14'})
   }
   pilot.pose(dt,s,fp,inspect);
   shadow.visible=remote||!s.pit?.service
 }
 return {root,body,rig,ready:true,modelKey:'amr26',eyeY:.78,eyeZ:-.1,display,mirrors,counts:asset.counts,
   get detailLevel(){return mode},update,reflectionDetail:enabled=>select(enabled?0:mode),
   opponent:()=>makeAMR26(spec,true)}
}
