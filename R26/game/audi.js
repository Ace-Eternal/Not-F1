// 2026 Audi R26, Dave Love SketchFab, CC BY 4.0. See Garage/CREDITS.md.
// R26 Studio supplies the native pivots, material groups and the two body variants.
const audiKey=k=>k==='r26'||k==='r26-27';
const audiAssets=new Map(),audiLoading=new Map();
function prepareAudi(key){
 if(!audiKey(key)||audiAssets.has(key))return Promise.resolve();
 if(audiLoading.has(key))return audiLoading.get(key);
 const request=(async()=>{
   const id=key==='r26'?'audi_r26':'audi_r26_27';
   const packed=await getGLB(id);
   const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
   const size=new DataView(raw).getUint32(0,true),base=(size+7)&~3;
   const data=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,size)));
   const T=THREE,loader=new T.TextureLoader();
   const textures=await Promise.all(data.maps.map(async([offset,len])=>{
      const url=URL.createObjectURL(new Blob([new Uint8Array(raw,base+offset,len)],{type:'image/webp'}));
      try{
        const map=await loader.loadAsync(url);
        map.flipY=false;map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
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
        opt.alphaTest=.32;opt.polygonOffset=true;opt.polygonOffsetFactor=-1;opt.polygonOffsetUnits=-1
      }
      if(m.name==='Windscreen')Object.assign(opt,{transparent:true,opacity:.215,depthWrite:false});
      if(m.emissiveFactor){
        opt.emissive=new T.Color().fromArray(m.emissiveFactor);
        opt.emissiveIntensity=m.extensions?.KHR_materials_emissive_strength?.emissiveStrength??1
      }
      if(clear?.clearcoatFactor>.18)Object.assign(opt,{clearcoat:clear.clearcoatFactor,clearcoatRoughness:.235});
      const mat=opt.clearcoat?new T.MeshPhysicalMaterial(opt):new T.MeshStandardMaterial(opt);
      mat.name=m.name;
      mat.onBeforeCompile=shader=>{
        shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
          .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
        shader.fragmentShader='varying float cavity;\n'+shader.fragmentShader
          .replace('#include <aomap_fragment>','#include <aomap_fragment>\n reflectedLight.indirectDiffuse*=cavity; reflectedLight.indirectSpecular*=mix(.15,1.,cavity); reflectedLight.directDiffuse*=mix(.6,1.,cavity);')
      };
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
   audiAssets.set(key,{parts,groups:data.groups,counts:data.triangles});
 })().finally(()=>audiLoading.delete(key));
 audiLoading.set(key,request);
 return request
}
function audiViews(key){
 const h=key==='r26'?.605:.645;
 return [[2.40,.328,35.6,0,.397,-.796],[-1.571,.103,35.7,0,.472,-.235],
  [-.862,.269,36.6,0,.415,.312],[Math.PI,.217,21.2,0,.46,-1.8],
  [-1.995,.17,11.6,-.803,.349,-1.70],[-2.23,.25,10.5,-.46,.555,-.517],
  [-1.13,.316,11.6,-.147,.724,.167],[-.027,.90,5.36,0,h,-.63],
  [.042,.141,17.5,0,.55,1.903],[1.44,.13,17,.2,.535,.604],[Math.PI,1.561,58,0,.37,-.248],
  [2.71,.439,13.5,.07,.227,-2.601],[.415,.335,11.4,.024,.821,2.1]]
}
function audiDisplay(race){
 const c=document.createElement('canvas');c.width=544;c.height=308;
 const g=c.getContext('2d'),map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='Audi R26 · live LCD';
 let last=-1,gear=-3;
 function draw(s,t){
  if(gear===s.gear&&t>=last&&t-last<.041)return;
  gear=s.gear;last=t;
  g.textAlign='center';g.textBaseline='middle';
  const text=(a,x,y,n,k='#f3fbff')=>{g.font='bold '+n+'px Arial';g.fillStyle=k;g.fillText(a,x,y)};
  const bar=(x,y,w,h,k)=>{g.fillStyle=k;g.fillRect(x,y,w,h)};
  const orange='#ff3f14',green='#37fbb0',blue='#52d3ff';
  bar(0,0,544,308,'#06090e');bar(0,0,544,42,orange);
  text('R26',48,22,29);text(race?'27   HUL':'BERLIN',465,22,23);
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
function makeAudi(spec,remote=false){
 const key=spec[0],race=key==='r26-27',T=THREE,asset=audiAssets.get(key),rig={};
 if(!asset)throw Error('Audi geometry not ready: '+key);
 for(const [name,[parent,position]] of Object.entries(asset.groups)){
   const o=rig[name]=new T.Group();o.position.fromArray(position);o.name=name;
   if(parent)rig[parent].add(o)
 }
 const root=rig.R26,body=rig.Chassis,rack=rig.Steering;
 root.name=spec[2];rack.name='Rack';
 const lcd=remote?null:audiDisplay(race),items=[],rain=[],screens=[];
 for(const {node,tag,mat,lod} of asset.parts){
   if(remote&&node==='Steering')continue;
   const material=tag==='LCD'?lcd.mat:mat.name==='Lamp'?mat.clone():mat;
   const m=new T.Mesh(lod[0],material);
   m.name=tag||node+' · '+mat.name;m.receiveShadow=true;
   m.castShadow=!remote&&!material.transparent&&!material.alphaTest&&node!=='Steering';
   if(mat.name==='Lamp')rain.push(material);
   if(tag.startsWith('Mirror ')){
     m.name='AudiMirror'+(tag.endsWith('L')?-1:1);screens.push(m);m.castShadow=false
   }
   rig[node].add(m);items.push({m,lod})
 }
 const contact=tex(256,512,(c,w,h)=>{
   function patch(x,z,a,b,amount){
     c.save();c.translate(w/2+x*90,h/2+z*74);c.scale(90*a,74*b);
     const shadow=c.createRadialGradient(0,0,.07,0,0,1);
     shadow.addColorStop(0,'rgba(0,0,0,'+amount+')');shadow.addColorStop(1,'rgba(0,0,0,0)');
     c.fillStyle=shadow;c.fillRect(-1,-1,2,2);c.restore()
   }
   patch(0,.2,1.14,2.67,.88);patch(0,-1.6,.5,1.84,.54);patch(0,-2.54,1.14,.56,.68);
   for(const k of [-1,1])for(const j of [-1,1])patch(.79*k,1.70*j,.36,.4,.96)
 });
 const ao=new T.Mesh(new T.PlaneGeometry(256/90,512/74),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-2}));
 ao.name='Ground contact';ao.rotation.x=-Math.PI/2;ao.position.y=.012;root.add(ao);
 const mirrors=!remote&&screens.length===2?audiMirrors(body,race?.581:.546,race?.774:.735,race?-.56:-.50):null;
 const pilot=(garage[carKeys.indexOf("rb20")]??=makeRB20()).driverKit(body,rack,remote);
 const wheels=['FL','FR','RL','RR'].map(t=>({front:t[0]==='F',hub:rig['King'+t],spin:rig['Spin'+t]}));
 let level=0;
 function showLevel(n){
   for(const {m,lod} of items)m.geometry=lod[n]
 }
 function update(dt,s,t){
   const inspecting=!remote&&options.inspect,fp=!remote&&!inspecting&&options.view===1;
   const next=remote?0:inspecting?2:options.view===2&&camera.position.distanceTo(root.position)>17||quality===0&&!fp?0:1;
   if(level!==next){level=next;showLevel(level)}
   body.rotation.set(clamp(s.pitch,-.014,.013),0,clamp(s.roll,-.021,.021));
   body.position.y=clamp(s.heave,-.018,.026);
   const steer=Math.tan(s.steer);
   for(const {hub,spin,front} of wheels){
     const x=hub.position.x,a=front?Math.atan(steer/(1-x*steer/3.4)):0;
     hub.rotation.y=-a;
     const velocity=(s.speed-x*s.yawRate)/Math.cos(a)*(front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
     spin.rotation.x=s.started&&!inspecting?(spin.rotation.x-dt*velocity/.354)%(2*Math.PI):0;
   }
   rack.rotation.z=-1.4*Math.atan(6.57*s.steer);
   rig['Front flap L'].rotation.x=rig['Front flap R'].rotation.x=s.drs*(race?.08726646:.1841329);
   rig['Rear flap'].rotation.x=s.drs*.211184;
   for(const lamp of rain)lamp.emissiveIntensity=inspecting?1.6:s.brake>.10?4.3:.83+.79*Math.cos(t*14);
   if(fp||inspecting)lcd.draw(s,t);
   pilot.pose(dt,s,fp,inspecting);
   ao.visible=remote||!s.pit?.service
 }
 return {root,body,ready:true,rig,eyeZ:-.259,eyeY:race?.802:.777,update,mirrors,
  reflectionDetail:enabled=>showLevel(enabled?0:level),opponent:()=>makeAudi(spec,true)}
}
function audiMirrors(body,x,y,z){
 const back=new THREE.PerspectiveCamera(28,2.66,.041,1200),up=vec(),target=vec(),pos=vec();
 let frameNo=0;
 const screens=[-1,1].map(side=>{
  const screen=body.getObjectByName('AudiMirror'+side);
  const rt=new THREE.WebGLRenderTarget(256,96,{type:hdr,depthBuffer:true});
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
let audiSwitching=false;
async function selectAudi(key){
 const banner=document.createElement('div');
 banner.style.cssText='position:fixed;z-index:150;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#10151def;font:600 13px system-ui;border-radius:6px;pointer-events:none';
 banner.textContent='AUDI R26  ·  LOADING';document.body.append(banner);
 audiSwitching=true;
 try{await prepareAudi(key);banner.remove();return true}
 catch(error){
   banner.textContent='Audi R26 · Check Garage/data';console.error(error);
   setTimeout(()=>banner.remove(),5000);return false
 }finally{audiSwitching=false}
}
