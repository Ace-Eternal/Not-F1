// Glossy bodywork sees the near environment on the correct side of the
// circuit, even when the infield and the upper tarmac swap places.
function makeSectorMirror(root){
 const T=THREE;
 const target=new T.WebGLCubeRenderTarget(256,{type:hdr,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 target.texture.name='Karussell • carriage height radiance';
 const probe=new T.CubeCamera(.08,760,target);
 const light={value:target.texture},enable={value:0},last=vec(1e5,1e5,1e5);
 let next=0;
 function extend(shader){
   const chunk=T.ShaderChunk.envmap_physical_pars_fragment;
   const find='vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );';
   if(!chunk.includes(find))throw Error('无法识别车漆环境反射程序');
   shader.uniforms.krMirror=light;shader.uniforms.krMirrorWeight=enable;
   shader.fragmentShader='uniform samplerCube krMirror;uniform float krMirrorWeight;\n'+
     shader.fragmentShader.replace('#include <envmap_physical_pars_fragment>',chunk.replace(find,find+`
         float polished=krMirrorWeight*(1.-smoothstep(.18,.53,roughness));
         if(polished>.001){
             vec3 nearby=textureLod(krMirror,reflectVec,clamp(2.+3.45*log2(1.+roughness*4.6)-1.5,0.,5.5)).rgb;
             envMapColor.rgb=mix(envMapColor.rgb,nearby,polished*.87);
         }`));
 }
 function update(force){
   enable.value=quality===2?1:0;
   if(!enable.value)return;
   probe.position.set(0,.81,.08).applyMatrix4(root.matrixWorld);
   const all=force||probe.position.distanceToSquared(last)>121;
   if(!all&&probe.position.distanceToSquared(last)<.0001)return;
   const old=renderer.getRenderTarget(),face=renderer.getActiveCubeFace(),level=renderer.getActiveMipmapLevel();
   const shadows=renderer.shadowMap.needsUpdate,visible=root.visible;
   root.visible=false;renderer.shadowMap.needsUpdate=false;
   try{
     if(all){
       probe.update(renderer,scene);next=0
     }else{
       // Four sides on a frequent cadence, sky and track less often.
       const side=[0,4,1,5,3,0,4,1,5,2][next++%10];
       probe.updateMatrixWorld();
       renderer.setRenderTarget(target,side);renderer.render(scene,probe.children[side]);
     }
     last.copy(probe.position);
   }finally{
     root.visible=visible;renderer.shadowMap.needsUpdate=shadows;
     renderer.setRenderTarget(old,face,level)
   }
 }
 return {extend,update}
}
