// Codex · 2026-12-26。改编自 VTX 的 Mercedes-AMG W14，CC BY-NC-SA 4.0。详见 W14/CREDITS.md。
const w14Wheels=/*W14_AXLES*/null;
const w14Arms=/*W14_ARMS*/null;
const w14Contact={x:.8129088,z:1.5947785,r:.3601224,width:.45714,front:{x:.836725,z:-1.9956338,r:.3614182,width:.35775}};
const w14Link=/^#w14(?:-(inspect|cockpit|pit|wing|tyre|driver|tail|studio|service|original|helmet|dashboard))?$/.exec(location.hash);
const w14Original=w14Link?.[1]==='original';
if(w14Original)additions.push(['w14-original','mercedes_w14','MERCEDES • W14   ORIGINAL',2023,2.542,-2.031,.785,1.08,.75]);
const w14Active=()=>carKeys[selection]==='w14';
let w14Asset,w14Loading;
const w14Track={value:1};
async function prepareW14(){
 if(w14Asset)return w14Asset;
 if(w14Loading)return w14Loading;
 const request=(async()=>{
   const id='mercedes_w14_detail';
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
   // 一张法线图在轮罩和新部件上分别使用第二套和第一套 UV，通道不能互相覆盖。
   const channels=new Map();
   const texture=r=>{
      const image=data.images[r.index],map=textures[image],channel=r.texCoord||0;
      if(!channel)return map;
      const id=image+'-'+channel;
      if(!channels.has(id)){
         const extra=map.clone();extra.channel=channel;extra.needsUpdate=true;channels.set(id,extra)
      }
      return channels.get(id)
   };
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
      if(m.name==='GLASS_33'){
        opt.transparent=true;opt.depthWrite=false;opt.opacity=p.baseColorFactor?.[3]??1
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
      const family=['BODY_01','FLASKS_26','SUSPENSIONS_23'].includes(m.name)?'body':m.name==='Slick'||m.name==='Sidewall'?'tyre':['Forged','Bead','Rim gloss','Woven','Carbon'].includes(m.name)?'dark':'other';
      mat.customProgramCacheKey=()=>'W14_44_'+family;
      mat.onBeforeCompile=shader=>{
        shader.uniforms.gridPass=w14Track;
        shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
        shader.fragmentShader='uniform float gridPass; varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>','#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=cavity; reflectedLight.indirectSpecular*=mix(.15,1.,cavity); reflectedLight.directDiffuse*=mix(.6,1.,cavity);')
        const finish=family==='body'?1:family==='dark'?2:family==='tyre'?3:0;
        shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
           vec3 ref=reflect(-normalize(vViewPosition),normal);
           vec3 wr=normalize((vec4(ref,0.)*viewMatrix).xyz);
           float catchLight=smoothstep(.02,.17,wr.y)*(1.-smoothstep(.19,.68,wr.y));
           float fres=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
           #if ${finish} == 1
             outgoingLight+=gridPass*cavity*(vec3(.0012,.0016,.0021)+vec3(.043,.054,.059)*catchLight*(.56+fres));
           #elif ${finish} == 2
             outgoingLight+=gridPass*cavity*(vec3(.003,.0036,.0043)+vec3(.025,.029,.037)*catchLight*(.47+fres));
           #elif ${finish} == 3
             outgoingLight+=gridPass*cavity*vec3(.008,.009,.011)*(.67+fres*1.45+catchLight);
           #endif
           #include <opaque_fragment>
        `);
      };
      if(['BODY_01','STICKERS_02','NUMBERS_24'].includes(m.name))mat.envMapIntensity=.87;
      return mat
   });
   const parts=data.parts.map(([node,mid,tag,n,min,span,[at],levels])=>{
     const offset=base+at,buf=new Uint16Array(raw,offset,n*7),pos=new Float32Array(n*3),uv=new Float32Array(n*2),grain=new Float32Array(n*2);
     for(let a=0;a<7;a++){
       const dst=a<3?pos:a<5?uv:grain,k=a<3?3:2,l=a<3?a:(a-3)%2,scale=span[a]/65535;
       for(let j=0;j<n;j++)dst[j*k+l]=min[a]+buf[a*n+j]*scale
     }
     const geometry=new T.BufferGeometry();
     geometry.setAttribute('position',new T.BufferAttribute(pos,3));
     geometry.setAttribute('uv',new T.BufferAttribute(uv,2));
     if(materials[mid].normalMap?.channel===1)geometry.setAttribute('uv1',new T.BufferAttribute(grain,2));
     geometry.setAttribute('normal',new T.BufferAttribute(new Int16Array(raw,offset+n*14,n*3),3,true));
     geometry.setAttribute('accessLight',new T.BufferAttribute(new Uint8Array(raw,offset+n*20,n),1,true));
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
   return w14Asset={parts,groups:data.groups,counts:data.triangles};
 })();
 w14Loading=request;
 try{return await request}finally{w14Loading=null}
}
function w14Views(){
 // 0–6 整车与局部。7 号用眼点距离，16 号让左前轮与制动鼓罩退出视野。
 return [[-2.414,.235,33.6,0,.449,-1.037],[-1.571,.105,36.4,0,.48,-.518],[.801,.246,35.9,0,.458,.054],
 [Math.PI,.172,22.4,0,.423,-2.342],[-1.84,.171,10.1,-.854,.359,-1.997],[-2.233,.29,12.46,-.475,.522,-.459],
 [-.957,.924,10.46,-.037,.667,-.624],[0,.465,42.3,0,.559,-.853],[-.041,.19,14.4,0,.548,2.055],
 [1.571,.146,36.4,0,.48,-.518],[Math.PI,1.532,58,0,.391,-.512],
 [2.86,.298,13.1,0,.257,-2.815],[.457,.263,11.53,0,.781,2.051],
 [-2.461,.178,7.73,-.061,.763,-.514],[-.32,.155,6.35,0,.51,2.13],
 [-2.192,.286,10.36,-.843,.363,-2.008],[-1.708,.287,5.05,-.845,.365,-1.997],[-1.043,.255,10.78,-.817,.362,1.609]]
}
function w14Display(){
 const c=document.createElement('canvas');c.width=960;c.height=520;
 const g=c.getContext('2d'),map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;map.anisotropy=4;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='W14 · live LCD';
 let last=-1,gear=-3,lastMode='';
 function draw(s,t){
   const wing=s.drs>.5?'DRS ON':s.drsReady?'DRS RDY':'DRS  -';
   const mode=s.pit?.lane?'PIT LIM':s.boost>98?'OVERTAKE':s.harvest>8?'CHARGE':'RACE';
   if(gear===s.gear&&lastMode===mode+wing&&t>=last&&t-last<.038)return;
   gear=s.gear;lastMode=mode+wing;last=t;
   const jade='#24f4c7',lime='#eaff42',snow='#f4faf9',red='#ff3d42';
   const text=(a,x,y,n,k=snow)=>{
      g.fillStyle=k;g.font='bold '+n+'px Consolas,monospace';g.fillText(a,x,y)
   };
   const bar=(x,y,w,h,k)=>{g.fillStyle=k;g.fillRect(x,y,w,h)};
   g.textAlign='center';g.textBaseline='middle';
   bar(0,0,960,520,'#051012');bar(0,0,960,70,'#163134');
   text('W14',141,38,49);text('44',480,38,58,lime);
   text('LAP '+String(s.lap||1).padStart(2,'0'),803,38,42);
   for(const x of [320,638])bar(x,88,3,310,'#3d7476');
   const shift=s.rpm>=12500;
   text(!s.started?'N':gear<0?'R':gear,480,254,345,shift?red:jade);
   text('KM/H',159,136,40,jade);text(String(Math.round(Math.abs(s.speed)*3.6)).padStart(3,'0'),159,239,119);
   text(mode,159,350,mode.length>7?45:55,lime);
   text('RPM',800,132,40,jade);text(Math.round(s.rpm),800,222,86,shift?red:snow);
   text(wing,800,329,51,s.drs>.5?lime:s.drsReady?jade:snow);
   text(Math.round(s.harvest>8?-s.harvest:s.boost)+' kW',800,384,34,jade);
   const charge=clamp(s.energy*.25,0,1);
   text('ERS',81,467,38,snow);
   for(let j=0;j<20;j++)bar(147+j*34,442,28,48,(j+.5)/20<=charge?(charge<.2?red:jade):'#223839');
   text(Math.round(charge*100)+'%',892,467,39,charge<.2?red:jade);
   map.needsUpdate=true
 }
 return {mat,draw}
}
function w14Mirrors(body){
 const back=new THREE.PerspectiveCamera(24,3.51,.041,1200),up=vec(),target=vec(),pos=vec();
 let frameNo=0;
 const screens=[-1,1].map(side=>{
  const screen=body.getObjectByName('W14Mirror'+side);
  const rt=new THREE.WebGLRenderTarget(512,146,{type:hdr,depthBuffer:true});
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
      back.position.copy(pos.fromArray(m.side<0?[-.6125504,.7128428,-.842073]:[.6126691,.7128204,-.8423091]).applyMatrix4(matrix));
      back.up.copy(up.set(0,1,0).transformDirection(matrix));
      back.lookAt(target.set(m.side*3.318,.391,6.264).applyMatrix4(matrix));
      renderer.setRenderTarget(m.rt);renderer.render(scene,back)
    }
   }finally{
     for(const m of screens)m.screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(previous)
   }
 }
}
