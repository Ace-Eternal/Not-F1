// Use shared trackside meshes. The older V10 uses its own procedural
// suspension rig. Pool by model to bound allocations across race restarts.
const raceCars=(()=>{
 const models=new Map();
 // At one metre per ~40 pixels a wheel nut or a dashboard screw costs a
 // separate draw but covers less than a pixel. Keep all of the live rig and
 // its original materials for close passes. Build a second exterior once per
 // model, directly from the existing low-detail meshes, for smaller images.
 const T=THREE,draws=new Map(),depthOnly=new T.MeshBasicMaterial({side:T.DoubleSide});
 const trim=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide});
 function finishShader(shader){
   shader.vertexShader='attribute vec2 finish; varying vec2 surfaceFinish;\n'+shader.vertexShader
     .replace('#include <begin_vertex>','#include <begin_vertex>\n surfaceFinish=finish;');
   shader.fragmentShader='varying vec2 surfaceFinish;\n'+shader.fragmentShader
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=surfaceFinish.x;')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=surfaceFinish.y;')
 }
 // A sun texel is 35-39 mm wide. Weld shadow vertices independently of UV,
 // paint and face normals. Each moving joint keeps its own silhouette.
 function shadowHull(parts,scale=32){
   const vertices=[],faces=[],cells=new Map(),point=vec();
   for(const part of parts){
     const g=part.geometry,pos=g.attributes.position,ix=g.index?.array;
     const remap=new Uint32Array(pos.count);
     function corner(i){
       if(remap[i])return remap[i]-1;
       point.fromBufferAttribute(pos,i).applyMatrix4(part.matrix);
       const key=Math.round(point.x*scale)+512*(Math.round(point.y*scale)+512*Math.round(point.z*scale));
       let j=cells.get(key);
       if(j===undefined){
         j=vertices.length/3;cells.set(key,j);vertices.push(point.x,point.y,point.z)
       }
       remap[i]=j+1;return j
     }
     for(let i=0,n=ix?ix.length:pos.count;i<n;i+=3){
       const a=corner(ix?ix[i]:i),b=corner(ix?ix[i+1]:i+1),c=corner(ix?ix[i+2]:i+2);
       if(a!==b&&a!==c&&b!==c)faces.push(a,b,c)
     }
   }
   if(!faces.length)return null;
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
   g.setIndex(faces);
   if(simplifier&&faces.length>1200){
     const [reduced]=simplifier.simplify(g.index.array,g.attributes.position.array,3,
       Math.floor(faces.length*.11)*3,scale===32?.015:.008,['ErrorAbsolute','Prune']);
     if(reduced.length>=60)g.setIndex(new T.BufferAttribute(reduced,1))
   }
   g.computeBoundingSphere();return g
 }
 function caster(geometry){
   const part=new T.Mesh(geometry,depthOnly);
   part.name='Sun silhouette';part.castShadow=true;part.layers.set(6);
   return part
 }
 // Fuse pieces without losing their individual wheel, helmet or flap
 // motion. Keep the independent simplifications of each joint, including
 // coincident vertices that live in different joint coordinate systems.
 const jointSlots=32,paintSlots=16;
 const jointShader='attribute float jointSlot; uniform mat4 jointPose['+jointSlots+'];\n';
 function joinLevels(batches){
   const first=batches.find(b=>b[0])?.[0];
   if(!first)return null;
   const count=batches.reduce((n,[g])=>n+(g?.attributes.position.count||0),0);
   const attributes={jointSlot:new T.BufferAttribute(new Uint8Array(count),1)};
   for(const [name,a] of Object.entries(first.attributes))
     attributes[name]=new T.BufferAttribute(new a.array.constructor(count*a.itemSize),a.itemSize,a.normalized);
   let base=0;
   for(const [slot,[g]] of batches.entries()){
     if(!g)continue;
     for(const [name,a] of Object.entries(g.attributes))
       attributes[name].array.set(a.array,base*a.itemSize);
     const end=base+g.attributes.position.count;
     attributes.jointSlot.array.fill(slot,base,end);base=end
   }
   // Positions are joint-local, so bound the swept volume of the car.
   const sphere=new T.Sphere(vec(0,.55,0),4);
   const levels=[];
   for(let level=0;level<batches[0].length;level++){
     const size=batches.reduce((n,b)=>n+(b[level]?.index.count||0),0);
     const faces=count>65535?new Uint32Array(size):new Uint16Array(size);
     let start=0,cursor=0;
     for(const batch of batches){
       const g=batch[level];if(!g)continue;
       for(const i of g.index.array)faces[cursor++]=start+i;
       start+=g.attributes.position.count
     }
     const merged=new T.BufferGeometry();
     merged.attributes={...attributes};merged.boundingSphere=sphere;
     merged.setIndex(new T.BufferAttribute(faces,1));
     levels.push(merged)
   }
   return levels
 }
 function articulatedHardware(geometry,nodes,source=trim){
   const material=source.clone();
   const mesh=new T.Mesh(geometry,material);
   const world=new Float32Array(paintSlots*16),view=new Float32Array(paintSlots*16);
   const normals=new Float32Array(paintSlots*9),modelView=new T.Matrix4(),normal=new T.Matrix3();
   if(source===trim)material.name='Trackside hardware';
   mesh.name=material.name;mesh.receiveShadow=true;mesh.visible=false;
   mesh.renderOrder=source===trim?-1:source.id<trim.id?-2:0;
   material.customProgramCacheKey=()=>source===trim?'rig hardware':'rig surface '+source.customProgramCacheKey();
   material.onBeforeCompile=(shader,renderer)=>{
     if(source===trim)finishShader(shader);
     else source.onBeforeCompile(shader,renderer);
     shader.uniforms.jointView={value:view};
     shader.uniforms.jointWorld={value:world};
     shader.uniforms.jointNormal={value:normals};
     // Substitute just the per-object matrices in the standard material.
     // 16 joints use 176 vertex uniform vectors, below the WebGL 2 floor.
     shader.vertexShader=`
       attribute float jointSlot;
       uniform mat4 jointView[${paintSlots}],jointWorld[${paintSlots}];
       uniform mat3 jointNormal[${paintSlots}];
     `+shader.vertexShader.replace('#include <beginnormal_vertex>',`
       #define modelMatrix jointWorld[int(jointSlot)]
       #define modelViewMatrix jointView[int(jointSlot)]
       #define normalMatrix jointNormal[int(jointSlot)]
       #include <beginnormal_vertex>`)
   };
   mesh.onBeforeRender=(renderer,scene,eye)=>{
     for(let i=0;i<nodes.length;i++){
       const matrix=nodes[i].matrixWorld;
       matrix.toArray(world,i*16);
       modelView.multiplyMatrices(eye.matrixWorldInverse,matrix).toArray(view,i*16);
       normal.getNormalMatrix(modelView).toArray(normals,i*9)
     }
   };
   return mesh
 }
 function articulatedShadow(geometry,nodes){
   const mesh=caster(geometry),pose=new Float32Array(jointSlots*16);
   const modelView=new T.Matrix4();
   const material=mesh.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});
   material.onBeforeCompile=shader=>{
     shader.uniforms.jointPose={value:pose};
     shader.vertexShader=jointShader+
       shader.vertexShader.replace('#include <project_vertex>',`
         vec4 mvPosition=jointPose[int(jointSlot)]*vec4(transformed,1.);
         gl_Position=projectionMatrix*mvPosition;`)
   };
   mesh.onBeforeShadow=(renderer,object,camera,shadowCamera)=>{
     // Compose in JS just as individual Three meshes do. Keeping world
     // coordinates out of the float shader also avoids depth rounding.
     for(let i=0;i<nodes.length;i++)
       modelView.multiplyMatrices(shadowCamera.matrixWorldInverse,nodes[i].matrixWorld).toArray(pose,i*16)
   };
   return mesh
 }
 // Hold the original tyre contact shaders, moving flaps and suspension.
 // On the tracked car the remaining rigid cast surfaces can be welded too.
 // Each mesh reads its actual joint matrix, so it never enters the hierarchy
 // cloned by the pit crew and cannot interfere with a wheel change.
 const drivers=new WeakMap();
 let activeDriver=null;
 function rigidCaster(m){
   return m.isMesh&&m.castShadow&&!m.customDepthMaterial&&!m.isInstancedMesh&&!m.userData.independentTransform
 }
 function driverGeometry(model){
   const cached=drivers.get(model);
   if(cached&&cached.library===simplifier)return cached;
   // The first Grand Prix can load the reducer after a solo drive. These
   // hulls belong only to this driver and are never shared with rivals.
   if(cached)for(const part of cached.layer.children)part.geometry.dispose();
   const joints=new Map(),layer=new T.Group();
   layer.name='Moving sun depth';
   // The X01 has a separate reflection-only index buffer. Its shadow
   // still needs the complete original silhouette.
   model.reflectionDetail?.(true,true);
   model.root.traverse(m=>{
     if(!rigidCaster(m)||
        !/^(Chassis|King..|Spin..|Rotor..|Camber..|Monocoque|Crimson \/ woven carbon|Upright ..)$/.test(m.parent.name))return;
     if(!joints.has(m.parent))joints.set(m.parent,[]);
     m.updateMatrix();joints.get(m.parent).push(m)
   });
   for(const [node,parts] of joints){
     const geometry=shadowHull(parts,52);
     if(!geometry){joints.delete(node);continue}
     const shadow=caster(geometry);
     shadow.matrixAutoUpdate=shadow.matrixWorldAutoUpdate=false;
     shadow.matrixWorld=node.matrixWorld;
     layer.add(shadow)
   }
   model.reflectionDetail?.(false);
   const driver={joints,layer,library:simplifier,parts:[]};
   drivers.set(model,driver);return driver
 }
 function driverShadow(onTrack){
   const next=onTrack&&!state.pit?.lane&&car.ready!==false?driverGeometry(car):null;
   // Some garage models swap entire child lists between camera distances.
   if(next===activeDriver&&(!next||next.parts[0]?.parent||!next.parts.length))return;
   if(activeDriver){
     scene.remove(activeDriver.layer);
     for(const m of activeDriver.parts)m.castShadow=true;
     activeDriver.parts.length=0
   }
   activeDriver=next;
   if(!next)return;
   for(const [node] of next.joints)for(const m of node.children){
     if(!rigidCaster(m))continue;
     next.parts.push(m);m.castShadow=false
   }
   scene.add(next.layer)
 }
 function hardware(parts){
   const p=[],n=[],c=[],f=[],indices=[],point=vec(),normal=vec(),basis=new T.Matrix3();
   for(const part of parts){
     const {geometry:g,material:m}=part,a=g.attributes,ix=g.index?.array;
     const remap=new Uint32Array(a.position.count);
     basis.getNormalMatrix(part.matrix);
     for(let i=0,end=ix?ix.length:a.position.count;i<end;i++){
       const j=ix?ix[i]:i;
       if(!remap[j]){
         point.fromBufferAttribute(a.position,j).applyMatrix4(part.matrix);
         normal.fromBufferAttribute(a.normal,j).applyNormalMatrix(basis);
         const light=a.accessLight?a.accessLight.getX(j):1;
         p.push(point.x,point.y,point.z);n.push(normal.x,normal.y,normal.z);
         if(m.userData.rb14Palette){
           c.push(a.color.getX(j)*light,a.color.getY(j)*light,a.color.getZ(j)*light);
           f.push(a.rb14Surface.getX(j),a.rb14Surface.getY(j))
         }else{
           c.push(m.color.r*light,m.color.g*light,m.color.b*light);
           f.push(m.roughness,m.metalness)
         }
         remap[j]=p.length/3
       }
       indices.push(remap[j]-1)
     }
   }
   const g=new T.BufferGeometry();
   for(const [key,data,size] of [['position',p,3],['normal',n,3],['color',c,3],['finish',f,2]])
     g.setAttribute(key,new T.Float32BufferAttribute(data,size));
   g.setIndex(indices);g.computeBoundingSphere();return g
 }
 // Generate view-distance indices once. All variants retain the original
 // UVs, normals, vertex colours, cavity fields and live material uniforms.
 function geometryLibrary(){
   /* MESHOPT_SIMPLIFIER */ return null
 }
 let simplifier,loading;
 async function loadGeometryLibrary(){
   // The existing authored meshes are also playable on browsers that
   // disallow WebAssembly for local files.
   try{
     const lib=geometryLibrary();
     if(lib?.supported){await lib.ready;simplifier=lib}
   }catch(error){console.warn('Using authored car meshes',error)}
 }
 const distances=new WeakMap();
 function roadLevels(g){
   if(distances.has(g))return distances.get(g);
   const ix=g.index?.array,{position,normal,uv}=g.attributes;
   const levels=[g,g,g];distances.set(g,levels);
   if(!simplifier||!ix||ix.length<720||!normal||!(position.array instanceof Float32Array))return levels;
   const count=position.count,stride=uv?5:3,attrs=new Float32Array(count*stride);
   for(let i=0,j=0;i<count;i++){
     attrs[j++]=normal.getX(i);attrs[j++]=normal.getY(i);attrs[j++]=normal.getZ(i);
     if(uv){attrs[j++]=uv.getX(i);attrs[j++]=uv.getY(i)}
   }
   const weights=uv?[.002,.002,.002,.012,.012]:[.002,.002,.002];
   for(let level=1;level<=2;level++){
     const target=3*Math.max(36,Math.round(ix.length*(level===1?.36:.105)/3));
     const [indices]=simplifier.simplifyWithAttributes(ix,position.array,3,attrs,stride,weights,null,
       target,level===1?.007:.023,['ErrorAbsolute','Prune','Permissive','Sparse']);
     if(indices.length<42||indices.length>=levels[level-1].index.count*.96){
       levels[level]=levels[level-1];continue
     }
     const reduced=new T.BufferGeometry();
     reduced.attributes={...g.attributes};reduced.setIndex(new T.BufferAttribute(indices,1));
     reduced.boundingBox=g.boundingBox;reduced.boundingSphere=g.boundingSphere;
     levels[level]=reduced
   }
   return levels
 }
 const identity=new T.Matrix4();
 // These rigs put motion on named joints. The geometry underneath each
 // joint is already in its local space. Leave procedural cars independent.
 const jointRigs=new Set(['w11','rb20','mp421','r26','r26-27','w17','mac26','w14','sf26','rb22','rb14','rb14d']);
 function exterior(model,key){
   // The imported Ferrari and Red Bull start on the inspection indices.
   model.reflectionDetail?.(true);
   const close=[],batches=[],animated=[],joints=new Map(),paint=new Map();
   model.root.traverse(part=>{
     if(!part.isMesh||!part.visible||!part.geometry.attributes.position||part.userData.independentTransform)return;
     const {geometry:g,material:m,parent}=part;
     if(Array.isArray(m)||m.transparent)return;
     if(!g.boundingSphere)g.computeBoundingSphere();
     part.updateMatrix();
     if(jointRigs.has(key)&&part.matrix.equals(identity)&&!part.children.length){
       part.matrixAutoUpdate=part.matrixWorldAutoUpdate=false;
       part.matrixWorld=parent.matrixWorld
     }
     const r=g.boundingSphere.radius*part.scale.length()/Math.sqrt(3);
     if(!joints.has(parent))joints.set(parent,{metal:[],shadow:[]});
     const joint=joints.get(parent);
     const internal=/^(Rack|Steering|Pedal|Footwell|Ankle|Gloves|Hand|Sleeve|Paddle|Thumb|Index|LCD|DRSButton|DRSPaddle|Rev|Clutch|UNOwheel)/.test(parent.name);
     if(!internal&&!m.alphaTest&&r>.045)joint.shadow.push(part);
     // Opaque parts used to sort by material ID around one shared trim
     // material. Keep that order for coplanar paint and brake lights even
     // though each joint palette now needs its own material instance.
     if(!part.renderOrder&&m.id<trim.id)part.renderOrder=-2;
     part.castShadow=false;
     if(internal||r<.035){close.push(part);return}
     // Painted panels, tyre sidewalls, transparent decals and brake lights
     // retain the actual maps, UVs, animation uniforms and material shaders.
     if(m.isMeshStandardMaterial&&!m.map&&!m.alphaMap&&(!m.vertexColors||m.userData.rb14Palette)&&
        !m.emissive.getHex()&&g.attributes.normal){
       joint.metal.push(part);close.push(part)
     }else{
       const draw={part,levels:roadLevels(g)};
       // Only merge rigid, opaque parts that share the actual material.
       // Keep individual emissive, animated and alpha-tested surfaces.
       if(m.isMeshStandardMaterial&&m.map&&!m.alphaTest&&!m.emissive.getHex()&&
          part.matrixWorld===parent.matrixWorld&&part.receiveShadow&&
          g.index&&g.attributes.accessLight&&g.attributes.position.usage===T.StaticDrawUsage&&
          !g.morphAttributes.position&&!part.customDepthMaterial){
         if(!paint.has(m))paint.set(m,[]);
         paint.get(m).push(draw)
       }else animated.push(draw)
     }
   });
   let cache=draws.get(key);
   if(!cache)draws.set(key,cache={hardware:[],depth:[],paint:new Map()});
   for(const [material,group] of paint){
     if(group.length<3||group.length>paintSlots){animated.push(...group);continue}
     let levels=cache.paint.get(material);
     if(!levels){
       levels=joinLevels(group.map(d=>d.levels));
       cache.paint.set(material,levels)
     }
     const batch=articulatedHardware(levels[0],group.map(d=>d.part.parent),material);
     model.root.add(batch);batches.push(batch);animated.push({part:batch,levels});
     for(const {part} of group)close.push(part)
   }
   const shadowParts=[],hardwareParts=[];
   for(const [node,{metal,shadow}] of joints){
     if(shadow.length)shadowParts.push({node,meshes:shadow});
     if(metal.length)hardwareParts.push({node,meshes:metal})
   }
   for(const depth of [false,true]){
     const source=depth?shadowParts:hardwareParts,saved=depth?cache.depth:cache.hardware;
     const capacity=depth?jointSlots:paintSlots;
     for(let i=0;i<source.length;i+=capacity){
       const parts=source.slice(i,i+capacity),nodes=parts.map(p=>p.node);
       const levels=saved[i/capacity]??=joinLevels(parts.map(p=>depth?[shadowHull(p.meshes)]:roadLevels(hardware(p.meshes))));
       if(!levels)continue;
       if(depth)model.root.add(articulatedShadow(levels[0],nodes));
       else{
         const batch=articulatedHardware(levels[0],nodes);
         model.root.add(batch);batches.push(batch);animated.push({part:batch,levels})
       }
     }
   }
   let compact=0;
   return function detail(low){
     if(compact===low)return;
     compact=low;
     for(const m of close)m.visible=!low;
     for(const m of batches)m.visible=low!==0;
     for(const {part,levels} of animated)part.geometry=levels[low]
   }
 }
 let active=[],target,secondary=false;
 // A road reflection, cube face or mirror can have a very different
 // field of view. Select distant indices only for actual captures. Skip
 // the whole hierarchy outside that lens, then restore all shadow casters
 // before the primary camera. Six metres encloses the full moving rig.
 const frustum=new T.Frustum(),vp=new T.Matrix4(),bounds=new T.Sphere(vec(),6);
 const beforeScene=scene.onBeforeRender;
 scene.onBeforeRender=function(renderer,world,eye,output){
   beforeScene.call(this,renderer,world,eye,output);
   if(!secondary||eye===camera)return;
   frustum.setFromProjectionMatrix(vp.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse));
   for(const item of active)if(item.present){
     const root=item.model.root;
     bounds.center.copy(root.position);
     root.visible=frustum.intersectsSphere(bounds);
     if(root.visible)item.model.detail(2)
   }
 };
 function obtain(key,n){
   const i=carKeys.indexOf(key);
   if(!models.has(key))models.set(key,[]);
   const pool=models.get(key);
   if(!pool[n]){
     const model=key==='f97'?factories[i]():(garage[i]??=factories[i]()).opponent();
     model.detail=exterior(model,key);pool[n]=model
   }
   return pool[n]
 }
 function samples(){
   // These materials are normally absent on the grid. Draw them on the
   // preparation target too, including the unloaded tyres on the pit stand.
   const extras=new T.Group(),seen=new Set();
   function prime(mesh,material=mesh?.material){
     if(!material||seen.has(material))return;
     seen.add(material);
     const sample=new T.Mesh(mesh.geometry,material);
     sample.frustumCulled=false;sample.name=mesh.name;
     extras.add(sample)
   }
   prime(scene.getObjectByName('Fresh rubber'));
   prime(scene.getObjectByName('Orla / avenidas e passeios'));
   function addModel(model){
     model.root.traverse(m=>{
       if(!m.isMesh)return;
       if(m.unloadedRubber)prime(m,m.unloadedRubber);
       if(m.unloadedMetal)prime(m,m.unloadedMetal);
       if(m.parent.name.startsWith('Rev'))prime(m)
     })
   }
   return {group:extras,addModel}
 }
 // In a solo drive there is no race loading panel. Use the first parked
 // frame to prepare the same dormant materials, outside the camera range.
 const parked=new WeakSet();
 function prepareGrid(){
   if(parked.has(car)||car.ready===false)return null;
   parked.add(car);
   // Solo-only cars such as the E20 still encounter the street and tyre
   // materials. Only the fully assembled rigs need vehicle preparation.
   const {group,addModel}=samples();
   if(car.opponent){driverGeometry(car);addModel(car)}
   group.position.y=-20000;
   scene.add(group);
   return group
 }
 // A director cut can make any starter the full cockpit car. Compile those
 // shader and vertex layouts while the race setup still owns the screen.
 // Use the real light rig and both HDR sample counts, with a tiny viewport.
 const warmed=new WeakMap();
 async function prepare(event){
   await (loading??=loadGeometryLibrary());
   const pending=new Map(),counts={};
   function include(model,entry){
     if(warmed.get(model)!==quality)pending.set(model,entry.p)
   }
   for(const entry of event.field){
     const key=entry.model,i=carKeys.indexOf(key),n=counts[key]||0;
     if(event.spectating||entry===event.me)include(garage[i]??=factories[i](),entry);
     if(event.spectating||entry!==event.me){include(obtain(key,n),entry);counts[key]=n+1}
   }
   if(!pending.size)return;
   // Return the current driver's original cast flags before collecting
   // the grid. A race can be started from a paused solo outing.
   driverShadow(false);
   const previous=renderer.getRenderTarget(),view=options.view,position=camera.position.clone();
   const saved=[],hidden=[],level=quality;
   const {group:extras,addModel}=samples();
   const eye=new T.PerspectiveCamera(59,1,.1,40);
   eye.position.set(0,2,7);eye.lookAt(0,.4,0);
   const ms=quality===2&&hdr===T.HalfFloatType?2:0;
   const sample=new T.WebGLRenderTarget(32,32,{type:hdr,samples:ms});
   const flat=ms?new T.WebGLRenderTarget(32,32,{type:hdr}):sample;
   try{
     for(const o of scene.children)if(o.visible&&!o.isLight){
       hidden.push(o);o.visible=false
     }
     scene.add(extras);
     for(const [model] of pending){
       const {root}=model;
       saved.push({root,parent:root.parent,position:root.position.clone(),visible:root.visible});
       root.visible=true;root.position.set(0,0,0);
       if(!root.parent)scene.add(root)
     }
     for(const mode of [0,1,2]){
       options.view=mode;camera.position.set(0,2,mode===2?35:7);
       for(const [model,pose] of pending){
         model.update(0,pose,clock);model.detail?.(mode);
         if(!model.detail&&mode===0){
           driverGeometry(model);
           addModel(model)
         }
       }
       renderer.shadowMap.needsUpdate=mode===0;
       renderer.setRenderTarget(sample);renderer.render(scene,eye);
       if(mode===2&&ms){renderer.setRenderTarget(flat);renderer.render(scene,eye)}
     }
   }finally{
     scene.remove(extras);
     for(const {root,parent,position,visible} of saved){
       if(!parent)scene.remove(root);
       root.position.copy(position);root.visible=visible
     }
     for(const o of hidden)o.visible=true;
     options.view=view;camera.position.copy(position);
     renderer.setRenderTarget(previous);renderer.shadowMap.needsUpdate=true;
     sample.dispose();if(flat!==sample)flat.dispose()
   }
   for(const [model] of pending)warmed.set(model,level)
 }
 // Include the real grid, shadow and reflection targets in the same
 // upload fence as the individual car rigs. Never wait during a lap.
 async function finishLoading(){
   const gl=renderer.getContext();
   const fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
   if(fence){
     gl.flush();
     try{
       while(gl.clientWaitSync(fence,0,0)===gl.TIMEOUT_EXPIRED)
         await new Promise(resolve=>setTimeout(resolve,8))
     }finally{gl.deleteSync(fence)}
   }
 }
 function attach(event){
   detach();
   const counts={};
   for(const entry of event.field){
     if(entry===event.me)continue;
     const key=entry.model,n=counts[key]||0;
     counts[key]=n+1;
     const model=obtain(key,n);model.root.name='GP · '+gpDrivers[entry.driver][0];
     active.push({model,entry});scene.add(model.root)
   }
   // On a cut the outgoing hero must already have an opponent rig.
   if(event.spectating)obtain(event.me.model,counts[event.me.model]||0);
   if(!target){
     const map=tex(256,512,(g,w,h)=>{
       g.fillStyle='#22e6bd32';g.fillRect(0,0,w,h);
       g.strokeStyle='#68ffe0';g.lineWidth=10;
       g.strokeRect(6,6,w-12,h-12);
       g.fillStyle='#78ffde';
       for(let y of [42,86,402,446]){
         g.beginPath();g.moveTo(78,y+24);g.lineTo(128,y);g.lineTo(178,y+24);
         g.lineTo(178,y+38);g.lineTo(128,y+14);g.lineTo(78,y+38);g.fill()
       }
     });
     target=new THREE.Mesh(new THREE.PlaneGeometry(2.62,6.58),
       new THREE.MeshBasicMaterial({map,transparent:true,depthWrite:false,polygonOffset:true,
         polygonOffsetFactor:-3,polygonOffsetUnits:-4,toneMapped:false}));
     target.name='GP · grid guide';target.rotation.x=-Math.PI/2
   }
   target.position.set(event.me.slot.d,.026,-event.me.slot.s);scene.add(target)
 }
 function detach(){
   secondary=false;
   for(const {model} of active)scene.remove(model.root);
   active=[];if(target)scene.remove(target)
 }
 function primary(){
   secondary=false;
   for(const item of active)if(item.present){
     item.model.root.visible=true;
     item.model.detail(item.low)
   }
 }
 function update(dt){
   secondary=true;
   const {me,phase}=grandPrix;
   target.visible=!grandPrix.spectating&&phase==='formation'&&!me.parked&&me.s>trackLength-212;
   const zoom=canvas.height*camera.projectionMatrix.elements[5]*.5;
   for(const item of active){
     const {model,entry}=item;
     const p=entry.p,root=model.root;
     root.visible=item.present=Math.abs(relative(state.s-p.s))<445&&(!entry.finish||grandPrix.time-entry.finish<4);
     if(!root.visible)continue;
     root.position.set(p.x,p.y,p.z);
     root.rotation.set(p.slope,-p.yaw,p.bank,'YXZ');
     const pixels=zoom/Math.max(.1,camera.position.distanceTo(root.position));
     item.low=pixels>(item.low===0?109:125)?0:pixels>(item.low===2?47:40)?1:2;
     // Use the same hysteresis for the animated cockpit and its meshes.
     // A zoom or director cut needs the current pose on the first close frame.
     model.update(dt,p,clock,item.low===0);
   }
 }
 return {prepare,finishLoading,prepareGrid,attach,detach,update,primary,driverShadow}
})();
