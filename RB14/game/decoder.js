// Aston Martin Red Bull Racing RB14 · Dave Love SketchFab / CC BY 4.0
// 1996uno adaptations and credits are recorded in RB14/CREDITS.md.
const rb14Key=key=>key==='rb14'||key==='rb14d';
const rb14Link=/^#(rb14d?)(?:-(grid|race|spectate|inspect|cockpit|pit|wing|tyre|driver|helmet|dashboard|service|tail|studio|left|right|top|front|rear))?$/.exec(location.hash);
const rb14Assets=new Map(),rb14Pending=new Map(),rb14Track={value:1};
let rb14Common;
async function selectRB14(key){
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:#fff;background:#10151dec;font:600 13px system-ui;border-radius:6px;z-index:501;pointer-events:none';
 note.textContent=(key==='rb14'?'RB14  /  33':'DISRUPTOBULL  /  3')+'    ·    LOADING';
 document.body.append(note);
 try{await prepareRB14(key);note.remove()}
 catch(error){
   note.textContent='RB14 · Check Garage/data';setTimeout(()=>note.remove(),4500);
   throw error
 }
}
async function rb14Bank(id){
 const packed=await getGLB(id);
 const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'));
 const raw=await new Response(stream).arrayBuffer();
 const length=new DataView(raw).getUint32(0,true),base=(length+7)&~3;
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,length)));
 if(meta.key!==id||meta.format!==1)throw Error('Incompatible data '+id);
 return {meta,raw,base,cache:new Map()}
}
async function prepareRB14(key){
 if(!rb14Key(key))throw Error('Unknown RB14 livery '+key);
 if(rb14Assets.has(key))return rb14Assets.get(key);
 if(rb14Pending.has(key))return rb14Pending.get(key);
 const request=(async()=>{
   const id=key==='rb14'?'rb14_33':'rb14_03';
   const shared=rb14Common??=rb14Bank('rb14_shared').catch(e=>{rb14Common=null;throw e});
   const banks=await Promise.all([shared,rb14Bank(id)]);
   const data=banks[1].meta;
   if(data.signature!==banks[0].meta.signature)throw Error('RB14 files come from different builds');
   const T=THREE,loader=new T.TextureLoader();
   function cached([i,start,len],tag,make){
     const bank=banks[i],label=start+':'+tag;
     if(!bank.cache.has(label))bank.cache.set(label,make(bank.raw,bank.base+start,len));
     return bank.cache.get(label)
   }
   function mapTexture(ref){
     return cached(ref,'webp',async(raw,at,len)=>{
       const blob=new Blob([new Uint8Array(raw,at,len)],{type:'image/webp'});
       const url=URL.createObjectURL(blob);
       try{
         const map=await loader.loadAsync(url);
         map.flipY=false;
         // Tyre shaders already integrate several samples along the sweep.
         // Save high anisotropy for the lettering along the sides and nose.
         const limit=Math.max(map.image.width,map.image.height)>=4096?16:8;
         map.anisotropy=Math.min(limit,renderer.capabilities.getMaxAnisotropy());
         map.wrapS=map.wrapT=T.RepeatWrapping;
         return map
       }finally{URL.revokeObjectURL(url)}
     })
   }
   const maps=await Promise.all(data.maps.map(mapTexture));
   function texture(ref,srgb=false){
     const t=maps[data.images[ref.index]];
     if(srgb)t.colorSpace=T.SRGBColorSpace;
     return t
   }
   const materials=data.materials.map(m=>{
     const palette=!!m.extras?.rb14Palette;
     const p=m.pbrMetallicRoughness,coat=m.extensions?.KHR_materials_clearcoat;
     const spec=m.extensions?.KHR_materials_specular?.specularFactor;
     const c=p.baseColorFactor||[1,1,1,1],opt={
       color:new T.Color().fromArray(c),side:T.DoubleSide,roughness:p.roughnessFactor??1,metalness:p.metallicFactor??1
     };
     if(p.baseColorTexture)opt.map=texture(p.baseColorTexture,true);
     if(p.metallicRoughnessTexture)opt.metalnessMap=opt.roughnessMap=texture(p.metallicRoughnessTexture);
     if(m.normalTexture){
       opt.normalMap=texture(m.normalTexture);
       opt.normalScale=new T.Vector2().setScalar(m.normalTexture.scale??1)
     }
     if(m.emissiveFactor){
       opt.emissive=new T.Color().fromArray(m.emissiveFactor);
       opt.emissiveIntensity=m.extensions?.KHR_materials_emissive_strength?.emissiveStrength??1;
       if(m.emissiveTexture)opt.emissiveMap=texture(m.emissiveTexture,true)
     }
     if(m.alphaMode==='MASK'||m.extras?.alphaMode==='MASK'||m.alphaMode==='BLEND'&&opt.map&&c[3]>.98){
       opt.alphaTest=m.alphaCutoff??.39;
       opt.alphaToCoverage=renderer.getContext().getContextAttributes().antialias;
       opt.polygonOffset=true;opt.polygonOffsetFactor=-1;opt.polygonOffsetUnits=-1
     }else if(m.alphaMode==='BLEND'){
       opt.transparent=true;opt.opacity=c[3]??1;opt.depthWrite=false
     }
     const body=/^(Racing blue|Race transfers|Disruptobull|Race number)/.test(m.name);
     const tyre=m.name==='Sidewall'||m.name==='Slick';
     const carbon=/^(Ceramic twill|Forged|Rim gloss|Woven|Carbon|Graphite|Black)$/.test(m.name);
     if((coat?.clearcoatFactor??0)>.18||body){
       opt.clearcoat=coat?.clearcoatFactor??0;
       opt.clearcoatRoughness=coat?.clearcoatRoughnessFactor??.155
     }
     if(spec!=null&&!tyre)opt.specularIntensity=spec;
     const sheen=m.extensions?.KHR_materials_sheen;
     if(sheen?.sheenColorFactor){
       opt.sheen=.092;opt.sheenRoughness=sheen.sheenRoughnessFactor??.74;
       opt.sheenColor=new T.Color().fromArray(sheen.sheenColorFactor)
     }
     if(palette)opt.vertexColors=true;
     const mat=opt.clearcoat||opt.sheen||opt.specularIntensity!=null?new T.MeshPhysicalMaterial(opt):new T.MeshStandardMaterial(opt);
     mat.name=m.name;mat.userData.rb14Palette=palette;
     const driver=/^(Nomex1?|Glove1|Leather|RB14 controls|Microfibre)$/.test(m.name);
     const finish=palette?5:body?1:carbon?2:tyre?3:driver?4:0;
     mat.customProgramCacheKey=()=>'RB14-2018-'+finish;
     mat.onBeforeCompile=shader=>{
       shader.uniforms.rb14Outdoors=rb14Track;
       shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
       shader.fragmentShader='uniform float rb14Outdoors; varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>',`
             #include <aomap_fragment>
             reflectedLight.indirectDiffuse*=cavity;
             reflectedLight.indirectSpecular*=mix(.15,1.,cavity);
             reflectedLight.directDiffuse*=mix(.61,1.,cavity);
          `)
          .replace('#include <opaque_fragment>',`
             #if ${finish} != 0
               vec3 rbRef=reflect(-normalize(vViewPosition),normal);
               vec3 rbWorld=normalize((vec4(rbRef,0.)*viewMatrix).xyz);
               float rbStrip=smoothstep(.02,.17,rbWorld.y)*(1.-smoothstep(.19,.68,rbWorld.y));
               float rbEdge=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
               #if ${finish} == 1
                 outgoingLight+=rb14Outdoors*cavity*vec3(.029,.034,.049)*rbStrip*(.47+rbEdge);
               #elif ${finish} == 2
                 outgoingLight+=rb14Outdoors*cavity*(vec3(.004,.005,.007)+vec3(.024,.026,.031)*rbStrip*(.47+rbEdge));
               #elif ${finish} == 5
                 outgoingLight+=rb14Finish.z*rb14Outdoors*cavity*(vec3(.004,.005,.007)+vec3(.024,.026,.031)*rbStrip*(.47+rbEdge));
               #elif ${finish} == 4
                 // Cool skylight and the sun reflected from the tub surround.
                 outgoingLight+=rb14Outdoors*cavity*(vec3(.005,.007,.012)+.11*diffuseColor.rgb)*(.68+.49*rbEdge);
               #else
                 outgoingLight+=rb14Outdoors*cavity*vec3(.007,.008,.01)*(.58+rbEdge*1.37+rbStrip);
               #endif
             #endif
             #include <opaque_fragment>
          `)
       if(palette){
         shader.vertexShader='attribute vec3 rb14Surface; varying vec3 rb14Finish;\n'+shader.vertexShader
           .replace('#include <begin_vertex>','#include <begin_vertex>\n rb14Finish=rb14Surface;');
         shader.fragmentShader='varying vec3 rb14Finish;\n'+shader.fragmentShader
           .replace('#include <roughnessmap_fragment>','float roughnessFactor=rb14Finish.x;')
           .replace('#include <metalnessmap_fragment>','float metalnessFactor=rb14Finish.y;')
       }
     };
     return mat
   });
   function decoded(ref,n,k,min,span){
     return cached(ref,[k,...min,...span].join('/'),(raw,at)=>{
       const q=new Uint16Array(raw,at,n*k),out=new Float32Array(n*k);
       for(let a=0;a<k;a++){
         const step=span[a]/65535;
         for(let j=0;j<n;j++)out[k*j+a]=min[a]+q[a*n+j]*step
       }
       return new T.BufferAttribute(out,k)
     })
   }
   const parts=data.parts.map(([node,mid,tag,n,min,span,streams,levels])=>{
     const attrs={
       position:decoded(streams[0],n,3,min.slice(0,3),span.slice(0,3)),
       uv:decoded(streams[1],n,2,min.slice(3),span.slice(3)),
       normal:cached(streams[2],'normal',(raw,at)=>new T.BufferAttribute(new Int16Array(raw,at,3*n),3,true)),
       accessLight:cached(streams[3],'ao',(raw,at)=>new T.BufferAttribute(new Uint8Array(raw,at,n),1,true))
     };
     if(materials[mid].userData.rb14Palette){
       const color=new Uint16Array(n*3),surface=new Uint8Array(n*3);
       for(let j=0;j<n;j++){
         const m=data.materials[Math.round(attrs.uv.array[j*2])],p=m.pbrMetallicRoughness,c=p.baseColorFactor;
         for(let a=0;a<3;a++)color[3*j+a]=Math.round(65535*(c?.[a]??1));
         surface[3*j]=Math.round(255*(p.roughnessFactor??1));
         surface[3*j+1]=Math.round(255*(p.metallicFactor??1));
         surface[3*j+2]=/^(Graphite|Black)$/.test(m.name)?255:0
       }
       delete attrs.uv;
       attrs.color=new T.BufferAttribute(color,3,true);
       attrs.rb14Surface=new T.BufferAttribute(surface,3,true)
     }
     const I=n>65535?Uint32Array:Uint16Array;
     const variants=new Map();
     const lod=levels.map(ref=>{
        const index=cached(ref,'index'+I.BYTES_PER_ELEMENT,(raw,at,len)=>new T.BufferAttribute(new I(raw,at,len/I.BYTES_PER_ELEMENT),1));
        if(!variants.has(index)){
          const g=new T.BufferGeometry();
          g.attributes={...attrs};g.setIndex(index);
          const first=variants.values().next().value;
          if(first){g.boundingBox=first.boundingBox;g.boundingSphere=first.boundingSphere}
          else {g.computeBoundingBox();g.computeBoundingSphere()}
          variants.set(index,g)
        }
        return variants.get(index)
     });
     return {node,mat:materials[mid],tag,lod}
   });
   const asset={parts,groups:data.groups,counts:data.triangles,links:data.links,mirrors:data.mirrors,source:data.source};
   rb14Assets.set(key,asset);
   return asset
 })();
 rb14Pending.set(key,request);
 try{return await request}finally{rb14Pending.delete(key)}
}
function rb14Views(){
 return [
  [-2.27,.229,34.7,0,.425,-.71],[-1.571,.117,34.2,0,.49,-.254],[.86,.235,34.4,0,.48,.17],
  [Math.PI,.145,16.9,0,.41,-2.13],[-1.844,.185,10.12,-.78,.345,-1.78],[-2.17,.322,13,-.5,.476,-.37],
  [-1.147,.295,11.6,-.14,.719,.05],[-.008,.379,39.5,0,.599,-.622],[.001,.20,16.4,0,.58,1.96],
  [1.515,.17,17.2,.185,.54,.347],[Math.PI,1.557,57.6,0,.398,-.255],
  [2.863,.341,12.9,.047,.222,-2.595],[.44,.26,10.4,.04,.843,2.073],
  [-2.52,.179,7.75,-.059,.793,-.251],[.278,.143,6.74,0,.44,2.35],
  [-2.281,.299,9.56,-.8475,.335,-1.799],[-1.97,.233,6.81,-.747,.335,-1.775],
  [-1.062,.27,10.38,-.7975,.335,1.805],[1.571,.117,34.2,0,.49,-.254]
 ]
}
// Cameras are anchored at the two measured mirror meshes. Render the visible
// face on each side, alternating when both mirrors are within the frustum.
function rb14Mirrors(body,positions){
 const back=new THREE.PerspectiveCamera(30,2.66,.045,1200),up=vec(),target=vec();
 let sequence=0;
 const screens=[-1,1].map(side=>{
   const screen=body.getObjectByName('RB14Mirror'+side);
   const point=vec().fromArray(positions['Mirror '+(side<0?'L':'R')]);
   const rt=new THREE.WebGLRenderTarget(384,144,{type:hdr,depthBuffer:true});
   // Allocate the two small framebuffers during loading, outside the race.
   renderer.initRenderTarget?.(rt);
   const feed=new THREE.MeshBasicMaterial({map:rt.texture,side:THREE.DoubleSide,toneMapped:false});
   return {side,screen,rt,feed,point,chrome:screen.material}
 });
 return (active,force,cycle=2,defer=false)=>{
   let mask=0;
   for(const [i,m] of screens.entries()){
     m.screen.material=active?m.feed:m.chrome;
     if(active&&visibleMirror(m.screen))mask|=1<<i
   }
   if(!mask||!force&&(defer||frame%(quality?cycle:4)))return;
   const previous=renderer.getRenderTarget(),shadows=renderer.shadowMap.needsUpdate;
   renderer.shadowMap.needsUpdate=false;
   body.updateWorldMatrix(true,false);
   for(const m of screens)m.screen.visible=false;
   car.reflectionDetail(true);
   try{
     const matrix=body.matrixWorld,which=mask===3&&!force?1<<(sequence++%2):mask;
     for(const [i,m] of screens.entries()){
       if(!(which&(1<<i)))continue;
       back.position.copy(m.point).applyMatrix4(matrix);
       back.up.copy(up.set(0,1,0).transformDirection(matrix));
       back.lookAt(target.set(m.side*3.14,.46,6.03).applyMatrix4(matrix));
       renderer.setRenderTarget(m.rt);renderer.render(scene,back)
     }
   }finally{
     for(const m of screens)m.screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(previous)
   }
 }
}
