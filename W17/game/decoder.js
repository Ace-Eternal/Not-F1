// 1996uno W17 · 63 | Dave Love SketchFab / CC BY 4.0 · W17/CREDITS.md
const w17Axes=/*GEOMETRY*/null,w17Arms=/*POSES*/null,w17Eye=[0,.789,-.246];
const w17Contact={x:w17Axes.rear.x,z:w17Axes.rear.z,r:.354,width:.414,front:{x:w17Axes.front.x,z:w17Axes.front.z,r:.354,width:.332}};
const w17Link=/^#w17(?:-(inspect|cockpit|pit|wing|tyre|driver|tail|studio))?$/.exec(location.hash);
const w17Active=()=>carKeys[selection]==='w17';
let w17Asset,w17Loading;
const w17Track={value:1};
async function prepareW17(){
 if(w17Asset)return w17Asset;
 if(w17Loading)return w17Loading;
 const request=(async()=>{
   const id='mercedes_w17_detail';
   const packed=await getGLB(id);
   const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const size=new DataView(raw).getUint32(0,true),base=(size+7)&~3;
   const data=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,size)));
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
      if(m.alphaMode==='BLEND'){
        opt.alphaTest=.39;opt.alphaToCoverage=renderer.getContext().getContextAttributes().antialias;opt.polygonOffset=true;opt.polygonOffsetFactor=-1;opt.polygonOffsetUnits=-1
      }
      
      if(m.emissiveFactor){
        opt.emissive=new T.Color().fromArray(m.emissiveFactor);
        opt.emissiveIntensity=m.extensions?.KHR_materials_emissive_strength?.emissiveStrength??1
      }
      if(clear?.clearcoatFactor>.18)Object.assign(opt,{clearcoat:clear.clearcoatFactor,clearcoatRoughness:Math.max(.10,clear.clearcoatRoughnessFactor??.155)});
      const mat=opt.clearcoat?new T.MeshPhysicalMaterial(opt):new T.MeshStandardMaterial(opt);
      mat.name=m.name;
      const family=m.name.startsWith('mercedes_paint')?'body':m.name==='Slick'||m.name==='Sidewall'?'tyre':['Forged','Bead','Rim gloss','Woven','Carbon'].includes(m.name)?'dark':'other';
      mat.customProgramCacheKey=()=>'W17_63_'+family;
      mat.onBeforeCompile=shader=>{
        shader.uniforms.gridPass=w17Track;
        shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
        shader.fragmentShader='uniform float gridPass; varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>','#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=cavity; reflectedLight.indirectSpecular*=mix(.15,1.,cavity); reflectedLight.directDiffuse*=mix(.6,1.,cavity);')
        const finish=family==='body'?1:family==='dark'?2:family==='tyre'?3:0;
        shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
           #include <map_fragment>
           #if ${finish} == 1
              float graphite=1.-smoothstep(.006,.072,max(diffuseColor.r,diffuseColor.g));
              diffuseColor.rgb+=graphite*vec3(.0018,.0024,.0027)*(.38+.62*gridPass);
           #endif
        `).replace('#include <opaque_fragment>',`
           vec3 ref=reflect(-normalize(vViewPosition),normal);
           vec3 wr=normalize((vec4(ref,0.)*viewMatrix).xyz);
           float catchLight=smoothstep(.02,.17,wr.y)*(1.-smoothstep(.19,.68,wr.y));
           float fres=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
           #if ${finish} == 1
             outgoingLight+=gridPass*cavity*(vec3(.0028,.0036,.0042)+vec3(.071,.079,.081)*catchLight*(.56+fres));
           #elif ${finish} == 2
             outgoingLight+=gridPass*cavity*(vec3(.006,.007,.009)+vec3(.025,.029,.037)*catchLight*(.47+fres));
           #elif ${finish} == 3
             outgoingLight+=gridPass*cavity*vec3(.008,.009,.011)*(.67+fres*1.45+catchLight);
           #endif
           #include <opaque_fragment>
        `);
      };
      if(family==='body'||m.name==='mercedes_decals_01')mat.envMapIntensity=1.14;
      return mat
   });
   const parts=data.parts.map(([node,mid,tag,n,min,span,[at],levels])=>{
     const offset=base+at,buf=new Uint16Array(raw,offset,n*5),pos=new Float32Array(n*3),uv=new Float32Array(n*2);
     for(let a=0;a<5;a++){
       const dst=a<3?pos:uv,k=a<3?3:2,l=a<3?a:a-3,scale=span[a]/65535;
       for(let j=0;j<n;j++)dst[j*k+l]=min[a]+buf[a*n+j]*scale
     }
     const geometry=new T.BufferGeometry();
     geometry.setAttribute('position',new T.BufferAttribute(pos,3));
     geometry.setAttribute('uv',new T.BufferAttribute(uv,2));
     geometry.setAttribute('normal',new T.BufferAttribute(new Int16Array(raw,offset+n*10,n*3),3,true));
     geometry.setAttribute('accessLight',new T.BufferAttribute(new Uint8Array(raw,offset+n*16,n),1,true));
     geometry.computeBoundingBox();geometry.computeBoundingSphere();
     const variants=new Map(),Index=n>65535?Uint32Array:Uint16Array;
     const lod=levels.map(([start,len])=>{
       // 相邻索引段即使偏移相同，也必须按长度区分。
       const key=start+'_'+len;
       if(!variants.has(key)){
         const g=new T.BufferGeometry();g.attributes={...geometry.attributes};
         g.boundingSphere=geometry.boundingSphere;g.boundingBox=geometry.boundingBox;
         g.setIndex(new T.BufferAttribute(new Index(raw,base+start,len/Index.BYTES_PER_ELEMENT),1));variants.set(key,g)
       }
       return variants.get(key)
     });
     return {node,mat:materials[mid],tag,lod}
   });
   return w17Asset={parts,groups:data.groups,counts:data.triangles};
 })();
 w17Loading=request;
 try{return await request}finally{w17Loading=null}
}
function w17Views(){
 return [[-2.26,.234,33,0,.498,-.49],[-1.571,.116,34.3,0,.508,-.19],[.841,.246,34.2,0,.45,.258],
 [Math.PI,.184,21.8,0,.421,-2.04],[-1.915,.196,9.84,-.779,.357,-1.615],[-2.204,.32,12.2,-.483,.484,-.385],
 [-1.11,.34,12,-.135,.736,.08],[-.018,.92,5.55,0,.611,-.585],[.083,.16,16,0,.563,1.996],
 [1.488,.184,18.2,.198,.576,.358],[Math.PI,1.552,58,0,.391,-.238],
 [2.79,.38,12.7,.044,.258,-2.548],[.457,.288,11.64,.1,.85,2.215],
 [-2.58,.114,8.3,-.08,.79,-.24],[.258,.12,6.93,0,.413,2.417],
 [-2.273,.306,9.8,-.779,.357,-1.615],[-2.18,.53,5.6,-.779,.535,-1.71],[-1.038,.27,10.2,-.737,.354,1.785]]
}
function w17Display(){
 const c=document.createElement('canvas');c.width=544;c.height=308;
 const g=c.getContext('2d'),map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='W17 · live LCD';
 let last=-1,gear=-3;
 function draw(s,t){
  if(gear===s.gear&&t>=last&&t-last<.041)return;
  gear=s.gear;last=t;
  g.textAlign='center';g.textBaseline='middle';
  const text=(a,x,y,n,k='#f3fbff')=>{g.font='bold '+n+'px Arial';g.fillStyle=k;g.fillText(a,x,y)};
  const bar=(x,y,w,h,k)=>{g.fillStyle=k;g.fillRect(x,y,w,h)};
  const orange='#ff3549',green='#33fbe1',blue='#52d3ff';
  bar(0,0,544,308,'#06090e');bar(0,0,544,42,'#064c49');
  text('W17',48,22,29);text('CAR  63',465,22,23);
  text(s.pit?.lane?'PIT':s.drs>.5?'STRAIGHT':'CORNER',270,22,24);
  const screen=(x,y,name,value,col)=>{
    bar(x,y,149,78,'#192028');text(name,x+74,y+18,19,'#b5c7cb');text(value,x+74,y+51,34,col)
  };
  screen(13,54,'SOC',Math.round(25*s.energy)+'%',green);
  screen(13,140,s.harvest>0?'REGEN':'POWER',Math.round(s.harvest||s.boost)+' kW',s.harvest>0?green:blue);
  screen(382,54,'RPM',Math.round(s.rpm),s.rpm>12300?orange:blue);
  screen(382,140,'LAP',s.lap,'#ffce4e');
  text(!s.started?'N':gear<0?'R':gear,272,118,139,green);
  text(Math.round(Math.abs(s.speed)*3.6),270,197,45);text('KM/H',270,229,16);
  for(let j=0;j<15;j++)bar(13+j*35,251,30,15,s.rpm>9650+221*j?(j<5?green:j<11?orange:blue):'#273239');
  text('8 SPEED',81,289,18);text('AERO  '+Math.round(100*s.drs)+'%',272,289,18,orange);
  text(s.boost>200?'BOOST':'HYBRID',464,289,18,green);
  map.needsUpdate=true
 }
 return {mat,draw}
}
function w17Mirrors(body){
 const back=new THREE.PerspectiveCamera(28,2.66,.041,1200),up=vec(),target=vec(),pos=vec();
 let frameNo=0;
 const screens=[-1,1].map(side=>{
  const screen=body.getObjectByName('W17Mirror'+side);
  const rt=new THREE.WebGLRenderTarget(384,144,{type:hdr,depthBuffer:true});
  // 后视相机朝向车尾，横向采样必须镜像才能让本车轮胎出现在内侧。
  rt.texture.repeat.x=-1;rt.texture.offset.x=1;
  const feed=new THREE.MeshBasicMaterial({map:rt.texture,side:THREE.DoubleSide,toneMapped:false});
  // 镜心和法线均来自原车镜面。把视点入射方向反射回后方车道。
  const data=w17Axes.mirrors[side<0?'L':'R'];
  const center=new THREE.Vector3(...data.center),normal=new THREE.Vector3(...data.normal).normalize();
  const ray=new THREE.Vector3();
  return {side,screen,rt,feed,chrome:screen.material,center,normal,ray}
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
      back.position.copy(pos.copy(m.center).applyMatrix4(matrix));
      back.up.copy(up.set(0,1,0).transformDirection(matrix));
      const n=target.copy(m.normal).transformDirection(matrix);
      m.ray.subVectors(back.position,camera.position).normalize().reflect(n);
      back.lookAt(target.copy(back.position).addScaledVector(m.ray,6));
      renderer.setRenderTarget(m.rt);renderer.render(scene,back)
    }
   }finally{
     for(const m of screens)m.screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(previous)
   }
 }
}
