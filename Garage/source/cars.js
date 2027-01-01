// key, source, display, year, wheelbase reference coordinates in file, scale, steering wheel z/y
const additions=[
 ['w17','mercedes_w17_detail','MERCEDES • W17  63',2026,1.615316,-1.784914,1,.585,.597],
 ['mac26','cadillac_mac26_detail','CADILLAC • MAC-26  11',2026,1.700035,-1.700035,1,.622691,.65905],
 ['w14','mercedes_w14_detail','MERCEDES • W14  44',2023,1.995634,-1.594779,1,.856494,.536817],
 ['e20','lotus_e20','LOTUS • E20',2012,1.486,-1.762,1,.56,.56],
 ['sf26','ferrari_sf26_44','FERRARI • SF-26  44',2026,1.521979,-2.010998,1,.452,.6668],
 ['rb22','rb22_03','RED BULL • RB22  3',2026,1.70,-1.70,1,.679,.613],
 ['r26','audi_r26','AUDI • R26 BERLIN',2026,1.7,-1.7,1,.635,.605],
 ['r26-27','audi_r26_27','AUDI • R26  27',2026,1.7,-1.7,1,.635,.645],
 ['amr26','aston_martin_amr26_14','ASTON MARTIN • AMR26  14',2026,1.479064,-1.919903,1,.45,.62496],
 ['rb14','rb14_33','RED BULL RB14 · 33',2018,1.775,-1.775,1,.679,.613],
 ['rb14d','rb14_03','RED BULL RB14 DISRUPTOBULL · 3',2018,1.775,-1.775,1,.679,.613]
];
const importsPending=new Map();
window.__vdCarData=(key,data)=>importsPending.get(key)?.(data);
function getGLB(id){
 return new Promise((resolve,reject)=>{
  const script=document.createElement('script');
  importsPending.set(id,data=>{
   try{resolve(Uint8Array.fromBase64?Uint8Array.fromBase64(data).buffer:Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer)}
   catch(e){reject(e)}
  });
  script.src=(/\/Play\//.test(location.pathname)?'../':'')+'Garage/data/'+id+'.js';
  script.onload=script.onerror=()=>{script.remove();importsPending.delete(id);reject(Error('Missing '+id))};
  document.head.append(script);
 })
}
function importedCar(spec){
 if(spec[0]==='amr26')return makeAMR26(spec);
 if(spec[0]==='sf26')return makeSF26();
 if(spec[0]==='w17')return makeW17();
 if(spec[0]==='mac26'&&spec[1]==='cadillac_mac26_detail')return makeMAC26();
 if(spec[0]==='w14')return makeW14();
 if(rb14Key(spec[0]))return makeRB14(spec[0]);
 if(spec[0]==='rb22')return makeRB22();
 if(audiKey(spec[0]))return makeAudi(spec);
 const [key,file,label,year,front,rear,scale,sw,sy]=spec,T=THREE;
 const root=new T.Group(),body=new T.Group(),rack=new T.Group(),wheels=[];
 root.name=label;root.add(body);body.add(rack);
 const shift=(front+rear)*scale/2-.10;
 const ground={'w14-original':.036,w14:.036,e20:-.001,w17:-.044,mac26:-.040,sf26:-.027,rb22:-.032}[key];
 const eyeZ=shift-sw*scale+.277,eyeY=(sy-ground)*scale+.174;
 rack.position.set(0,(sy-ground)*scale,shift-sw*scale);
 const note=document.createElement('div');
 note.style.cssText='position:fixed;top:20%;left:50%;transform:translateX(-50%);padding:12px 18px;color:white;background:#10151ded;font:600 13px system-ui;z-index:50;border-radius:5px;pointer-events:none';
 note.textContent=label+' · LOADING';document.body.append(note);
 const hubs=['FL','FR','RL','RR'].map(tag=>{
   const pivot=new T.Group(),spin=new T.Group();
   spin.name='Spin'+tag;pivot.add(spin);body.add(pivot);
   return {pivot,spin};
 });
 const result={root,body,eyeZ,eyeY,update(dt,s){
   note.hidden=!root.parent||result.ready;
   body.rotation.set(s.pitch||0,0,s.roll||0);
   rack.rotation.z=-1.4*Math.atan(6.57*s.steer);
   for(const w of wheels){
    w.pivot.rotation.y=w.front?-Math.atan(Math.tan(s.steer)/(1-w.pivot.position.x*Math.tan(s.steer)/((front-rear)*scale))):0;
    w.spin.rotation.x=s.started?(w.spin.rotation.x-dt*(s.speed-s.yawRate*w.pivot.position.x)/w.radius)%(2*Math.PI):0;
   }
 }};
 (async()=>{
 const model=(await new VDGLTF.GLTFLoader().parseAsync(await getGLB(file),'')).scene;
 model.updateMatrixWorld(true);
 const transform=new T.Matrix4().makeScale(-scale,scale,-scale).setPosition(0,-ground*scale,shift);
 const groups=Array.from({length:4},()=>({parts:[],bounds:new T.Box3()}));
 model.traverse(o=>{
  if(!o.isMesh)return;
  const mat=o.material,n=mat.name;
  if(/blur/i.test(n))return;
  const g=o.geometry.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(transform,o.matrixWorld));
  g.computeBoundingBox();
  const a=g.boundingBox,center=a.getCenter(new T.Vector3());
  const wheel=/tyre|sidewall|tread|wheel_hub|discs|lr2_wheel|^BRAKE\.|_RIMS|^Material_(97|102|105)$|^brakes_in/i.test(n);
  function part(geo,parent){
   const m=new T.Mesh(geo,mat);m.name=n;m.castShadow=!mat.transparent;m.receiveShadow=true;
   if(mat.transparent){mat.depthWrite=false;m.renderOrder=2}
   parent.add(m);
  }
  if(!wheel){
   const attached=a.min.x>-.19&&a.max.x<.19&&Math.abs(center.z-rack.position.z)<.1&&Math.abs(center.y-rack.position.y)<.13&&a.max.z-a.min.z<.21;
   if(attached){g.translate(...rack.position.clone().negate().toArray());part(g,rack)}
   else part(g,body);
   return;
  }
  const pos=g.attributes.position,idx=g.index?.array,lists=[[],[],[],[]];
  for(let j=0;j<(idx?idx.length:pos.count);j+=3){
   const k=idx?idx[j]:j;
   lists[(pos.getX(k)>0?1:0)+(pos.getZ(k)>0?2:0)].push(k,idx?idx[j+1]:j+1,idx?idx[j+2]:j+2);
  }
  lists.forEach((list,i)=>{
   if(!list.length)return;
   const group=groups[i];
   if(/tread|sidewall|^Material_97$/i.test(n))for(const k of list)group.bounds.expandByPoint(new T.Vector3().fromBufferAttribute(pos,k));
   const geo=new T.BufferGeometry();geo.attributes={...g.attributes};geo.setIndex(list);
   group.parts.push({part,geo,brake:n==='brakes_in'});
  });
 });
 for(const [i,group] of groups.entries()){
  if(group.bounds.isEmpty())throw Error('Wheel '+i);
  const {pivot,spin}=hubs[i],offset=new T.Group();
  group.bounds.getCenter(pivot.position);
  spin.add(offset);offset.position.copy(pivot.position).negate();
  for(const p of group.parts){
   if(p.brake){const hub=new T.Group();hub.position.copy(offset.position);pivot.add(hub);p.part(p.geo,hub)}
   else p.part(p.geo,offset);
  }
  wheels.push({pivot,spin,front:i<2,radius:group.bounds.getSize(new T.Vector3()).z/2});
 }
 result.ready=true;note.remove();snap=dirty=true;
 })().catch(e=>{note.textContent=label+' · LOAD FAILED';console.error(label,e)});
 return result;
}
