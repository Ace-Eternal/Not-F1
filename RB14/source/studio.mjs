import * as THREE from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const canvas=document.querySelector('#stage canvas')
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'})
renderer.setPixelRatio(Math.min(2,devicePixelRatio))
renderer.toneMapping=THREE.NeutralToneMapping
renderer.shadowMap.enabled=true
renderer.shadowMap.type=THREE.PCFSoftShadowMap
renderer.shadowMap.autoUpdate=false
const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(29,2,.012,120)
const pmrem=new THREE.PMREMGenerator(renderer),room=new RoomEnvironment()
scene.environment=pmrem.fromScene(room,.03).texture
scene.environmentIntensity=.68
room.dispose();pmrem.dispose()
const control=new OrbitControls(camera,canvas)
control.maxPolarAngle=Math.PI*.496;control.minDistance=.22;control.maxDistance=24
const light=new THREE.DirectionalLight(0xfff7eb,2.05)
light.position.set(-4,8,-2);light.castShadow=true;light.shadow.mapSize.set(2048,2048)
Object.assign(light.shadow.camera,{left:-3.8,right:3.8,top:3.8,bottom:-3.8,near:2,far:16})
light.shadow.camera.updateProjectionMatrix();light.shadow.bias=-.00012;light.shadow.normalBias=.002
scene.add(light)
const bounce=new THREE.DirectionalLight(0xafcbff,1.35)
bounce.position.set(3,2,4);scene.add(bounce)
scene.add(new THREE.HemisphereLight(0xdfeaff,0x645449,1.04))
const soft=new THREE.DirectionalLight(0xffedda,1.3)
soft.position.set(-6,2,2);scene.add(soft)
const floor=new THREE.Mesh(new THREE.PlaneGeometry(160,160),new THREE.MeshStandardMaterial({color:0x21252b,roughness:.76,metalness:.12}))
floor.position.y=-.001;floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor)
const mask=document.createElement('canvas')
mask.width=mask.height=256
const ctx=mask.getContext('2d')
const grad=ctx.createRadialGradient(128,128,0,128,128,128)
for(const [k,v] of [[0,1],[.38,.82],[.68,.36],[1,0]])grad.addColorStop(k,'rgba(0,0,0,'+v+')')
ctx.fillStyle=grad;ctx.fillRect(0,0,256,256)
const shadow=new THREE.CanvasTexture(mask)
function contact(x,z,w,d,alpha){
 const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d),new THREE.MeshBasicMaterial({map:shadow,transparent:true,opacity:alpha,depthWrite:false}))
 m.position.set(x,.0001,z);m.rotation.x=-Math.PI/2;scene.add(m)
 return m
}
contact(0,.02,2.042,5.3,.89);contact(0,-2.553,2.22,.98,.72)
contact(0,-1.61,.98,2.33,.71);contact(0,.574,2.53,3.8,.55)
for(const dir of [-1,1]){
 contact(dir*.8475,-1.775,.67,.48,.94)
 contact(dir*.7975,1.775,.824,.55,.94)
}
scene.fog=new THREE.FogExp2(0x060b16,.029)
let current,visible=false,pending,scheduled=0,view='hero',removed=false
const loading=new Map(),models=new Map()
window.__vdCarData=(id,s)=>loading.get(id)?.(Uint8Array.fromBase64?Uint8Array.fromBase64(s).buffer:Uint8Array.from(atob(s),v=>v.charCodeAt(0)).buffer)
function getGLB(id){
 return new Promise((resolve,reject)=>{
 const script=document.createElement('script')
 loading.set(id,resolve);script.src='../Garage/data/'+id+'.js'
 script.onload=script.onerror=()=>{script.remove();loading.delete(id);reject(Error(id))}
 document.head.append(script)
 })
}
/*DECODER*/
rb14Track.value=0
const poses={
 hero:[[-4.59,2.055,-5.17],[0,.448,-.77]],
 tyre:[[-2.15,.67,-2.35],[-.85,.34,-1.775]],
 front:[[-1.3,.64,-4.46],[0,.23,-2.48]],
 tail:[[-1.26,1.22,4.2],[0,.62,2.05]],
 driver:[[-1.28,1.38,-.78],[-.09,.69,-.33]],
 service:[[-1.52,.72,-2.26],[-.89,.333,-1.77]]
}
function draw(){
 if(!visible||scheduled)return
 scheduled=requestAnimationFrame(()=>{scheduled=0;if(visible&&current)renderer.render(scene,camera)})
}
function pose(name){
 view=name
 const [eye,goal]=poses[name]
 control.target.fromArray(goal)
 const factor=Math.max(.99,(name==='hero'?1.64:1.34)/camera.aspect)
 camera.position.fromArray(eye).sub(control.target).multiplyScalar(factor).add(control.target)
 control.update();draw()
}
function resize(){
 if(!visible||canvas.clientHeight<1)return
 camera.aspect=canvas.clientWidth/canvas.clientHeight;camera.updateProjectionMatrix()
 renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);pose(view)
}
// Only the upper rear element pivots. The actuator body is parented to the chassis.
let flapGoal=0,opening=0,lastFrame=0,frame=0
function articulate(){
 const flap=current.RearFlap
 flap.rotation.x=.625*opening
 const [a,b]=current.LinkDRS.userData.pickups
 const base=new THREE.Vector3().fromArray(a)
 const tip=new THREE.Vector3().fromArray(b)
 const axis=tip.clone().sub(base)
 const next=tip.clone().sub(flap.position).applyQuaternion(flap.quaternion).add(flap.position).sub(base)
 const ratio=next.length()/axis.length()
 axis.normalize();next.normalize()
 const node=current.LinkDRS
 node.matrixAutoUpdate=false
 const q0=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1,0,0),axis)
 const q1=new THREE.Quaternion().setFromUnitVectors(axis,next).multiply(q0)
 node.matrix.makeRotationFromQuaternion(q1).scale(new THREE.Vector3(ratio,1,1))
 node.matrix.multiply(new THREE.Matrix4().makeRotationFromQuaternion(q0.invert()))
 node.matrix.setPosition(base.clone().sub(base.clone().applyMatrix4(node.matrix)))
 node.matrixWorldNeedsUpdate=true
 canvas.dataset.drs=String(opening)
 renderer.shadowMap.needsUpdate=true
 draw()
}
function runFlap(now){
 frame=0
 if(!current||!visible)return
 const delta=Math.min(.06,(now-lastFrame)/1000)
 lastFrame=now
 opening=flapGoal?Math.min(1,opening+delta*3.75):Math.max(0,opening-delta*5)
 articulate()
 if(opening!==flapGoal)frame=requestAnimationFrame(runFlap)
}
function drs(){
 if(!current)return
 if(view!=='tail')pose('tail')
 flapGoal=1-flapGoal
 document.querySelector('#drs').setAttribute('aria-pressed',String(!!flapGoal))
 lastFrame=performance.now()
 if(!frame)frame=requestAnimationFrame(runFlap)
}

function apply(){
 if(!current)return
 current.CarrierFL.visible=!removed;articulate()
 document.querySelector('#service').textContent=removed?'装回左前轮':'拆卸左前轮'
 renderer.shadowMap.needsUpdate=true;draw()
}
async function show(id){
 pending=id;visible=true;resize()
 if(!models.has(id)){
    const data=await prepareRB14(id),groups={}
    if(pending!==id)return
    for(const [name,[parent,t]] of Object.entries(data.groups)){
       const g=groups[name]=new THREE.Group();g.name=name;g.position.fromArray(t)
       if(parent)groups[parent].add(g)
    }
    for(const {node,mat,lod} of data.parts){
       const mesh=new THREE.Mesh(lod[2],mat)
       mesh.castShadow=!mat.alphaTest&&!mat.transparent;mesh.receiveShadow=true;groups[node].add(mesh)
    }
    groups.LinkDRS.userData.pickups=data.links.LinkDRS;models.set(id,groups)
 }
 if(current)scene.remove(current.RB14)
 current=models.get(id);scene.add(current.RB14)
 canvas.dataset.car=id;apply()
}
control.addEventListener('change',draw)
canvas.ondblclick=()=>{removed=false;apply();pose('hero')}
new ResizeObserver(resize).observe(canvas)
window.studio={show,pose,drs,service(){removed=!removed;apply();pose(removed?'service':'tyre')},hide(){visible=false;opening=flapGoal}}
