// Orthographic sun cascades. The stationary map contains the whole course,
// including trees that are normally streamed out of the driving camera.
// The small, moving map retains the car, flexing flags and individual posts.
function circuitSunlight(){
 // r180 builds the colour list before calling shadowMap.render. The
 // depth pass tests the same camera layers. Select the sun-only geometry
 // just for this traversal so it never submits empty colour draws.
 const shadows=renderer.shadowMap,renderDepth=shadows.render;
 shadows.render=function(lights,world,eye){
   if(world!==scene||!this.needsUpdate)return renderDepth.call(this,lights,world,eye);
   const mask=eye.layers.mask;
   eye.layers.enable(6);
   try{return renderDepth.call(this,lights,world,eye)}
   finally{eye.layers.mask=mask}
 };
 const T=THREE,shaders=T.ShaderChunk;
 const lighting=shaders.lights_fragment_begin;
 const call=lighting.split('\n').find(a=>a.includes('getShadow( directionalShadowMap[ i ]'));
 const begin=lighting.indexOf('directionalLight = directionalLights[ i ]');
 const direct=lighting.indexOf('RE_Direct(',begin),end=lighting.indexOf(';',direct)+1;
 if(!call||begin<0||direct<0||!end||renderer.capabilities.maxTextures<14)return null;
 const far=new T.DirectionalLight(0xffffff,0);
 far.name='Static depth / valley';
 far.castShadow=true;
 far.target.position.set(350,17,-16);
 far.position.copy(far.target.position).addScaledVector(sunDir,1010);
 Object.assign(far.shadow.camera,{left:-535,right:535,top:234,bottom:-234,near:1,far:2060});
 const low=renderer.capabilities.maxTextureSize<4096||Math.min(innerWidth,innerHeight)<550;
 far.shadow.mapSize.set(low?2048:4096,low?896:1792);
 far.shadow.camera.updateProjectionMatrix();
 far.shadow.normalBias=low?.26:.117;
 far.shadow.bias=low?-.00081:-.00041;
 far.shadow.intensity=.92;
 far.shadow.autoUpdate=false;far.shadow.needsUpdate=true;
 scene.add(far,far.target);
 // Read the depth attachment directly. The hardware compares all four
 // neighbouring depths before interpolation. Two paired taps per axis
 // reproduce the weights [1-f, 1, 1, f] of Three's soft PCF filter.
 const depthMaps=[sun,far].map(({shadow})=>{
   const {x:w,y:h}=shadow.mapSize;
   const z=new T.DepthTexture(w,h,T.UnsignedIntType);
   z.minFilter=z.magFilter=T.LinearFilter;
   z.compareFunction=T.LessEqualCompare;
   shadow.map=new T.WebGLRenderTarget(w,h,{depthTexture:z,format:T.RedFormat});
   return z
 });
 // r180 clones the array of samplers, retaining both live attachments.
 for(const lib of Object.values(T.ShaderLib)){
   if(lib.uniforms.directionalShadowMap)lib.uniforms.circuitDepth={value:depthMaps}
 }
 // The second directional light is a depth projector with zero radiance.
 // Three supplies both light-space coordinates, including the normal bias.
 // Sample both maps for the sun, then omit the second BRDF evaluation.
 // The studio uses a different lighting rig and retains every emitter.
 shaders.shadowmap_pars_fragment+='\n'+`
 #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS == 2 && NUM_DIR_LIGHTS == 2
 uniform highp sampler2DShadow circuitDepth[2];
 float filterSun(highp sampler2DShadow mapZ,DirectionalLightShadow s,vec4 coord){
   vec3 q=coord.xyz/coord.w;
   q.z+=s.shadowBias;
   if(any(lessThan(q.xy,vec2(0.)))||any(greaterThan(q,vec3(1.))))return 1.;
   vec2 f=fract(q.xy*s.shadowMapSize+.5);
   vec2 a=2.-f,b=1.+f;
   vec2 lo=q.xy+(1./a-1.-f)/s.shadowMapSize;
   vec2 hi=q.xy+(1.+f/b-f)/s.shadowMapSize;
   float value=texture(mapZ,vec3(lo,q.z))*(a.x*a.y)
              +texture(mapZ,vec3(hi.x,lo.y,q.z))*(b.x*a.y)
              +texture(mapZ,vec3(lo.x,hi.y,q.z))*(a.x*b.y)
              +texture(mapZ,vec3(hi,q.z))*(b.x*b.y);
   return mix(1.,value*(1./9.),s.shadowIntensity);
 }
 float circuitShade(){
   vec4 localSun=vDirectionalShadowCoord[0], terrainSun=vDirectionalShadowCoord[1];
   vec2 edge=abs(localSun.xy-.5);
   float fade=smoothstep(.32,.487,max(edge.x,edge.y));
   float nearLight=1.,farLight=1.;
   if(fade<1.){
     nearLight=filterSun(circuitDepth[0],directionalLightShadows[0],localSun);
   }
   if(fade>0.){
     farLight=filterSun(circuitDepth[1],directionalLightShadows[1],terrainSun);
   }
   return mix(nearLight,farLight,fade);
 }
 #endif`;
 const loop=lighting.slice(begin,end);
 const irradiance=loop.replace(call,`
 #if NUM_DIR_LIGHT_SHADOWS == 2 && NUM_DIR_LIGHTS == 2
   if(directLight.visible && receiveShadow)directLight.color*=circuitShade();
 #else
 ${call}
 #endif`);
 shaders.lights_fragment_begin=lighting.replace(loop,`
 #if NUM_DIR_LIGHT_SHADOWS != 2 || NUM_DIR_LIGHTS != 2 || UNROLLED_LOOP_INDEX == 0
 ${irradiance}
 #endif
 `);
 const {middle,woods,buffers,rocks,boulders}=nature.layout();
 const added=[],off=[],on=[],ground=[],occluders=new Map();
 // The valley pass contains every specimen. Do not bind per-camera attributes
 // (a few hundred entries) when drawing several thousand shadow instances.
 function depthOnly(source){
   if(!occluders.has(source)){
     const material=new T.MeshBasicMaterial({
       map:source.alphaTest?source.map:null,alphaTest:source.alphaTest,
       side:T.DoubleSide,shadowSide:T.DoubleSide,colorWrite:false,depthWrite:false
     });
     occluders.set(source,material)
   }
   return occluders.get(source)
 }
 function castAll(model,list){
   if(!list.length)return;
   const source=model.material;
   const coat=Array.isArray(source)?source.map(depthOnly):depthOnly(source);
   const trees=new T.InstancedMesh(model.geometry,coat,list.length);
   trees.name='Sun occluders';trees.castShadow=true;
   list.forEach((p,i)=>trees.setMatrixAt(i,p.m));
   scene.add(trees);added.push(trees)
 }
 scene.traverse(o=>{
   if(!o.visible&&(o.isGroup||o.castShadow)){o.visible=true;off.push(o)}
 });
 for(const o of [car.root,...buffers]){
   if(o.visible){o.visible=false;on.push(o)}
 }
 for(const m of terrainGroup.children)if(m.isMesh&&!m.castShadow){
   m.castShadow=true;ground.push([m,m.material.shadowSide]);m.material.shadowSide=T.DoubleSide
 }
 middle.forEach((m,j)=>castAll(m,woods.filter(p=>p.model===j)));
 castAll(boulders,rocks);
 const initial=renderer.getRenderTarget();
 const pixel=new T.WebGLRenderTarget(1,1),below=new T.PerspectiveCamera(20,1,.1,1);
 below.position.set(0,-500,0);below.rotation.x=-Math.PI/2;
 renderer.setRenderTarget(pixel);
 renderer.shadowMap.needsUpdate=true;
 renderer.render(scene,below);
 renderer.setRenderTarget(initial);pixel.dispose();
 for(const m of added){scene.remove(m);m.dispose()}
 for(const m of occluders.values())m.dispose();
 for(const m of off)m.visible=false;
 for(const m of on)m.visible=true;
 for(const [m,side] of ground){m.castShadow=false;m.material.shadowSide=side}
 renderer.shadowMap.needsUpdate=true;
 return far
}
