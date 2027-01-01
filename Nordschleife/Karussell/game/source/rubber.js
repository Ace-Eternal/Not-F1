// Match the packed Blender finish on the four SF-26 contact materials.
// Leave other cars, the existing tyre flex and its shadow caster untouched.
function useSF26Finish(root){
 if(model!=='sf26'||root?.name!=='SF-26 • 44'||!maps.tyre)return;
 const seen=new Set(),texture=maps.tyre;
 root.traverse(o=>{
   const mat=o.material;
   if(!o.isMesh||!mat?.isMeshStandardMaterial||!o.unloadedRubber||seen.has(mat))return;
   const belt=mat.name==='Slick';
   if(!belt&&mat.name!=='Sidewall')return;
   seen.add(mat);
   const previous=mat.onBeforeCompile,key=mat.customProgramCacheKey();
   if(key.includes('/ SF26 hot rubber'))return;
   mat.customProgramCacheKey=()=>key+' / SF26 hot rubber '+mat.name+' '+Number(texture.flipY);
   mat.onBeforeCompile=function(shader,...args){
     previous.call(this,shader,...args);
     // The native contact program supplies arcLength and trackWet. Preserve
     // both when the next callback adds the sun and reflection uniforms.
     if(!shader.uniforms.arcLength||!shader.uniforms.trackWet)return;
     shader.uniforms.krTyre={value:texture};
     const uv=belt?`
        vec2 krWearUv=vec2(vMapUv.x,1.-vMapUv.y);
        float krWearBand=1.;
     `:`
        vec2 krWall=vec2(vMapUv.x-.5,.5-vMapUv.y);
        float krWallR=length(krWall);
        vec2 krWearUv=vec2(.5+.159154943*atan(krWall.y,krWall.x),3.*krWallR-.54);
        float krWearBand=smoothstep(.448,.482,krWallR);
     `;
     const finish=`
        ${uv}
        ${texture.flipY?'':'krWearUv.y=1.-krWearUv.y;'}
        // Differentiate wrapped angles across the sidewall seam. Sample
        // through the same angular exposure as the existing printed labels.
        vec2 krDx=dFdx(krWearUv),krDy=dFdy(krWearUv);
        krDx.x-=floor(krDx.x+.5);krDy.x-=floor(krDy.x+.5);
        vec3 krWear=textureGrad(krTyre,krWearUv,krDx,krDy).rgb;
        if(arcLength>.012){
           float krSweep=arcLength*.159154943;
           vec2 krU=vec2(max(length(vec2(krDx.x,krDy.x)),krSweep*.2),0.);
           vec2 krV=vec2(0.,max(length(vec2(krDx.y,krDy.y)),.00025));
           vec3 krBlur=vec3(0.);
           for(int j=0;j<5;j++){
              vec2 krOffsetUv=vec2(krSweep*(float(j)-2.)*.2,0.);
              krBlur+=textureGrad(krTyre,krWearUv+krOffsetUv,krU,krV).rgb;
           }
           krWear=mix(krWear,krBlur*.2,smoothstep(.012,.089,arcLength));
        }
        diffuseColor.rgb*=mix(1.,krWear.b*${belt?'2.48':'1.32'},krWearBand*${belt?'.94':'.72'});
        ${belt?'':'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.081,.065,.043),.0275);'}
        roughnessFactor=mix(roughnessFactor,max(.163,krWear.g-trackWet*${belt?'.189':'.057'}),
                            krWearBand*${belt?'.80':'.81'});
        float krRelief=krWear.r*krWearBand*${belt?'.001955':'.001482'};
     `;
     // Surface-gradient bump mapping keeps the normal map and the deformed
     // contact patch. Limit the slope near silhouettes and during rotation.
     const bump=`
        vec3 krSx=dFdx(-vViewPosition),krSy=dFdy(-vViewPosition);
        vec3 krTx=cross(krSy,normal),krTy=cross(normal,krSx);
        float krDet=dot(krSx,krTx);
        vec3 krSlopeN=(dFdx(krRelief)*krTx+dFdy(krRelief)*krTy)
                       *sign(krDet)/max(1e-12,abs(krDet));
        normal=normalize(normal-krSlopeN*(1.-.92*smoothstep(.03,.54,arcLength))
                         *min(1.,.52/max(.0001,length(krSlopeN))));
     `;
     shader.fragmentShader='uniform sampler2D krTyre;\n'+shader.fragmentShader
       .replace('#include <metalnessmap_fragment>',finish+'\n#include <metalnessmap_fragment>')
       .replace('#include <clearcoat_normal_fragment_begin>',bump+'\n#include <clearcoat_normal_fragment_begin>');
   };
   mat.needsUpdate=true;
 });
}
