// 1996uno SF-26 · 44 | Dave Love SketchFab / CC BY 4.0 • see SF26/CREDITS.md
const sf26Contact={x:.763569,z:2.010998,r:.35792,width:.40644,front:{x:.800125,z:-1.521979,r:.35792,width:.33756}};
const sf26Wheelbase=sf26Contact.z-sf26Contact.front.z;
const sf26Link=/^#sf26(?:-(inspect|cockpit|pit|wing|tyre|driver|tail|controls|studio))?$/.exec(location.hash);
const sf26Active=()=>carKeys[selection]==='sf26';
let sf26Asset,sf26Loading;
const sf26Track={value:1};
async function prepareSF26(){
 if(sf26Asset)return sf26Asset;
 if(sf26Loading)return sf26Loading;
 const request=(async()=>{
   const id='ferrari_sf26_44';
   const packed=await getGLB(id);
   const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const size=new DataView(raw).getUint32(0,true),base=(size+7)&~3;
   const data=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,size)));
   if(!data.arms.poses[0].every(row=>row.length===data.arms.bones.length*12))throw Error("Incomplete SF-26 forearm pose data");
   const T=THREE,loader=new T.TextureLoader();
   const textures=await Promise.all(data.maps.map(async([offset,len])=>{
      const url=URL.createObjectURL(new Blob([new Uint8Array(raw,base+offset,len)],{type:'image/webp'}));
      try{
        const map=await loader.loadAsync(url);
        map.flipY=false;map.anisotropy=Math.min(16,renderer.capabilities.getMaxAnisotropy());
        map.wrapS=map.wrapT=T.RepeatWrapping;
        return map
      }finally{URL.revokeObjectURL(url)}
   }));
   const texture=r=>textures[data.images[r.index]];
   const materials=data.materials.map(m=>{
      const p=m.pbrMetallicRoughness,clear=m.extensions?.KHR_materials_clearcoat;
      const opt={side:T.DoubleSide,color:new T.Color().fromArray(p.baseColorFactor||[1,1,1]),
          roughness:p.roughnessFactor??1,metalness:p.metallicFactor??1};
      if(p.baseColorTexture){
        opt.map=texture(p.baseColorTexture);opt.map.colorSpace=T.SRGBColorSpace
      }
      if(p.metallicRoughnessTexture)opt.metalnessMap=opt.roughnessMap=texture(p.metallicRoughnessTexture);
      if(m.normalTexture){
         opt.normalMap=texture(m.normalTexture);
         opt.normalScale=new T.Vector2().setScalar(m.normalTexture.scale??1)
      }
      if(m.name==='Windscreen'){
        Object.assign(opt,{transparent:true,opacity:.18,depthWrite:false,side:T.FrontSide});
      }else if(m.alphaMode==='BLEND'){
        opt.alphaTest=.39;opt.alphaToCoverage=renderer.getContext().getContextAttributes().antialias;opt.polygonOffset=true;opt.polygonOffsetFactor=-1;opt.polygonOffsetUnits=-1
      }
      
      if(m.emissiveFactor){
        opt.emissive=new T.Color().fromArray(m.emissiveFactor);
        opt.emissiveIntensity=m.extensions?.KHR_materials_emissive_strength?.emissiveStrength??1
      }
      if(clear?.clearcoatFactor>.18)Object.assign(opt,{clearcoat:clear.clearcoatFactor,clearcoatRoughness:Math.max(.10,clear.clearcoatRoughnessFactor??.155)});
      const mat=opt.clearcoat?new T.MeshPhysicalMaterial(opt):new T.MeshStandardMaterial(opt);
      mat.name=m.name;
      const family=m.name==='sf25_paints_22'?'body':m.name==='Slick'||m.name==='Sidewall'?'tyre':['Forged','Rim gloss','Woven','Carbon','Resin','Twill mist','Liner','sf25_wheel_hub_05'].includes(m.name)?'dark':'other';
      mat.customProgramCacheKey=()=>'SF26_44_'+family;
      mat.onBeforeCompile=shader=>{
        shader.uniforms.gridPass=sf26Track;
        shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
        shader.fragmentShader='uniform float gridPass; varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>','#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=cavity; reflectedLight.indirectSpecular*=mix(.15,1.,cavity); reflectedLight.directDiffuse*=mix(.6,1.,cavity);')
        const finish=family==='body'?1:family==='dark'?2:family==='tyre'?3:0;
        shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
           #include <map_fragment>
           #if ${finish} == 1
              // Conserve a clean white under the clear coat. Only the deep
              // scarlet pigment receives the warm return from the track.
              float crimson=smoothstep(.15,.43,diffuseColor.r-diffuseColor.g);
              diffuseColor.r+=.037*crimson*gridPass;
           #endif
        `).replace('#include <opaque_fragment>',`
           vec3 ref=reflect(-normalize(vViewPosition),normal);
           vec3 wr=normalize((vec4(ref,0.)*viewMatrix).xyz);
           float catchLight=smoothstep(.02,.17,wr.y)*(1.-smoothstep(.19,.68,wr.y));
           float fres=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
           #if ${finish} == 1
             float satRed=smoothstep(.07,.34,diffuseColor.r-diffuseColor.g);
             outgoingLight.rgb*=mix(vec3(1.),vec3(1.08,.67,.65),satRed*(1.-gridPass));
             outgoingLight+=gridPass*cavity*(vec3(.008,.003,.002)+vec3(.073,.061,.057)*catchLight*(.56+fres));
           #elif ${finish} == 2
             outgoingLight*=mix(.61,1.,gridPass);
             outgoingLight+=gridPass*cavity*(vec3(.004,.004,.005)+vec3(.025,.029,.037)*catchLight*(.47+fres));
           #elif ${finish} == 3
             outgoingLight*=mix(.77,1.,gridPass);
             outgoingLight+=gridPass*cavity*vec3(.008,.009,.011)*(.67+fres*1.45+catchLight);
           #endif
           #include <opaque_fragment>
        `);
      };
      if(family==='body')mat.envMapIntensity=1.02;
      if(family==='dark')mat.envMapIntensity=.73;
      if(/^sf25_decals|^sf25_sw_decals|^numbers_/.test(m.name))mat.envMapIntensity=.925;
      if(m.name==='Glass')mat.envMapIntensity=1.18;
      return mat
   });
   const parts=data.parts.map(([node,mid,tag,n,min,span,[at],levels,exact])=>{
     const offset=base+at,buf=new Uint16Array(raw,offset,n*5),pos=new Float32Array(n*3),uv=new Float32Array(n*2);
     for(let a=0;a<5;a++){
       const dst=a<3?pos:uv,k=a<3?3:2,l=a<3?a:a-3,scale=span[a]/65535;
       for(let j=0;j<n;j++)dst[j*k+l]=min[a]+buf[a*n+j]*scale
     }
     if(exact)uv.set(new Float32Array(raw,base+exact[0],n*2));
     const geometry=new T.BufferGeometry();
     geometry.setAttribute('position',new T.BufferAttribute(pos,3));
     geometry.setAttribute('uv',new T.BufferAttribute(uv,2));
     geometry.setAttribute('normal',new T.BufferAttribute(new Int16Array(raw,offset+n*10,n*3),3,true));
     geometry.setAttribute('accessLight',new T.BufferAttribute(new Uint8Array(raw,offset+n*16,n),1,true));
     geometry.computeBoundingBox();geometry.computeBoundingSphere();
     const variants=new Map(),Index=n>65535?Uint32Array:Uint16Array;
     const lod=levels.map(([start,len])=>{
       if(!variants.has(start)){
         const g=new T.BufferGeometry();g.attributes={...geometry.attributes};
         g.boundingSphere=geometry.boundingSphere;g.boundingBox=geometry.boundingBox;
         g.setIndex(new T.BufferAttribute(new Index(raw,base+start,len/Index.BYTES_PER_ELEMENT),1));variants.set(start,g)
       }
       return variants.get(start)
     });
     return {node,mat:materials[mid],tag,lod}
   });
   return sf26Asset={parts,groups:data.groups,counts:data.triangles,arms:data.arms,aero:data.aero};
 })();
 sf26Loading=request;
 try{return await request}finally{sf26Loading=null}
}
// Place the controls lens between the driver's eyes and the wheel.
// A long lens from behind the car catches the T camera and air intake.
function sf26Controls(p){
  const [a,b,f,x,y,z]=p;
  const q=car.root.quaternion,aim=vec(x,y,z).applyQuaternion(q).add(car.root.position);
  const yaw=clamp(Math.atan2(Math.sin(a),Math.cos(a)),-.28,.28),pitch=clamp(b,.313,.649);
  car.helmet.visible=car.rig.SuitTorso.visible=false;
  camera.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch))
    .multiplyScalar(.424).applyQuaternion(q).add(aim);
  camera.up.set(0,1,0).applyQuaternion(q);camera.lookAt(aim);
  camera.fov=2*Math.atan(Math.tan(clamp(f,12,68)*Math.PI/360)*Math.max(1,1.64/camera.aspect))*180/Math.PI;
  camera.updateProjectionMatrix();camera.updateMatrixWorld()
}
function sf26Views(){
 return [[-2.422,.246,33.1,0,.434,-.63],[-1.583,.113,36.2,0,.529,-.055],[.808,.23,33.9,0,.493,.534],
 [Math.PI,.149,20.8,0,.404,-1.926],[-1.864,.176,9.63,-.815,.355,-1.521979],[-2.116,.32,12.2,-.455,.591,.132],
 [-1.11,.367,13.46,-.101,.739,.557],[0,.463,34.1,0,.687,-.45],[.058,.187,15.8,0,.603,2.345],
 [1.501,.211,18.7,.219,.554,.558],[Math.PI,1.553,57.1,0,.395,-.041],
 [-2.871,.318,13.71,0,.319,-2.398],[-.516,.3,12.37,.012,.704,2.412],
 [-2.551,.127,7.24,-.067,.82,-.138],[-.446,.313,7.05,0,.521,2.548],
 [-2.244,.273,9.37,-.822,.354,-1.542],[-2.211,.562,5.98,-.819,.523,-1.607],
 [-1.106,.224,10.225,-.765,.356,2.019],[-2.441,.515,6.14,-.472,.282,-2.29],
 [-.089,.659,14.49,0,.971,2.408],[-2.43,.42,9.69,-.391,.528,-1.596]]
}
function sf26Display(){
 const c=document.createElement('canvas');c.width=704;c.height=400;
 const g=c.getContext('2d'),map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
 map.minFilter=THREE.LinearMipmapLinearFilter;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='SF-26 • live LCD';
 let last=-1,gear=-3,lastAero=false;
 function draw(s,t){
  if(gear===s.gear&&lastAero===(s.drs>.5)&&t>=last&&t-last<.028)return;
  gear=s.gear;last=t;lastAero=s.drs>.5;
  g.textAlign='center';g.textBaseline='middle';
  const ivory='#fffdf6',green='#38fac0',orange='#ffb527',cyan='#50ceff',rose='#ff3a38';
  const text=(msg,x,y,n,col=ivory,weight='bold')=>{g.fillStyle=col;g.font=weight+' '+n+'px Arial';g.fillText(msg,x,y)};
  const bar=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)};
  bar(0,0,704,400,'#05070c');
  const energy=Math.round(25*clamp(s.energy,0,4)),recover=(s.harvest||0)>1,boost=s.boost||0;
  const mode=s.pit?.lane?'PIT':lastAero?'STRAIGHT':'CORNER';
  bar(0,0,704,58,lastAero?'#006554':'#a50b17');
  text('SF-26',105,32,38);text(mode,350,32,36);text('N. 44',604,32,37);
  bar(226,72,3,248,'#435162');bar(474,72,3,248,'#435162');
  text('SOC',117,92,30,cyan);text(energy+'%',117,151,57,energy>16?green:rose);
  for(let i=0;i<12;i++)bar(40+13*i,190,11,15,energy/100*12>i?green:'#233939');
  text(recover?'REGEN':'POWER',117,237,30,cyan);
  text(Math.round(recover?s.harvest:boost)+' kW',117,287,40,recover?green:boost>205?orange:ivory);
  text('RPM',588,93,30,cyan);text(Math.round(s.rpm),588,149,51,s.rpm>12400?rose:ivory);
  text('LAP',588,223,30,cyan);text(String(s.lap||1).padStart(2,'0'),588,281,56,orange);
  text(gear<0?'R':gear===0?'N':gear,352,163,197,ivory,'900');
  text(Math.round(Math.abs(s.speed)*3.6),352,275,73,green,'900');
  text('KM/H',351,326,23,ivory);
  for(let j=0;j<24;j++)bar(30+j*27,351,23,31,s.rpm>3860+j*411?(j<13?green:j<20?rose:cyan):'#27323b');
  map.needsUpdate=true
 }
 return {mat,draw}
}
function sf26Mirrors(body,x,y,z){
 const back=new THREE.PerspectiveCamera(24,3.68,.041,1200),up=vec(),target=vec(),pos=vec();
 let frameNo=0;
 const screens=[-1,1].map(side=>{
  const screen=body.getObjectByName('SF26Mirror'+side);
  const rt=new THREE.WebGLRenderTarget(512,144,{type:hdr,depthBuffer:true});
  rt.texture.repeat.x=-1;rt.texture.offset.x=1;
  const feed=new THREE.MeshBasicMaterial({map:rt.texture,side:THREE.DoubleSide,toneMapped:false});
  return {side,screen,rt,feed,chrome:screen.material}
 });
 return (active,force,cycle=2,defer=false)=>{
   let mask=0;
   for(const [i,m] of screens.entries()){
     m.screen.material=active?m.feed:m.chrome;
     if(active&&visibleMirror(m.screen))mask|=1<<i;
   }
   if(!mask||!force&&(defer||frame%(quality?cycle:4)))return;
   const previous=renderer.getRenderTarget(),shadows=renderer.shadowMap.needsUpdate;
   renderer.shadowMap.needsUpdate=false;
   body.updateWorldMatrix(true,false);
   for(const m of screens)m.screen.visible=false;
   car.reflectionDetail(true);
   try{
    const matrix=body.matrixWorld,which=mask===3&&!force?1<<(frameNo++%2):mask;
    for(const [i,m] of screens.entries()){
      if(!(which&(1<<i)))continue;
      back.position.copy(pos.set(m.side*x,y,z).applyMatrix4(matrix));
      back.up.copy(up.set(0,1,0).transformDirection(matrix));
      back.lookAt(target.set(m.side*3.57,.34,5.8).applyMatrix4(matrix));
      renderer.setRenderTarget(m.rt);renderer.render(scene,back)
    }
   }finally{
     for(const m of screens)m.screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(previous)
   }
 }
}
