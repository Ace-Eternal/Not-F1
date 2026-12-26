import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
const $=id=>document.getElementById(id),V=(...a)=>new T.Vector3(...a),v=a=>V(...a)
const shots=[
// Key, Chinese label, camera position, target, horizontal field of view at 2:1
 ['Premiere','全景',[3.536,2.298,-4.377],[0,.164,-.632],55],
 ['Berlin','左前',[-4.64,2.43,-6.61],[0,.42,-.62],36.5],
 ['Stage','低机位',[5.26,.633,-4.18],[0,.45,-.557],49],
 ['Profile','侧面',[-10,.59,-.24],[0,.59,-.24],34],
 ['Front','正面',[0,1.28,-7.25],[0,.399,-.9],32],
 ['Plan','俯视',[.00001,10,-.241],[0,0,-.241],34],
 ['Rear','后侧',[-4.2,2.16,5.55],[0,.36,.37],42],
 ['Tail','车尾',[0,.59,9],[0,.59,1],20],
 ['Blade','前翼',[.763,.522,-3.505],[.163,.264,-2.613],44],
 ['Inlet','侧箱',[-1.51,.83,-1.962],[-.405,.582,-.346],34],
 ['Intake','发动机盖',[-1.22,1.29,.991],[-.157,.72,.366],41],
 ['Wheel','轮组',[-2.24,.47,-2.023],[-.83,.353,-1.7],52],
 ['Cockpit','座舱',[-.79,1.76,.29],[-.045,.55,-.372],48],
 ['Pilot','车手视角',[0,.801,-.118],[0,.602,-.817],90],
 ['HUD','方向盘',[0,.714,-.252],[0,.61,-.595],59],
 ['Wing','尾翼',[.946,1.76,3.888],[0,.732,2.112],42]]
const photo=$('photo'),stage=$('stage'),pan=$('parameters'),main=document.querySelector('main')
let shot=0,edition=0,three=false,loading=false,model,renderer,scene,camera,orbit,dirty=false,zoom=1,offset=[0,0],drag=null,active=-1
const controlValues=[$('steer'),$('roll'),$('aero')],next=()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
let labels=[]
for(let [i,[key,label]] of shots.entries()){
 let btn=document.createElement('button');btn.textContent=label;btn.addEventListener('click',()=>go(i));$('views').append(btn);labels.push(btn)
}
function position(){
 photo.style.transform='translate('+offset[0]+'px,'+offset[1]+'px) scale('+zoom+')'
 photo.style.cursor=zoom>1?'grab':'zoom-in'
}
function magnify(z,x,y){
 const before=zoom;zoom=T.MathUtils.clamp(z,1,6)
 offset=zoom===1?[0,0]:[x-(x-offset[0])*zoom/before,y-(y-offset[1])*zoom/before];position()
}
function bounded(){
 offset[0]=T.MathUtils.clamp(offset[0],-main.clientWidth*(zoom-1)/2,main.clientWidth*(zoom-1)/2)
 offset[1]=T.MathUtils.clamp(offset[1],-main.clientHeight*(zoom-1)/2,main.clientHeight*(zoom-1)/2)
 position()
}
photo.onpointerdown=e=>{photo.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,...offset]}
photo.onpointermove=e=>{if(!drag||zoom<=1)return;offset=[drag[2]+e.clientX-drag[0],drag[3]+e.clientY-drag[1]];bounded()}
photo.onpointerup=e=>{
 if(!drag)return
 if(Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<4){
  magnify(zoom===1?2.25:1,e.clientX-main.clientWidth/2,e.clientY-main.getBoundingClientRect().top-main.clientHeight/2)
 }else if(zoom===1&&Math.abs(e.clientX-drag[0])>50)go(shot+Math.sign(drag[0]-e.clientX))
 drag=null
}
photo.onpointercancel=()=>drag=null
photo.addEventListener('wheel',e=>{
 e.preventDefault();magnify(zoom*Math.exp(-e.deltaY*.0025),e.clientX-main.clientWidth/2,e.clientY-main.getBoundingClientRect().top-main.clientHeight/2);bounded()
},{passive:false})
function show(){
 const [k,title]=shots[shot]
 let n=String(shot+1).padStart(2,'0')
 $('tag').textContent=(three?'3D':'CYCLES')+'    /    '+(edition?'27  HÜLKENBERG':'R26  BERLIN')+'    /    '+title
 $('hint').textContent=three?'左键旋转 · 右键平移 · 滚轮缩放':'点击放大 · 方向键切换机位'
 $('count').innerHTML='<strong>'+n+'</strong> / '+shots.length
 for(let i=0;i<labels.length;i++)labels[i].setAttribute('aria-pressed',String(i===shot))
 labels[shot].scrollIntoView({block:'nearest',inline:'nearest'})
 $('launch').setAttribute('aria-pressed',String(edition===0));$('race').setAttribute('aria-pressed',String(edition===1))
 $('mode').querySelector('span').textContent=three?'查看渲染图':'查看 3D'
 $('tune').hidden=!three
 if(!three)pan.hidden=true
 stage.hidden=!three;photo.hidden=three
 if(!three){
   zoom=1;offset=[0,0];position()
   photo.src='data:image/jpeg;base64,'+($('img'+edition+k)||$('img'+edition+'Premiere')).textContent.trim()
   photo.alt=(edition?'27 号车':'柏林发布版')+' · '+title
 }else reframe()
}
function go(i){if(loading)return;shot=(i+shots.length)%shots.length;show()}
function invalidate(){
 if(!three||dirty)return
 dirty=true;requestAnimationFrame(()=>{dirty=false;if(three)renderer.render(scene,camera)})
}
function reframe(){
 const [,label,loc,target,fov]=shots[shot],w=main.clientWidth,h=main.clientHeight
 camera.aspect=w/h
 let l=v(loc),q=v(target)
 if(shot===14&&edition)q.y+=.04
 if(shot===5){l.set(-.00001,l.y,l.z);camera.up.set(0,0,-1)}
 else camera.up.set(0,1,0)
 let lens=2*Math.atan(Math.tan(fov*Math.PI/360)/Math.min(w/h,2))*180/Math.PI
 if(shot===5){
   // Place the nose to screen left just as in the plan render.
   camera.up.set(1,0,0)
 }
 if(lens>92){l.sub(q).multiplyScalar(Math.tan(lens*Math.PI/360)/Math.tan(46*Math.PI/180)).add(q);lens=92}
 camera.fov=lens;camera.position.copy(l);camera.lookAt(q);camera.updateProjectionMatrix()
 if(orbit)orbit.dispose()
 orbit=new OrbitControls(camera,stage)
 orbit.target.copy(q);orbit.minDistance=.052;orbit.maxDistance=23;orbit.zoomSpeed=1.22;orbit.rotateSpeed=.62;orbit.zoomToCursor=true
 orbit.update();orbit.addEventListener('change',invalidate)
 renderer.setSize(w,h,false);invalidate()
}
function lights(){
 const room=new T.Scene()
 room.background=new T.Color(.044,.045,.06)
 function box(p,w,h,power,col=0xffffff){
   const geometry=new T.PlaneGeometry(w,h)
   const mat=new T.MeshBasicMaterial({side:T.DoubleSide,color:new T.Color(col).multiplyScalar(power)})
   const m=new T.Mesh(geometry,mat)
   m.position.copy(v(p));m.lookAt(0,0,0);room.add(m)
 }
 box([0,4,0],2.8,7.4,2.8,0xeff3ff)
 box([-4,2,0],7.5,.96,8.5,0xe8f2ff);box([4,2,0],7.2,.56,10)
 box([3,.4,1],.43,4,2.3);box([-3,.56,-1],.5,4,2.2)
 box([.06,1.41,5],5.4,.59,6.8,0xffe8db);box([0,2.13,-4],5.2,.45,7.8)
 box([.15,.01,-4],5.75,.18,3.6)
 const gen=new T.PMREMGenerator(renderer),env=gen.fromScene(room,.025,.1,30,{size:256})
 scene.environment=env.texture;scene.environmentIntensity=.631
 gen.dispose();room.children.forEach(o=>{o.material.dispose();o.geometry.dispose()})
 const key=new T.DirectionalLight(0xf1f4ff,1.36);key.position.set(-1.5,5.6,-1.5)
 key.castShadow=true;key.shadow.mapSize.set(2048,2048)
 Object.assign(key.shadow.camera,{left:-3.33,right:3.33,bottom:-3.33,top:3.33,near:.3,far:13})
 key.shadow.camera.updateProjectionMatrix();key.shadow.bias=-.00018;key.shadow.normalBias=.002
 scene.add(key,new T.HemisphereLight(0xc8d5ff,0x4d3f36,.387))
 const spot=new T.DirectionalLight(0xffe0c8,1.29);spot.position.set(2,1,4);scene.add(spot)
 const plane=new T.Mesh(new T.PlaneGeometry(35,35),new T.ShadowMaterial({opacity:.17}))
 plane.receiveShadow=true;plane.rotation.x=-Math.PI/2;plane.position.y=-.002;scene.add(plane)
 const c=document.createElement('canvas');c.width=1024;c.height=2048
 const ctx=c.getContext('2d')
 function ellipse(x,z,sx,sz,opacity){
   ctx.save();ctx.translate(512+192*x,1024+192*z);ctx.scale(sx*192,sz*192)
   const g=ctx.createRadialGradient(0,0,.08,0,0,1);g.addColorStop(0,'rgba(0,0,0,'+opacity+')');g.addColorStop(1,'transparent')
   ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore()
 }
 ellipse(0,0,1.65,3.7,.84);ellipse(0,.12,1.13,2.71,.94);ellipse(0,-2.54,1.34,.57,.85);ellipse(0,-1.55,.54,1.46,.65)
 for(let s of [-1,1])for(let a of [-1,1]){
    ellipse(s*.78,a*1.7,.44,.54,.86);ellipse(s*.78,a*1.7,.31,.24,1)
 }
 const tex=new T.CanvasTexture(c)
 const ground=new T.Mesh(new T.PlaneGeometry(1024/192,2048/192),new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,toneMapped:false}))
 ground.rotation.x=-Math.PI/2;ground.position.y=-.0007;scene.add(ground)
}
function world(){
 renderer=new T.WebGLRenderer({canvas:stage,alpha:true,antialias:true,powerPreference:'high-performance'})
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.65))
 renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 scene=new T.Scene();camera=new T.PerspectiveCamera(35,1,.009,100)
 lights()
}
function optimise(root){
 // Static meshes that share a pivot may share one draw call. Never batch across a hinge.
 const batches=new Map()
 root.updateMatrixWorld(true)
 root.traverse(o=>{
   if(!o.isMesh)return
   o.castShadow=o.receiveShadow=true
   const m=o.material
   if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
   if(m.transparent&&m.map){
       m.alphaTest=.28;m.transparent=false;m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-1
   }
   if(m.transmission>0){m.transmission=0;m.opacity=.32;m.transparent=true;m.depthWrite=false}
   if(m.name.includes('Deco')||m.name.includes('Carbon'))m.roughness=Math.max(m.roughness,.37)
   if(o.children.length||!o.geometry.index||m.transparent)return
   const k=o.parent.uuid+'-'+o.material.uuid+'-'+Object.keys(o.geometry.attributes).sort().join(',')
   if(!batches.has(k))batches.set(k,[])
   batches.get(k).push(o)
 })
 for(let group of batches.values()){
   if(group.length<2)continue
   const base=group[0],parent=base.parent
   let merged=mergeGeometries(group.map(o=>o.geometry.clone().applyMatrix4(o.matrix)))
   if(!merged)continue
   let item=new T.Mesh(merged,base.material)
   item.castShadow=item.receiveShadow=true
   item.name=base.name
   for(let o of group){parent.remove(o);o.geometry.dispose()}
   parent.add(item)
 }
 return root
}
function dispose(root){
 const textures=new Set()
 root.traverse(o=>{
  if(!o.isMesh)return
  o.geometry.dispose()
  for(let t of Object.values(o.material))if(t?.isTexture)textures.add(t)
  o.material.dispose()
 })
 for(let t of textures){t.dispose()}
}
function apply(){
 let [angle,roll,aero]=controlValues.map(e=>+e.value)
 $('angle').value=angle+'°';$('degrees').value=roll+'°';$('percent').value=aero+'%'
 if(!model)return
 function rot(key,dir,value){
  const ob=model.getObjectByName(key.replaceAll(' ','_'))
  if(!ob)throw Error('Pivot not found: '+key)
  ob.rotation[dir]=T.MathUtils.degToRad(value)
 }
 for(let s of ['L','R']){
  rot('KingF'+s,'y',-angle*(1+angle*(s==='L'?-.00392:.00392)))
  for(let k of ['F','R'])rot('Spin'+k+s,'x',-roll)
  rot('Front flap '+s,'x',aero*(edition?.05:.1055))
 }
 rot('Rear flap','x',aero*.121);rot('Steering','z',-angle*10.45)
 invalidate()
}
async function loadModel(){
 if(loading)return
 loading=true;$('wait').hidden=false
 try{
  await next()
  if(!renderer)world()
  if(active!==edition){
   if(model){scene.remove(model);dispose(model);model=null;active=-1}
   let b64=$('glb'+edition).textContent.trim()
   let bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(b64):Uint8Array.from(atob(b64),c=>c.charCodeAt(0))
   const ds=new DecompressionStream('gzip')
   const raw=await new Response(new Blob([bytes]).stream().pipeThrough(ds)).arrayBuffer()
   const asset=await new GLTFLoader().parseAsync(raw,'')
   model=optimise(asset.scene);scene.add(model);active=edition
  }
  three=true;show();apply()
  renderer.render(scene,camera)
  await next()
 }catch(error){
   console.error(error);three=false;show()
   $('hint').textContent='三维模型未能加载，请使用支持 WebGL 2 的浏览器。'
 }finally{$('wait').hidden=true;loading=false}
}
function variant(i){
 if(loading||edition===i)return
 edition=i
 if(three)loadModel();else show()
}
function mode(){
 if(loading)return
 if(three){three=false;show()}else loadModel()
}
$('launch').onclick=()=>variant(0);$('race').onclick=()=>variant(1)
$('mode').onclick=mode
$('prev').onclick=()=>go(shot-1);$('next').onclick=()=>go(shot+1)
$('home').onclick=()=>go(shot)
$('info').onclick=()=>$('help').showModal()
$('close').onclick=()=>$('help').close()
$('help').onclick=e=>{if(e.target===$('help')&&e.clientX<$('help').getBoundingClientRect().left)$('help').close()}
$('tune').onclick=()=>{pan.hidden=!pan.hidden}
$('zero').onclick=()=>{for(let c of controlValues)c.value=0;apply()}
for(let c of controlValues)c.oninput=apply
$('clean').onclick=$('restore').onclick=()=>{
 $('restore').hidden=!document.body.classList.toggle('clean')
}
$('expand').onclick=async()=>{
 try{
  if(document.fullscreenElement)await document.exitFullscreen()
  else await document.documentElement.requestFullscreen()
 }catch{$('clean').click()}
}
document.addEventListener('keydown',e=>{
 if($('help').open||loading)return
 const k=e.key.toLowerCase()
 if(e.target.matches('input')&&k.startsWith('arrow'))return
 if(k==='arrowleft'||k==='arrowright'){e.preventDefault();go(shot+(k==='arrowleft'?-1:1))}
 if(k==='escape'){if(document.body.classList.contains('clean'))$('clean').click();else pan.hidden=true}
 if(k==='r')go(shot);if(k==='v')mode();if(k==='t'&&three)$('tune').click()
 if(k==='f')$('expand').click();if(k==='h')$('clean').click()
 if(k==='1')variant(0);if(k==='2')variant(1)
})
new ResizeObserver(()=>{if(three)reframe()}).observe(main)
show()
