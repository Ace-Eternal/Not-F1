// 2026-12-26 Codex · AMR26，复用 R26/source/showroom.js 的机位、OrbitControls 与离线解包。
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {studio,optimise,ground} from './studio.js'
import {instruments,mirrors} from './instruments.js'

const $=id=>document.getElementById(id)
function decode(id){
  const tag=$(id),encoded=tag.textContent
  const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
  tag.remove()
  return bytes
}
const point=arr=>new T.Vector3().fromArray(arr)
const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve))
const main=document.querySelector('main'), canvas=$('stage')
const data=['steer','roll','aero','speed']
const eye=[0,.78,.1]
const angles={front_flap:-.15,drs_flap:-.25}
const shots=[
  ['全车',[5.17,2.56,6.03],[0,.48,.16]],
  ['侧面',[10,.89,.02],[0,.55,.02]],
  ['俯视',[0,9,.02],[0,.48,.02]],
  ['前翼',[1.68,.62,3.97],[.21,.23,2.16],57],
  ['侧箱',[2.06,1.08,1.94],[.35,.47,.03],53],
  ['后翼',[-2.15,1.4,-4.16],[0,.64,-2.04],51],
  ['驾驶舱',eye,[0,.69,1.50],106],
  ['方向盘',[0,.681,.115],[0,.641,.397],68],
  ['左镜',[.095,.797,.014],[.59,.788,.41],31],
  ['车尾',[0,.75,-9],[0,.53,-1.1]],
  ['正面',[0,.94,9],[0,.56,1.1]],
  ['后侧',[-5.3,2.38,-5.6],[0,.52,-.16]],
  ['广角',eye,[0,.69,1.50],137.8],
  ['右镜',[-.095,.797,.014],[-.59,.788,.41],31],
  ['轮组',[2.07,.54,1.81],[.79,.357,1.48],67],
  ['拨片',[.094,.69,.818],[0,.64,.433],59],
  ['车载',[.078,1.17,-.315],[.04622179,.80309322,.61471477],77.14],
  ['前连杆',[.547,.354,2.207],[.201,.195,2.30],50.70],
  ['后连杆',[-.49,1.056,-2.033],[0,.934,-2.381],36.87]
]
const scene=new T.Scene()
const camera=new T.PerspectiveCamera(37,1,.007,80)
let renderer,orbit,model,lights,instrument,mirror,points,pivots={}
let shot=0,lighting=0,playing=false,ready=false,dirty=false
let elapsed=0,previous=0,lastMirror=0,mirrorDirty=true
let loadMs=0,draws=0,frames=0,fps=0,since=0
let floorSurface,serviceFloor,corner='fl'
const corners={fl:'左前',fr:'右前',rl:'左后',rr:'右后'}
const localSteering=[]
const links=[]
let userOrbit=false
const steeringParts=new Set()
const assemblies=new Map()
const frozen=new Map()
const rearLights=new Set()
let rain=true,service=false
const stages=[]
const labels=[]
const history=[]
for(const [i,[title]] of shots.entries()){
  const b=document.createElement('button')
  b.textContent=title
  b.dataset.n=String(i+1).padStart(2,'0')
  b.onclick=()=>go(i)
  labels.push(b)
  $('views').appendChild(b)
}

function go(i){
  if(!ready)return
  shot=(i+shots.length)%shots.length
  isolate()
  labels.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===shot)))
  labels[shot].scrollIntoView({block:'nearest',inline:'nearest'})
  reframe()
}
function isolate(){
  const inspect=shots[shot][0]==='拨片'
  const wheel=shots[shot][0]==='轮组'
  const tail=['后翼','车尾','后侧'].includes(shots[shot][0])
  const removable=assemblies.get(corner).removable
  for(const [o,visible] of frozen)o.visible=visible&&(!inspect||steeringParts.has(o))&&!(wheel&&service&&removable.has(o))
  if(wheel&&service&&serviceFloor?.name!==corner){
    // 仅保存最近一次拆轮的投影，四个轮位切换时及时释放纹理和画布。
    if(serviceFloor){
      scene.remove(serviceFloor)
      serviceFloor.material.map.dispose()
      serviceFloor.material.dispose()
      serviceFloor.geometry.dispose()
    }
    serviceFloor=ground(model,{service:corner}).surface
    serviceFloor.name=corner
    scene.add(serviceFloor)
  }
  floorSurface.visible=!inspect&&!(wheel&&service)
  if(serviceFloor)serviceFloor.visible=wheel&&service
  $('axles').hidden=!wheel
  for(const button of $('axles').querySelectorAll('[data-corner]')){
    button.setAttribute('aria-pressed',String(corner===button.dataset.corner))
  }
  $('service').textContent=(service?'装回':'拆下')+corners[corner]+'轮'
  $('service').setAttribute('aria-pressed',String(service))
  $('rain').hidden=!tail||!rearLights.size
  $('rain').textContent=rain?'关闭雨灯':'点亮雨灯'
  for(const m of rearLights)m.emissiveIntensity=rain?3.06:.005
  renderer.shadowMap.needsUpdate=true
  invalidate()
}
function reframe(){
  if(!ready)return
  const [title,pos,aim,fov]=shots[shot]
  document.body.classList.toggle('detail',Boolean(fov))
  const w=main.clientWidth,h=main.clientHeight,aspect=w/h
  if(!w||!h)return
  renderer.setSize(w,h,false)
  camera.aspect=aspect
  camera.clearViewOffset()
  camera.up.set(0,1,0)
  if(title==='俯视')camera.up.set(-1,0,0)
  if(title==='车载')camera.up.set(.01280795,.92995871,.36744083)
  const target=point(aim)
  camera.position.fromArray(pos)
  if(title==='轮组'){
    const side=corner[1]==='l'?1:-1
    const front=corner[0]==='f'
    target.set(side*(front?.777:.7367),.354,front?1.479064:-1.919903)
    camera.position.set(side*2.07,.54,front?1.81:-2.256)
  }
  if(aspect<1.1&&title==='全车')camera.position.set(2.99,4.58,6.48)
  camera.lookAt(target)
  let vAngle,dx=0,dy=0
  const head=window.innerHeight<581?52:Math.min(130,window.innerHeight*.136)
  const top=document.body.classList.contains('clean')?0:head/h
  if(!fov){
    camera.updateMatrixWorld(true)
    const p=new T.Vector3()
    let left=Infinity,right=-Infinity,up=-Infinity,down=Infinity
    for(const v of points){
      p.copy(v).applyMatrix4(camera.matrixWorldInverse)
      left=Math.min(left,-p.x/p.z)
      right=Math.max(right,-p.x/p.z)
      down=Math.min(down,-p.y/p.z)
      up=Math.max(up,-p.y/p.z)
    }
    const height=Math.max((right-left)/(aspect*(aspect<1.1?.928:.828)),(up-down)/((1-top)*.872))
    vAngle=2*Math.atan(height/2)
    dx=(right+left)/(2*height*aspect)
    dy=-(up+down)/(2*height)-top*.345
  }else{
    const pilot=title==='驾驶舱'||title==='广角'
    const maxAspect=pilot?3.42:title==='车载'?16/9:1.96
    const lens=2*Math.atan(Math.tan(T.MathUtils.degToRad(fov/2))/Math.min(aspect,maxAspect))
    vAngle=Math.min(lens,T.MathUtils.degToRad(pilot?124:100))
    if(lens>vAngle&&!pilot)camera.position.sub(target).multiplyScalar(Math.tan(lens*.5)/Math.tan(vAngle*.5)).add(target)
    dy=pilot?(title==='驾驶舱'?.08:0):0
  }
  camera.fov=T.MathUtils.radToDeg(vAngle)
  camera.userData.neutralFov=camera.fov
  camera.setViewOffset(w,h,w*dx,h*dy,w,h)
  camera.updateProjectionMatrix()
  orbit?.dispose()
  orbit=new OrbitControls(camera,canvas)
  orbit.target.copy(target)
  orbit.minDistance=.052
  orbit.maxDistance=22
  orbit.rotateSpeed=.61
  orbit.zoomToCursor=true
  orbit.zoomSpeed=1.18
  orbit.update()
  userOrbit=false
  orbit.addEventListener('change',()=>{mirrorDirty=true;userOrbit=true;invalidate()})
  mirrorDirty=true
  wheelFraming()
  invalidate()
}
function wheelFraming(){
  if(userOrbit)return
  const s=playing?1:Math.abs(Math.sin(2.16*Number($('steer').value)/124))
  if(shots[shot][0]==='驾驶舱'){
    // 眼位不动。大角度转向时拓宽视野，保留握把最下缘。
    const minFov=2*Math.atan(.605+.315*Math.sqrt(s))
    camera.fov=Math.max(camera.userData.neutralFov,T.MathUtils.radToDeg(minFov))
    camera.updateProjectionMatrix()
    return
  }
  if(!['方向盘','拨片'].includes(shots[shot][0])||camera.aspect<1.18)return
  const minFov=2*Math.atan((.204+.167*Math.sqrt(s))/(2*(shots[shot][0]==='拨片'?.326:.274)))
  camera.fov=Math.max(camera.userData.neutralFov,T.MathUtils.radToDeg(minFov))
  camera.updateProjectionMatrix()
}

function pivotData(){
  const wheels=['fl','fr','rl','rr'].map(v=>'wheel_'+v)
  for(const name of ['steering_wheel','steer_fl','steer_fr',...wheels,...Object.keys(angles)]){
    const o=model.getObjectByName(name)
    if(!o)throw Error('缺少轴心 '+name)
    pivots[name]={o,base:o.quaternion.clone()}
  }
  const steering=pivots.steering_wheel.o
  const inverse=steering.matrixWorld.clone().invert()
  steering.traverse(o=>{
    steeringParts.add(o)
    if(!o.isMesh)return
    const pos=o.geometry.attributes.position
    const m=inverse.clone().multiply(o.matrixWorld)
    for(let i=0;i<pos.count;i++)localSteering.push(new T.Vector3().fromBufferAttribute(pos,i).applyMatrix4(m))
  })
  for(const [key,label] of Object.entries(corners)){
    const removable=new Set(),hub=new Set()
    pivots['wheel_'+key].o.traverse(o=>{
      if(!o.isMesh)return
      if(o.userData.wheel_role==='rim_tyre')removable.add(o)
      if(o.userData.wheel_role==='hub')hub.add(o)
    })
    assemblies.set(key,{removable,hub})
    const b=document.createElement('button')
    b.textContent=label
    b.dataset.corner=key
    b.onclick=()=>{corner=key;isolate();reframe()}
    $('axles').insertBefore(b,$('service'))
  }
  model.traverse(o=>{
    if(!o.isMesh)return
    if(o.morphTargetInfluences)links.push(o)
    if(/Rain.*ruby/i.test(o.material.name))rearLights.add(o.material)
    frozen.set(o,o.visible)
  })
}
const X=new T.Vector3(1,0,0), Y=new T.Vector3(0,1,0), Z=new T.Vector3(0,0,1)
function rotate(name,axis,radians){
  const p=pivots[name]
  if(!p)return
  p.o.quaternion.copy(p.base)
  p.o.rotateOnAxis(axis,radians)
  p.value=radians
}
function updatePose(){
  const [steer,roll,aero,speed]=data.map(k=>Number($(k).value))
  const values=[steer+'°',roll+'°',aero+'%',speed+' km/h']
  data.forEach((k,i)=>{
    $(k+'Text').value=values[i]
    const el=$(k)
    el.style.setProperty('--fill',100*(+el.value-Number(el.min))/(el.max-el.min)+'%')
  })
  // 车头指向 +Z，右打时屏幕顺时针，前轮朝 -X。
  rotate('steering_wheel',Z,2.16*steer/124)
  const left=-17*steer/124
  for(const k of ['fl','fr'])rotate('steer_'+k,Y,T.MathUtils.degToRad(left*(1+left*(k==='fl'?.0034:-.0034))))
  for(const k of ['fl','fr','rl','rr'])rotate('wheel_'+k,X,T.MathUtils.degToRad(roll))
  for(const [k,v] of Object.entries(angles))rotate(k,X,v*aero/100)
  for(const o of links){
    const targets=o.morphTargetInfluences
    const d=o.morphTargetDictionary
    if(d.Travel!==undefined)targets[d.Travel]=aero/100
    if(d.Left!==undefined)targets[d.Left]=Math.max(0,-steer/124)
    if(d.Right!==undefined)targets[d.Right]=Math.max(0,steer/124)
  }
  instrument.paint(speed,aero)
  wheelFraming()
  renderer.shadowMap.needsUpdate=true
  mirrorDirty=true
  invalidate()
}
function setLights(index){
  lighting=index
  lights(index)
  const name=['摄影棚','日照','暗调','外景'][index]
  $('lighting').querySelector('span').textContent=name
  $('lighting').title='当前为'+name+'，点击切换光线 L'
  mirrorDirty=true
  invalidate()
}
function play(start){
  if(!ready)return
  playing=start
  previous=0
  $('play').setAttribute('aria-pressed',String(start))
  $('play').querySelector('use').setAttribute('href',start?'#pause':'#run')
  $('play').querySelector('span').textContent=start?'暂停演示':'动态演示'
  if(start){
    since=performance.now()
    frames=0
    invalidate()
  }
}
function animation(time){
  const dt=previous ? Math.min((time-previous)*.001,.12):0
  previous=time
  elapsed+=dt
  const curve=Math.sin(elapsed*Math.PI/6)
  const speed=Math.round(341-curve*curve*262)
  $('steer').value=Math.round(curve**3*124)
  $('roll').value=(+$('roll').value+speed*dt*1.21)%360
  $('aero').value=T.MathUtils.smoothstep(speed,226,306)*100
  $('speed').value=Math.min(speed,340)
  updatePose()
  frames++
  if(time-since>=1000){
    fps=frames*1000/(time-since)
    history.push(+fps.toFixed(1))
    if(history.length>60)history.shift()
    frames=0
    since=time
  }
}
function invalidate(){
  if(!ready||dirty)return
  dirty=true
  requestAnimationFrame(render)
}
function render(time){
  if(playing)animation(time)
  dirty=false
  if(mirrorDirty&&shots[shot][0]!=='拨片'&&(!playing||time-lastMirror>96||!lastMirror)){
    if(!lastMirror||camera.position.length()<2.34){
      const close=camera.position.length()<1.35&&camera.position.z<.35
      mirror.reflect(close?camera.position:point(eye))
    }
    lastMirror=time
    mirrorDirty=false
  }
  renderer.render(scene,camera)
  draws++
  if(playing)invalidate()
}
function toggleClean(){
  $('restore').hidden=!document.body.classList.toggle('clean')
  reframe()
}
function report(probe=false){
  const gl=renderer.getContext()
  const ext=gl.getExtension('WEBGL_debug_renderer_info')
  const bounds=new T.Box3()
  const m=camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse).multiply(pivots.steering_wheel.o.matrixWorld)
  const v=new T.Vector3()
  for(const p of localSteering)bounds.expandByPoint(v.copy(p).applyMatrix4(m))
  return {
    wheelNDC:[bounds.min.toArray(),bounds.max.toArray()],
    shot:shots[shot][0],camera:camera.position.toArray(),lighting,playing,draws,loadMs,stages,
    rain,rainCount:rearLights.size,service,corner,
    removed:[...assemblies.get(corner).removable].filter(o=>!o.visible).map(o=>o.name),
    hubs:Object.fromEntries([...assemblies].map(([key,a])=>[key,[a.removable.size,[...a.removable].filter(o=>o.visible).length,[...a.hub].filter(o=>o.visible).length]])),
    triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,
    fps:+fps.toFixed(1),history:[...history],gpu:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
    resolution:[canvas.width,canvas.height],instruments:instrument.report(),mirrors:mirror.report(probe),
    links:links.map(o=>Object.fromEntries(Object.entries(o.morphTargetDictionary).map(([key,i])=>[key,o.morphTargetInfluences[i]]))),
    pivots:Object.fromEntries(Object.entries(pivots).map(([k,p])=>[k,p.value]))
  }
}
function help(){
  play(false)
  const state=report()
  $('stats').textContent='载入 '+(loadMs*.001).toFixed(2)+' s · '+state.resolution.join(' × ')+' · '+(fps?fps.toFixed(1)+' fps':'播放演示后显示帧率')
  $('about').showModal()
}
function bind(){
  $('prev').onclick=()=>go(shot-1)
  $('next').onclick=()=>go(shot+1)
  $('help').onclick=help
  $('service').onclick=()=>{service=!service;isolate()}
  $('rain').onclick=()=>{rain=!rain;isolate()}
  $('close').onclick=()=>$('about').close()
  $('lighting').onclick=()=>setLights((lighting+1)%4)
  $('play').onclick=()=>play(!playing)
  $('reset').onclick=()=>{
    play(false)
    elapsed=0
    rain=true
    service=false
    corner='fl'
    data.forEach(k=>$(k).value=0)
    updatePose()
    go(shot)
  }
  $('clean').onclick=$('restore').onclick=toggleClean
  $('fullscreen').onclick=async()=>{
    try{
      if(document.fullscreenElement)await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    }catch{toggleClean()}
  }
  for(const k of data)$(k).oninput=()=>{play(false);updatePose()}
  document.addEventListener('keydown',e=>{
    if($('about').open||e.ctrlKey||e.metaKey||e.altKey)return
    const k=e.key.toLowerCase()
    if(e.target.matches('input')&&k.startsWith('arrow'))return
    if(k==='arrowleft'||k==='arrowright'||k==='c'){e.preventDefault();go(shot+(k==='arrowleft'?-1:1))}
    if(k==='h'||(k==='escape'&&document.body.classList.contains('clean')))toggleClean()
    if(k==='r')$('reset').click()
    if(k==='f')$('fullscreen').click()
    if(k==='l')$('lighting').click()
    if(k==='b'&&!$('axles').hidden)$('service').click()
    if(k==='y'&&!$('rain').hidden)$('rain').click()
    if(k==='g'){play(false);$('aero').value=+$('aero').value===100?0:100;updatePose()}
    if(k===' '&&!e.repeat){e.preventDefault();play(!playing)}
  })
  canvas.ondblclick=()=>go(shot)
  canvas.addEventListener('webglcontextlost',()=>{play(false);$('splash').hidden=false;$('splash').querySelector('span').textContent='图形设备忙，请关闭其他三维页面后刷新'})
  new ResizeObserver(reframe).observe(main)
}
async function load(){
  const splash=$('splash')
  async function stage(value,message){
    stages.push([message,Math.round(performance.now())])
    splash.querySelector('progress').value=value
    splash.querySelector('span').textContent=message
    await frame()
  }
  try{
    await stage(15,'正在解压离线模型')
    const bytes=decode('glb')
    const raw=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
    await stage(40,'正在载入网格与贴图')
    renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance'})
    renderer.outputColorSpace=T.SRGBColorSpace
    renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio,1.28),1.65,Math.max(1,2200/innerWidth)))
    renderer.toneMapping=T.ACESFilmicToneMapping
    renderer.shadowMap.enabled=true
    renderer.shadowMap.autoUpdate=false
    renderer.shadowMap.type=T.PCFSoftShadowMap
    const asset=await new GLTFLoader().parseAsync(raw,'')
    model=optimise(asset.scene,renderer)
    scene.add(model)
    pivotData()
    await stage(65,'正在布置灯光与反射')
    lights=studio(renderer,scene,()=>decode('outdoor'))
    const floor=ground(model)
    floorSurface=floor.surface
    points=floor.points
    scene.add(floor.surface)
    instrument=instruments(model)
    mirror=mirrors(model,renderer,scene)
    setLights(0)
    updatePose()
    await stage(78,'正在准备车漆、碳纤维与镜面')
    // 由图形驱动并行预编译，缩短首次可见帧的同步等待。
    await renderer.compileAsync(scene,camera)
    await stage(91,'正在生成首帧')
    ready=true
    bind()
    go(0)
    await frame()
    await frame()
    loadMs=Math.round(performance.now())
    splash.hidden=true
    window.checkAMR26=report
  }catch(e){
    console.error(e)
    splash.querySelector('span').textContent='请使用支持 WebGL 2 的浏览器，或查看本地渲染图。'
    splash.querySelector('progress').hidden=true
    const link=document.createElement('a')
    link.href='renders/Hero.png'
    link.textContent='查看整车渲染'
    splash.append(link)
  }
}
load()
