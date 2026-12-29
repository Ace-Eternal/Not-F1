// The equirectangular maps arrive as log-encoded linear RGB. Decode before
// filtering the radiance, including on the LDR hardware fallback.
function unpackLight(bitmap){
 const T=THREE,img=bitmap.image,w=img.width,h=img.height;
 const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});
 ctx.translate(0,h);ctx.scale(1,-1);ctx.drawImage(img,0,0);
 const pixels=ctx.getImageData(0,0,w,h).data;
 const half=hdr===T.HalfFloatType,lut=Array.from({length:256},(_,i)=>{
    const linear=(289**(i/255)-1)/18;
    return half?T.DataUtils.toHalfFloat(linear):Math.round(255*linear/(1+linear*.74));
 });
 const data=half?new Uint16Array(pixels.length):new Uint8Array(pixels.length),one=half?15360:255;
 for(let i=0;i<pixels.length;i+=4){
    data[i]=lut[pixels[i]];data[i+1]=lut[pixels[i+1]];data[i+2]=lut[pixels[i+2]];data[i+3]=one
 }
 const tex=new T.DataTexture(data,w,h,T.RGBAFormat,hdr);
 tex.colorSpace=T.LinearSRGBColorSpace;tex.mapping=T.EquirectangularReflectionMapping;
 tex.minFilter=tex.magFilter=T.LinearFilter;tex.wrapS=T.RepeatWrapping;
 tex.needsUpdate=true;tex.name=bitmap.name;bitmap.dispose();
 canvas.width=canvas.height=1;
 return tex;
}
function exhibitionLight(){
 const T=THREE;
 const sky=unpackLight(maps.sky),probe=unpackLight(maps.probe);
 maps.sky=null;maps.probe=null;
 scene.background=sky;scene.backgroundIntensity=hdr===T.HalfFloatType?1.04:1.65;
 const pmrem=new T.PMREMGenerator(renderer);
 const env=pmrem.fromEquirectangular(probe);pmrem.dispose();probe.dispose();
 scene.environment=env.texture;scene.environmentIntensity=hdr===T.HalfFloatType?.94:1.29;
 scene.fog=new T.FogExp2(0xb6c3ce,.00272);
 camera.far=4600;camera.updateProjectionMatrix();
 renderer.toneMappingExposure=1.04;
 sun.color.set(0xfff3e3);sun.intensity=4.98;
 for(const l of scene.children)if(l.isHemisphereLight){
   l.color.set(0xd1e4ff);l.groundColor.set(0x9c906f);l.intensity=.38
 }
}
// The atlas is evaluated in the metric survey frame, never in camera UVs.
// A second shadow remains dynamic at full precision for the race car.
const krIrradiance=`
 vec3 krAreaLight(vec2 xy) {
   vec2 uv=(xy+vec2(68.,70.))*(1./256.);
   vec2 e=min(uv,1.-uv);
   vec3 a=min(vec3(1.),texture2D(krSunSky,uv).rgb*(255./252.));
   return mix(vec3(.43,.43,.89),a,smoothstep(.006,.052,min(e.x,e.y)));
 }
`;
function useTrackLight(mat,mode){
 const first=mat.onBeforeCompile,cache=mat.customProgramCacheKey();
 mat.customProgramCacheKey=()=>cache+' / survey light '+mode;
 mat.onBeforeCompile=function(shader,...params){
   first.call(this,shader,...params);
   if(!shader.fragmentShader.includes('#include <lights_fragment_begin>'))return;
   shader.uniforms.krSunSky={value:maps.sunlight};
   let at='vec2(krWorld.x,-krWorld.z)';
   if(mode==='body'){
     if(karMirror)karMirror.extend(shader);
     shader.fragmentShader='uniform vec4 krRoadPlane;\n'+shader.fragmentShader;
     shader.uniforms.krRoadPlane=krSlope;
     // Continue the same sunlight ray from chassis height to the tangent
     // plane at the car. Bodywork enters the shadow before the tyre patches.
     at='vec2(krWorld.x,-krWorld.z)-vec2(-.265,-.963)*clamp(dot(krRoadPlane,vec4(krWorld,1.))/max(.23,dot(krRoadPlane.xyz,vec3(-.265,.642,.963))),0.,2.75)';
   }
   if(mode==='steel')at='vec2(krWorld.x,-krWorld.z)+vec2(.234,.852)';
   const world=mode==='road' ?'':'vec3 krWorld=cameraPosition-(vViewPosition*mat3(viewMatrix));';
   if(mode==='road')at='krLocal';
   const direct=THREE.ShaderChunk.lights_fragment_begin.replace(
     'getDirectionalLightInfo( directionalLight, directLight );',
     'getDirectionalLightInfo( directionalLight, directLight );\n directLight.color *= krArea.r;');
   shader.fragmentShader='uniform sampler2D krSunSky;\n'+krIrradiance+shader.fragmentShader
     .replace('#include <lights_fragment_begin>',world+'\nvec3 krArea=krAreaLight('+at+');\n'+direct)
     .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
       vec3 krBounce=mix(vec3(.42,.51,.585),vec3(1.),krArea.g);
       reflectedLight.indirectDiffuse*=krBounce*mix(.57,1.,krArea.b);
       reflectedLight.indirectSpecular*=mix(krBounce,vec3(1.),.55);
     `);
 };
}
const krSlope={value:new THREE.Vector4(0,1,0,0)};
function updateTangent(root){
 const m=root.matrixWorld.elements;
 krSlope.value.set(m[4],m[5],m[6],-m[4]*m[12]-m[5]*m[13]-m[6]*m[14]);
}
let karMirror;
function useBodyLight(root){
 if(!car.reflect)karMirror=makeSectorMirror(root);
 const seen=new Set();
 root.traverse(o=>{
   if(!o.isMesh)return;
   for(const mat of Array.isArray(o.material)?o.material:[o.material]){
     if(!mat?.isMeshStandardMaterial||seen.has(mat))continue;
     seen.add(mat);useTrackLight(mat,'body');
   }
 });
}
// end station, camera station, lateral offset, eye height and half frame height
karBroadcast.seats=[
 [71,83,-5.2,4.91,2.71],[135,151,-5.95,4.22,2.73],[183,195,-5.3,2.78,2.87],
 [213,227,-5.6,1.52,2.82],[239,259,-6.8,1.53,2.75],[260,230,-7.1,1.71,2.99],
 [286,306,-8.9,1.55,2.69],[313,265,7.38,2.45,3.61],[337,354,-5.8,1.88,3.21],
 [388,340,-4.6,2.3,4.1],[443,457,-2.4,2.35,3.83],[Infinity,496,6.77,3.6,4.48]
];
function karBroadcast(st,eye,current){
 const index=karBroadcast.seats.findIndex(e=>st<e[0]);
 if(index!==current){
   const [,s,d,z]=karBroadcast.seats[index],p=sample(s);
   eye.set(p.x+p.rx*d,roadY(s,d)+z,p.z+p.rz*d)
 }
 return index;
}
