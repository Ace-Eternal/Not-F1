// MAC-26 · 11 号，原车作者 Dave Love SketchFab，CC BY 4.0。详见 MAC26/CREDITS.md。
const mac26Contact={x:.734013,z:1.700035,r:.354,width:.413944,front:{x:.772688,z:-1.700035,r:.354,width:.331460}};
const mac26Link=/^#mac26(?:-(inspect|cockpit|pit|wing|tyre|driver|tail|studio|right|wheel|left|top|dash))?$/.exec(location.hash);
const mac26Active=()=>carKeys[selection]==='mac26';
let mac26Asset,mac26Loading;
const mac26Track={value:1};
async function prepareMAC26(){
 if(mac26Asset)return mac26Asset;
 if(mac26Loading)return mac26Loading;
 const request=(async()=>{
   const id='cadillac_mac26_detail';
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
      if(m.name==='Windscreen'){
        Object.assign(opt,{transparent:true,opacity:.32,depthWrite:false})
      }else if(m.name==='gm_cadillac_decals_03'||m.name==='gm_cadillac_sw_decals_22'){
        Object.assign(opt,{transparent:true,depthWrite:false,alphaTest:.015,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2})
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
      const family=m.name.startsWith('gm_cadillac_paint')?'body':m.name==='Slick'||m.name==='Sidewall'?'tyre':['Forged','Bead','Rim gloss','Woven','Carbon'].includes(m.name)?'dark':'other';
      mat.customProgramCacheKey=()=>'MAC26_11_'+family;
      mat.onBeforeCompile=shader=>{
        shader.uniforms.gridPass=mac26Track;
        shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
        shader.fragmentShader='uniform float gridPass; varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>','#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=cavity; reflectedLight.indirectSpecular*=mix(.15,1.,cavity); reflectedLight.directDiffuse*=mix(.6,1.,cavity);')
        const finish=family==='body'?1:family==='dark'?2:family==='tyre'?3:0;
        shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
           #include <map_fragment>
           #if ${finish} == 1
              float shadowPaint=1.0-smoothstep(.01,.107,max(diffuseColor.r,diffuseColor.g));
              diffuseColor.rgb+=shadowPaint*vec3(.0026,.0028,.0031)*(.38+.62*gridPass);
           #endif
        `).replace('#include <opaque_fragment>',`
           vec3 ref=reflect(-normalize(vViewPosition),normal);
           vec3 wr=normalize((vec4(ref,0.)*viewMatrix).xyz);
           float catchLight=smoothstep(.02,.17,wr.y)*(1.-smoothstep(.19,.68,wr.y));
           float fres=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),3.);
           #if ${finish} == 1
             outgoingLight+=gridPass*cavity*(vec3(.0046,.0054,.0063)+vec3(.059,.063,.072)*catchLight*(.56+fres));
           #elif ${finish} == 2
             outgoingLight+=gridPass*cavity*(vec3(.006,.007,.009)+vec3(.025,.029,.037)*catchLight*(.47+fres));
           #elif ${finish} == 3
             outgoingLight+=gridPass*cavity*vec3(.008,.009,.011)*(.67+fres*1.45+catchLight);
           #endif
           #include <opaque_fragment>
        `);
      };
      if(m.name==='gm_cadillac_paint_02'||m.name==='gm_cadillac_decals_03')mat.envMapIntensity=1.05;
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
       if(!variants.has(start)){
         const g=new T.BufferGeometry();g.attributes={...geometry.attributes};
         g.boundingSphere=geometry.boundingSphere;g.boundingBox=geometry.boundingBox;
         g.setIndex(new T.BufferAttribute(new Index(raw,base+start,len/Index.BYTES_PER_ELEMENT),1));variants.set(start,g)
       }
       return variants.get(start)
     });
     return {node,mat:materials[mid],tag,lod}
   });
   return mac26Asset={parts,groups:data.groups,counts:data.triangles};
 })();
 mac26Loading=request;
 try{return await request}finally{mac26Loading=null}
}
function mac26Views(){
 // 前十八个镜头保持项目细节键位。其余镜头用于两侧油漆与中线对照。
 return [[-2.29,.234,33.5,0,.44,-.72],[-1.571,.087,34.8,0,.54,-.26],[.812,.242,34.2,0,.48,.28],
 [Math.PI,.148,21.9,0,.421,-2.014],[-1.875,.172,9.2,-.773,.36,-1.70],[-2.199,.32,12.8,-.483,.484,-.31],
 [-1.17,.39,12,-.129,.748,-.183],[-.016,.87,5.38,0,.677,-.619],[-.21,.18,13.6,0,.526,2.219],
 [1.48,.18,18.9,.233,.566,.199],[Math.PI,1.561,54.4,0,.39,-.27],
 [2.86,.42,12.7,0,.251,-2.68],[.39,.265,10.94,0,.834,2.185],
 [-2.454,.179,8.43,-.117,.839,-.292],[.291,.19,6.94,0,.54,2.157],
 [-2.273,.306,9.8,-.773,.354,-1.70],[-2.07,.28,5.9,-.851,.368,-1.71],[-1.038,.27,10.2,-.734,.354,1.70],
 [2.29,.234,33.5,0,.44,-.72],[1.571,.087,34.8,0,.54,-.26]]
}
function mac26Display(){
 const c=document.createElement('canvas');c.width=544;c.height=308;
 const g=c.getContext('2d'),map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='MAC26 · live LCD';
 let last=-1,gear=-3;
 function draw(s,t){
  if(gear===s.gear&&t>=last&&t-last<.041)return;
  gear=s.gear;last=t;
  g.textAlign='center';g.textBaseline='middle';
  const text=(a,x,y,n,k='#f3fbff')=>{g.font='bold '+n+'px Arial';g.fillStyle=k;g.fillText(a,x,y)};
  const bar=(x,y,w,h,k)=>{g.fillStyle=k;g.fillRect(x,y,w,h)};
  const orange='#ff3549',green='#d9fc59',blue='#52d3ff';
  bar(0,0,544,308,'#06090e');bar(0,0,544,42,'#22292e');
  text('MAC-26',67,22,27);text('CAR  11',469,22,23);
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
function mac26Mirrors(body,x,y,z){
 const up=vec(),target=vec(),pos=vec();
 let frameNo=0;
 const screens=[-1,1].map(side=>{
  const screen=body.getObjectByName('MAC26Mirror'+side);
  // 根据各自镜面中心与法向，反射从驾驶员眼点入射的光线。
  const normal=vec().set(side<0?.355950653:-.355950600,side<0?-.000181339:-.000180560,side<0?.934504735:.934504756).normalize();
  const direction=vec().set(side*x,y-.822,z+.175).normalize().reflect(normal);
  const back=new THREE.PerspectiveCamera(19.5,3.69,.041,1200);
  const rt=new THREE.WebGLRenderTarget(384,104,{type:hdr,depthBuffer:true});
  const feed=new THREE.MeshBasicMaterial({map:rt.texture,side:THREE.DoubleSide,toneMapped:false});
  return {side,screen,rt,feed,back,direction,chrome:screen.material}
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
      const {back,direction}=m;
      back.position.copy(pos.set(m.side*x,y,z).applyMatrix4(matrix));
      back.up.copy(up.set(0,1,0).transformDirection(matrix));
      back.lookAt(target.copy(direction).transformDirection(matrix).add(back.position));
      renderer.setRenderTarget(m.rt);renderer.render(scene,back)
    }
   }finally{
     for(const m of screens)m.screen.visible=true;
     car.reflectionDetail(false);renderer.shadowMap.needsUpdate=shadows;renderer.setRenderTarget(previous)
   }
 }
}
