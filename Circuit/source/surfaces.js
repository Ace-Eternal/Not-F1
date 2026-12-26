// Decode the local material bundle before the light probes are captured. The
// normal, roughness, and log-radiance images must never pass through sRGB.
const scans=await (async()=>{
 const source=document.getElementById('vd-materials'),bundle=JSON.parse(source.textContent),textures={};
 source.textContent='';
 const loader=new THREE.TextureLoader(),anisotropy=renderer.capabilities.getMaxAnisotropy();
 await Promise.all(Object.entries(bundle).map(async([id,src])=>{
   const map=await loader.loadAsync(src);
   map.name='Vale Dourado / '+id;
   if(id.startsWith('Gauntlet'))map.flipY=false;
   if(!/(N|NR)$/.test(id)&&id!=='horizon')map.colorSpace=THREE.SRGBColorSpace;
   map.wrapS=THREE.RepeatWrapping;
   map.wrapT=id==='horizon'?THREE.ClampToEdgeWrapping:THREE.RepeatWrapping;
   map.anisotropy=Math.min(anisotropy,id.startsWith('asphalt')?8:id==='horizon'?1:4);
   textures[id]=map;
 }));
 return textures
})();
function scanUniforms(shader,...names){
 for(const id of names) shader.uniforms[id+'Tex']={value:scans[id]}
}
const panoramaGLSL=`
 uniform sampler2D horizonTex;
 uniform vec3 solar;
 vec3 dome(vec3 d){
   float arc=atan(d.x,-d.z)-atan(solar.x,-solar.z);
   float elevation=asin(clamp(d.y,0.,1.));
   float latitude=elevation-((asin(solar.y)-.174874)*smoothstep(0.,asin(solar.y),elevation))*(1.-smoothstep(.51,1.571,elevation));
   vec2 coord=vec2(.59667969+arc*.15915494,latitude*.63661977);
   vec3 light=exp2(10.*texture2D(horizonTex,coord).rgb-6.);
   float azimuth=max(dot(d,solar),0.);
   vec3 haze=vec3(.582,.753,.939)+vec3(1.,.695,.384)*pow(azimuth,9.)*.445;
   float exposure=dot(light,vec3(.2126,.7152,.0722));
   vec3 clouds=light*vec3(.584,.653,.777)/(1.+.127*exposure);
   vec3 c=mix(haze,clouds,smoothstep(.0,.156,d.y));
   float glow=pow(azimuth,370.);
   c+=vec3(1.,.695,.338)*(.143*pow(azimuth,12.)+.84*glow+23.*smoothstep(.999948,.999984,azimuth));
   return c;
 }`;
// Ground contact is stable even when a tree moves between foliage detail levels.
// The two footprints distinguish the contact of a trunk and the canopy above it.
const bedMap=new THREE.DataTexture(new Uint8Array(3072*3072*2),3072,3072,THREE.RGFormat);
function bedShadow(trees,rocks,understory){
 const pixels=bedMap.image.data,stride=3072,scale=1.5;
 pixels.fill(255);
 function spot(x,z,r,amount,cover=false){
   const X=(x+544)*scale,Y=(z+805)*scale,d=r*scale;
   const x1=Math.max(0,Math.floor(X-d-.5)),x2=Math.min(stride-1,Math.ceil(X+d));
   for(let y=Math.max(0,Math.floor(Y-d-.5));y<=Math.min(stride-1,Y+d);y++){
     const row=(y+.5-Y)**2;
     for(let i=x1;i<=x2;i++){
       let f=Math.max(0,1-((i+.5-X)**2+row)/(d*d));
       const k=(y*stride+i)*2;
       pixels[k]=Math.max(44,Math.round(pixels[k]*(1-amount*f*f)));
       if(cover)pixels[k+1]=Math.round(pixels[k+1]*(1-.774*f));
     }
   }
 }
 for(let t of trees){
   const h=t.m.elements[5];
   spot(t.x,t.z,Math.max(.9,.13*h),.65);
   spot(t.x,t.z,h*(t.id===4?.256:.544),.339,true);
 }
 for(const p of understory){
   const width=Math.hypot(...p.m.elements.slice(0,3));
   spot(p.x,p.z,Math.max(.62,width*(p.id===8?.964:.53)),p.id===8?.74:.42)
 }
 for(let t of rocks)spot(t.x,t.z,1.76*Math.hypot(...t.m.elements.slice(0,3)),.667);
 // Extended contact penumbrae for buildings outside the car's shadow map.
 for(const {x,z,w,d} of waterfrontPlots){
   const size=Math.max(w,d),reach=size*.36+2.4;
   spot(x+size*.31,z+size*.77,size*1.463,.468);
   for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++)
      spot(x+w*j*.391,z+d*k*.393,reach,.443);
 }
 for(let a of rescuePads)spot(a.x,a.z,8.5,.43);
 for(let a of benches)for(let i=-a.width;i<a.width;i+=4)
   spot(a.x+i*a.p.tx,a.z+i*a.p.tz,a.d+.87,.297);
 for(let i=0;i<trackLength;i+=1.08){
   const p=sample(i);
   for(let side of [-1,1]){
     const d=(limit(i,side)+.13)*side;
     spot(p.x+d*p.rx,p.z+d*p.rz,1.46,.48);
   }
 }
 // Keep mips outside the surveyed garden neutral at the texture boundary.
 for(let j=0;j<stride;j++){
   for(let i=0;i<24;i++){
     for(const k of [j*stride+i,j*stride+stride-1-i,i*stride+j,(stride-i-1)*stride+j])
       for(let j=2*k;j<=2*k+1;j++)pixels[j]=Math.round(mix(255,pixels[j],smooth(4,23,i)));
   }
 }
 bedMap.minFilter=THREE.LinearMipmapLinearFilter;bedMap.magFilter=THREE.LinearFilter;
 bedMap.generateMipmaps=true;bedMap.needsUpdate=true;
}
function terrainFinish(){
 const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.954});
 m.name='Field / stone, fern, meadow and dry shoulder';
 m.onBeforeCompile=sh=>{
  sh.uniforms.rndMap={value:grainAtlas};sh.uniforms.soilShade={value:bedMap};
  scanUniforms(sh,'turf','turfN','meadow','litter','shale','cliff','cliffN','humus','humusN');
  sh.vertexShader='varying vec3 soilPos,soilNormal;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n soilPos=position;soilNormal=normal;');
  sh.fragmentShader=noiseGLSL+`
  varying vec3 soilPos,soilNormal;
  uniform sampler2D soilShade,turfTex,turfNTex,meadowTex,litterTex,shaleTex,cliffTex,cliffNTex,humusTex,humusNTex;
  `+sh.fragmentShader.replace('#include <color_fragment>',`
   // Mix at three physical scales. Slowly twisting the two low-frequency
   // samples breaks up repeated field boundaries in the long shots.
   vec2 p=soilPos.xz;
   float sparse=valNoise(p*.045);
   float light=valNoise(p*.128+47.);
   float altitude=soilPos.y;
   vec2 tile=p*.039+vec2(sparse,light)*.042;
   vec3 meadow=texture2D(meadowTex,tile).rgb*vec3(.704,1.028,1.27);
   vec3 moss=texture2D(shaleTex,mat2(.747,.665,-.665,.747)*tile*1.364).rgb*vec3(.99,1.32,1.56);
   vec3 litter=texture2D(litterTex,p*.235).rgb;
   vec3 turf=texture2D(turfTex,p*.448).rgb*vec3(1.01,2.48,2.37);
   float slope=1.-clamp(soilNormal.y,.0,1.);
   // Sample both cut faces in vertical planes. Projecting a single texture
   // over the slope would stretch its strata along the length of the road.
   float beds=soilPos.y*.149+dot(p,vec2(-.026,.034))+.068*light;
   vec2 uvX=vec2(.143*p.y,beds),uvZ=vec2(-.143*p.x,beds);
   float blend=soilNormal.x*soilNormal.x/(dot(soilNormal.xz,soilNormal.xz)+.0001);
   vec3 rocks=mix(texture2D(cliffTex,uvZ).rgb,texture2D(cliffTex,uvX).rgb,blend);
   float stone=smoothstep(.046,.339,slope+.124*(sparse-.45)+.059*(light-.41));
   rocks*=mix(vec3(.65,.66,.604),vec3(1.09,.972,.90),smoothstep(.15,.86,sparse));
   vec3 field=mix(moss,meadow,smoothstep(.17,.84,sparse*.81+.19*light));
   field=mix(field,litter,.75*smoothstep(.58,.843,light*.66+.34*sparse));
   float near=1.-smoothstep(9.,78.,distance(soilPos,cameraPosition));
   float mulch=valNoise(p*.592+11.)-.5;
   float pasture=valNoise(p*.019+26.5);
   float cut=sin((p.x*.52+p.y*.853)*1.216+2.46*pasture);
   float mow=(1.-smoothstep(.028,.115,slope))*(1.-smoothstep(25.,90.,abs(altitude)));
   field=mix(field,turf,near*.472);
   // Soil moisture varies across the valley, and grass is cut in alternate
   // passes only on accessible slopes and the inside of the guard rails.
   field*=mix(vec3(.76,.893,.83),vec3(1.227,1.019,.773),smoothstep(.27,.71,pasture+.173*mulch));
   field*=1.+.182*mulch+.052*cut*mow;
   field*=clamp(vec3(.778)+vColor*2.4,vec3(.73),vec3(1.28))*(.776+light*.374);
   field=mix(field,litter*.83,1.-smoothstep(-7.,-3.,altitude));
   vec2 shelter=texture2D(soilShade,(p+vec2(544.,805.))*(1.5/3072.)).rg;
   float ao=shelter.x;
   field=mix(field,litter*vec3(.716,.81,.763),.53*(1.-smoothstep(.24,.92,ao)));
   // The second channel records cover from the tree rows only. Damp organic
   // matter gathers under trees, independent of the shadows under buildings.
   vec2 fallUV=mat2(.892,.452,-.452,.892)*p*.394+.027*vec2(mulch,light);
   float duff=smoothstep(.389,.979,1.-shelter.y+mulch*.41+.161*(light-.4));
   vec3 mulchColour=texture2D(humusTex,fallUV).rgb*vec3(.839,.932,.906);
   field=mix(field,mulchColour,duff*(.45+.424*near));
   diffuseColor.rgb=mix(field,rocks*vec3(.83,.839,.854),stone)*mix(.151,1.,ao);
  `).replace('#include <normal_fragment_maps>',`
   vec2 rut=texture2D(turfNTex,p*.448).rg-.5;
   vec2 faceX=texture2D(cliffNTex,uvX).rg-.5,faceZ=texture2D(cliffNTex,uvZ).rg-.5;
   vec3 facets=mix(vec3(-faceZ.x,faceZ.y,0.),vec3(0.,faceX.y,faceX.x),blend);
   vec2 fallen=mat2(.892,-.452,.452,.892)*(texture2D(humusNTex,fallUV).rg-.5);
   vec2 closeTexture=mix(rut*.88,fallen*1.16,duff);
   vec3 detail=mix(vec3(closeTexture.x,0.,-closeTexture.y)*near,facets*(.86+.33*near),stone);
   normal=normalize(normal+mat3(viewMatrix)*detail);
  `);
 };
 return m
}
