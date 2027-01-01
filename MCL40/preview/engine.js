/* 2026-12-26 · Codex。R26 展厅的本地 GLB 读取、W17 转向几何和 MCL40 专用机位。 */
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {studio,optimise,cutaway} from './studio.js'
import {dashboard} from './telemetry.js'
import {mirrors} from './mirrors.js'

const vec=a=>new T.Vector3(...a)
const rad=T.MathUtils.degToRad,deg=T.MathUtils.radToDeg,limit=T.MathUtils.clamp
const next=()=>new Promise(resolve=>requestAnimationFrame(resolve))

async function decode(data,report,timing) {
  // 文件脚本分段交付。边读边解压，避免同时保留全文、压缩流副本、Blob 和第二份 GLB。
  const started=performance.now(),bytes=new Uint8Array(data.length)
  let index=0,offset=0
  report('正在解压零件与纹理')
  const source=new ReadableStream({
    async pull(feed){
      if(index===data.blocks.length)return feed.close()
      const text=data.blocks[index]
      data.blocks[index++]=null
      if(Uint8Array.fromBase64)feed.enqueue(Uint8Array.fromBase64(text))
      else{
        const decoded=atob(text),part=new Uint8Array(decoded.length)
        for(let j=0;j<decoded.length;j++)part[j]=decoded.charCodeAt(j)
        feed.enqueue(part)
      }
      if(index%20===0)await next()
    }
  })
  const reader=source.pipeThrough(new DecompressionStream('gzip')).getReader()
  while(true){
    const {value,done}=await reader.read()
    if(done)break
    bytes.set(value,offset)
    offset+=value.length
  }
  if(offset!==data.length)throw Error('三维资源不完整，请重新生成预览。')
  timing.inflateMS=Math.round(performance.now()-started)
  report('正在装配 MCL40')
  await next()
  const parse=performance.now()
  const gltf=await new GLTFLoader().parseAsync(bytes.buffer,'')
  timing.parseMS=Math.round(performance.now()-parse)
  return gltf.scene
}

export function mechanism(root,axes) {
  const nodes={}
  root.traverse(o=>{if(!o.isMesh)nodes[o.name]=o})
  const joint=name=>{
    if(!nodes[name])throw Error('未找到运动轴 '+name)
    return nodes[name]
  }
  const wheels=['FL','FR','RL','RR'].map(name=>{
    const king=joint('King'+name),spin=joint('Spin'+name)
    const carrier=joint('Carrier'+name)
    return {king,spin,carrier,rest:king.position.clone(),front:name[0]==='F',sign:name[1]==='L'?-1:1}
  })
  const hinges=Object.entries(axes.hinges).map(([name,h])=>({
    obj:joint(name),axis:vec(h.axis).normalize(),angle:rad(h.degrees)
  }))
  const rack=joint('Rack')
  const red=new Set()
  const emitters=[]
  root.traverse(o=>{
    if(!o.isMesh || o.material.name!=='Red diode')return
    red.add(o.material)
    if(o.userData.channel==='Rain')emitters.push(o)
  })
  const glows=rearLenses(emitters)
  const links=Object.values(nodes).filter(o=>o.userData.track_target)
    .map(obj=>({obj,target:joint(obj.userData.track_target),point:new T.Vector3(),rest:obj.quaternion.clone()}))
  const forward=new T.Vector3(0,0,1)
  // 双球铰转向杆在 Chassis 内端固定，外端跟随 King。沿局部 −Z 弹性换长，避免附加滚转。
  const rods=Object.values(nodes).filter(o=>o.userData.suspension_target).map(obj=>{
    const target=joint(obj.userData.suspension_target),ray=new T.Vector3()
    const displacement=()=>obj.parent.worldToLocal(target.getWorldPosition(ray)).sub(obj.position)
    const length=displacement().length(),direction=ray.clone().normalize()
    const neutral=obj.quaternion.clone(),change=new T.Quaternion(),scale=obj.scale.z
    if(length<1e-5 || !scale)throw Error('悬挂连杆的中立长度无效 '+obj.name)
    function follow() {
      obj.scale.z=scale*displacement().length()/length
      change.setFromUnitVectors(direction,ray.normalize())
      obj.quaternion.multiplyQuaternions(change,neutral)
    }
    function inspect() {
      const tip=obj.localToWorld(new T.Vector3(0,0,-(obj.userData.suspension_length??length)/scale))
      return {node:obj.name,target:target.name,length:displacement().length(),
        scale:obj.scale.z/scale,error:tip.distanceTo(target.getWorldPosition(ray))}
    }
    return {follow,inspect}
  })
  const arms=['L','R'].map(side=>({
    side,paddle:joint('Paddle'+side),clutch:joint('Clutch'+side),pedal:nodes['Pedal'+side]
  }))
  function apply(s) {
    const angle=rad(s.steer),tangent=Math.tan(angle)
    for(const {king,spin,carrier,rest,front,sign} of wheels){
      if(front){
        const a=Math.atan(tangent/(1-rest.x*tangent/axes.wheelbase))
        const d=sign*axes.kingpin_inset,h=axes.kingpin_trail
        king.position.x=rest.x+d*(Math.cos(a)-1)+h*Math.sin(a)
        king.position.z=rest.z+d*Math.sin(a)+h*(1-Math.cos(a))
        king.rotation.y=-a
      }
      spin.rotation.x=-rad(s.roll)
      carrier.position.x=sign*axes.service*s.service
    }
    for(const rod of rods)rod.follow()
    rack.rotation.z=-1.4*Math.atan(6.57*angle)
    if(nodes.Column)nodes.Column.rotation.z=rack.rotation.z
    for(const m of red)m.emissiveIntensity=.115+5.35*s.rain
    for(const {obj,axis,angle} of hinges)obj.quaternion.setFromAxisAngle(axis,s.aero*angle)
    // Blender 的推杆和缸体分别追踪对侧锚点。先更新翼片，再以模型内的目标定位。
    for(const {obj,target,point} of links){
      // 以局部 +Z 到目标的最短旋转复现 Damped Track，接近直立时不会扭转耳轴。
      obj.parent.worldToLocal(target.getWorldPosition(point)).sub(obj.position).normalize()
      obj.quaternion.setFromUnitVectors(forward,point)
    }
    for(const {side,paddle,clutch,pedal} of arms){
      const left=side==='L'
      const sign=left?1:-1
      paddle.rotation.y=sign*Math.abs(paddle.userData.travel_rad??.04)*(left?s.down:s.up)
      clutch.rotation.y=sign*Math.abs(clutch.userData.travel_rad??.14)*s.clutch
      if(pedal)pedal.rotation.x=left?-.089*s.brake:-.079*s.throttle
    }
  }
  return {nodes,apply,links,rods,rack,carriers:wheels.map(w=>w.carrier),red,glows}
}

function rearLenses(emitters) {
  // 光晕紧贴原件灯芯，保留真实深度遮挡。只沿尾灯出光方向显示，避免整幅图泛红。
  const data=new Uint8Array(64*64*4)
  for(let i=0;i<4096;i++){
    const x=(i%64-31.5)/32,y=((i>>6)-31.5)/32
    data.set([255,255,255,255*Math.exp(-6*(x*x+y*y))],i*4)
  }
  const map=new T.DataTexture(data,64,64)
  map.magFilter=map.minFilter=T.LinearFilter
  map.needsUpdate=true
  const ray=new T.Vector3()
  return emitters.map(o=>{
    const {position:p}=o.geometry.attributes
    const incidence=new Uint16Array(p.count),centers=[]
    for(const index of o.geometry.index.array)incidence[index]++
    // lighting_clusters.py 的盖面均呈三角扇。唯一的高邻接点即每个盖面中心。
    for(let i=0;i<p.count;i++)if(incidence[i]>6)centers.push(p.getX(i),p.getY(i),p.getZ(i)+.00032)
    if(centers.length!==o.userData.lamps*3)throw Error('尾灯投影数与发光体不一致')
    const geometry=new T.BufferGeometry()
    geometry.setAttribute('position',new T.Float32BufferAttribute(centers,3))
    const material=new T.PointsMaterial({map,color:0xff0d04,transparent:true,depthWrite:false,
      blending:T.AdditiveBlending,toneMapped:false})
    const points=new T.Points(geometry,material)
    points.renderOrder=4
    o.add(points)
    const center=o.getWorldPosition(new T.Vector3())
    function view(camera,rain) {
      const cone=ray.copy(camera.position).sub(center).normalize().z
      material.opacity=.81*rain*T.MathUtils.smoothstep(cone,.08,.75)
      material.size=.024*camera.projectionMatrix.elements[5]
      points.visible=material.opacity>.001
    }
    return {view,count:centers.length/3}
  })
}

// 与 source/render.py 拆解摄影台统一，含接地、倒影和相机下界。
const deck=item=>item.power?.137:0

// 检修视角只取当前轮端的部件。投影盘罩和散热针实体，排除已拆下的轮胎和轮辋。
function brakeBounds(axle,camera) {
  const projection=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
  const local=new T.Matrix4(),point=new T.Vector3()
  let x=0,y=0
  axle.traverseVisible(obj=>{
    if(!obj.isMesh)return
    local.multiplyMatrices(projection,obj.matrixWorld)
    const positions=obj.geometry.attributes.position
    for(let i=0;i<positions.count;i++){
      point.fromBufferAttribute(positions,i).applyMatrix4(local)
      x=Math.max(x,Math.abs(point.x))
      y=Math.max(y,Math.abs(point.y))
    }
  })
  return [x,y]
}

function brakeZoom(x,y,zoom,ratio,aspect) {
  // 竖屏保留横幅的轴向透视，放大至总成宽度约九成。横屏保持原设定或略退让留白。
  return Math.min(Math.max(1,ratio/aspect),zoom*.895/x,zoom*.9/y)
}

export function cameras(canvas,renderer,axes,rig,invalidate) {
  const host=canvas.parentElement
  let item,cam,orbit,driver=false,zoom=1,side='',yaw=0,pitch=0
  let preset=true,brakeAxis=null,fittedAxis=null
  const fullCar=new Set(['Hero','Low','Front','Side','Right','Tail','Rear','Top','Spine','RearQuarter','Underfloor','Service'])
  const project=new T.Matrix4(),local=new T.Matrix4(),turn=new T.Matrix4(),p=new T.Vector3()
  function limits(reserve=false) {
    if(brakeAxis)return brakeBounds(brakeAxis,cam)
    project.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
    let x=0,y=0
    const bounds=(obj,delta=0,axis='z')=>{
      local.multiplyMatrices(project,obj.matrixWorld)
      if(delta)local.multiply(axis==='x'?turn.makeRotationX(delta):turn.makeRotationZ(delta))
      const hull=obj.userData.framing_hull
      for(let i=0;i<hull.length;i+=3){
        p.fromArray(hull,i).applyMatrix4(local)
        x=Math.max(x,Math.abs(p.x))
        y=Math.max(y,Math.abs(p.y))
      }
    }
    if(item.isolate){
      if(reserve){
        // 自动演示覆盖左右满舵，保持一个稳定的焦距，避免随换向反复抽动。
        for(let i=0;i<12;i++)bounds(rig.rack,i*Math.PI/12-rig.rack.rotation.z)
      }else bounds(rig.rack)
    }else if(item.id==='Pedals'){
      for(const [pedal,angle] of [[rig.nodes.PedalL,-.089],[rig.nodes.PedalR,-.079]]){
        if(reserve){
          bounds(pedal,-pedal.rotation.x,'x')
          bounds(pedal,angle-pedal.rotation.x,'x')
        }else bounds(pedal)
      }
    }else{
      for(const carrier of rig.carriers)bounds(carrier)
    }
    return [x,y]
  }
  function fit(demo) {
    if(!preset || (!item.isolate && !brakeAxis && !fullCar.has(item.id) && item.id!=='Pedals'))return
    // 盘的慢转不会改变轮轴位姿，只有选机位、改变画幅和转向时才重算。
    if(brakeAxis){
      if(fittedAxis?.equals(brakeAxis.matrixWorld))return
      fittedAxis=brakeAxis.matrixWorld.clone()
    }
    const [x,y]=limits(demo || item.id==='Pedals')
    const limitY=item.isolate?.84:item.id==='Pedals'?.89:.92
    const scale=brakeAxis?brakeZoom(x,y,cam.zoom,item.ratio,cam.aspect):
      Math.min(1,cam.zoom*.935/x,cam.zoom*limitY/y)
    if(Math.abs(scale-cam.zoom)>.00001){
      cam.zoom=scale
      cam.updateProjectionMatrix()
    }
  }
  const pointer=new Map()
  let previousGap=0
  const distance=()=>{
    const [a,b]=pointer.values()
    return Math.max(.1,Math.hypot(a[0]-b[0],a[1]-b[1]))
  }
  function pose() {
    const aspect=cam.aspect
    const horizontal=side?Math.tan(rad(17)):18/item.mm
    const ratio=side?Math.min(2,aspect):limit(aspect,1.49,1.92)
    cam.fov=limit(deg(2*Math.atan(horizontal/(ratio*zoom))),14,94)
    const ahead=vec([Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)])
    cam.lookAt(ahead.add(cam.position))
    cam.updateProjectionMatrix()
    invalidate()
  }
  function look(key) {
    if(!driver)return
    side=key
    zoom=1
    const view=vec(key?axes.mirrors[key].center:item.aim).sub(cam.position).normalize()
    yaw=Math.atan2(view.x,-view.z)
    pitch=Math.asin(view.y)
    pose()
  }
  function resize() {
    if(!cam)return
    fittedAxis=null
    const w=Math.max(1,host.clientWidth),h=Math.max(1,host.clientHeight),aspect=w/h
    const dpr=Math.min(Math.max(globalThis.devicePixelRatio || 1,1.35),1.85,Math.sqrt(4200000/(w*h)))
    if(canvas.width!==Math.floor(w*dpr) || canvas.height!==Math.floor(h*dpr))renderer.setDrawingBufferSize(w,h,dpr)
    cam.aspect=aspect
    if(driver)pose()
    else if(item.ortho){
      const width=item.ortho*Math.max(1,aspect/item.ratio)
      Object.assign(cam,{left:-width*.5,right:width*.5,top:width*.5/aspect,bottom:-width*.5/aspect})
    }else{
      cam.fov=deg(2*Math.atan(18/(item.mm*Math.min(aspect,item.ratio))))
    }
    cam.updateProjectionMatrix()
    invalidate()
  }
  function frame(shot) {
    item=shot
    brakeAxis=item.id==='RearBrake'?rig.nodes.CamberRL:item.id==='Shield'?rig.nodes.CamberFL:null
    preset=true
    orbit?.dispose()
    pointer.clear()
    driver=item.id==='Driver'
    side=''
    const data=item,aim=vec(data.aim)
    cam=data.ortho?new T.OrthographicCamera(-1,1,1,-1,.01,100):new T.PerspectiveCamera(45,1,.015,100)
    cam.position.copy(vec(data.eye))
    if(data.up)cam.up.copy(vec(data.up))
    else if(Math.abs(cam.position.y-aim.y)/cam.position.distanceTo(aim)>.99999)cam.up.set(0,0,-1)
    cam.lookAt(aim)
    resize()
    if(driver){
      look('')
      return
    }
    orbit=new OrbitControls(cam,canvas)
    orbit.target.copy(aim)
    orbit.minDistance=item.isolate?.089:.044
    orbit.maxDistance=item.isolate?1.6:32
    orbit.minZoom=.55
    orbit.maxZoom=26
    if(cam.up.y>.99 && cam.position.y>=aim.y)orbit.maxPolarAngle=Math.PI*.5
    orbit.rotateSpeed=.64
    orbit.zoomSpeed=1.12
    orbit.zoomToCursor=!item.isolate
    // 远端观察时提高近平面精度，防止毫米以下的号码、涂层和轮辋发生深度争用。
    const nearPlane=()=>{
      const d=cam.position.distanceTo(orbit.target)
      cam.near=item.id==='ColumnDetail'?.004:limit(Math.max(d*.065,d-9.2),.005,5)
      cam.updateProjectionMatrix()
    }
    orbit.update()
    nearPlane()
    // 手动旋转、平移和缩放优先，按 R 后恢复自动取景。
    orbit.addEventListener('start',()=>{preset=false})
    orbit.addEventListener('change',()=>{
      if(!item.isolate && item.id!=='Underfloor' && cam.position.y<deck(item)+.012){
        cam.position.y=deck(item)+.012
        cam.lookAt(orbit.target)
      }
      nearPlane()
      invalidate()
    })
    invalidate()
  }
  function magnify(factor) {
    if(driver){
      zoom=limit(zoom*factor,.88,4.5)
      pose()
      return
    }
    preset=false
    if(cam.isOrthographicCamera){
      cam.zoom=limit(cam.zoom*factor,orbit.minZoom,orbit.maxZoom)
      cam.updateProjectionMatrix()
    }else{
      const d=cam.position.distanceTo(orbit.target)
      cam.position.sub(orbit.target).setLength(limit(d/factor,orbit.minDistance,orbit.maxDistance)).add(orbit.target)
    }
    orbit.update()
    invalidate()
  }
  canvas.addEventListener('pointerdown',e=>{
    if(!driver)return
    canvas.setPointerCapture(e.pointerId)
    pointer.set(e.pointerId,[e.clientX,e.clientY])
    if(pointer.size===2)previousGap=distance()
  })
  canvas.addEventListener('pointermove',e=>{
    if(!driver || !pointer.has(e.pointerId))return
    const [x,y]=pointer.get(e.pointerId)
    pointer.set(e.pointerId,[e.clientX,e.clientY])
    if(pointer.size===1){
      yaw=limit(yaw-(e.clientX-x)*.0025/zoom,-1.36,1.36)
      pitch=limit(pitch+(e.clientY-y)*.0025/zoom,-.96,.65)
    }else if(pointer.size===2){
      const gap=distance()
      zoom=limit(zoom*gap/previousGap,.88,4.5)
      previousGap=gap
    }
    pose()
  })
  for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>pointer.delete(e.pointerId))
  canvas.addEventListener('wheel',e=>{
    if(!driver)return
    e.preventDefault()
    magnify(Math.exp(-e.deltaY*.00185))
  },{passive:false})
  return {frame,resize,look,fit,limits,magnify,get camera(){return cam},get item(){return item}}
}

// 贴花载体有较宽的透明区。逐三角在 UV 平面裁出实际油墨包围盒，
// 再按相同插值恢复空间位置。所有裁剪后的顶点都在画幅内，整片印刷才完整。
export function printBoundary(mesh,uv,camera) {
  if(!mesh?.visible || !mesh.material.transparent)throw Error('未找到可见的透明贴花')
  const geometry=mesh.geometry,position=geometry.attributes.position,tex=geometry.attributes.uv
  const index=geometry.index,box=new T.Box3()
  const m=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    .multiply(mesh.matrixWorld)
  let count=0,clipped=0,triangles=0
  for(let i=0;i<index.count;i+=3){
    let poly=[0,1,2].map(k=>{
      const j=index.getX(i+k)
      return {uv:new T.Vector2().fromBufferAttribute(tex,j),p:new T.Vector3().fromBufferAttribute(position,j)}
    })
    for(let j=0;j<4 && poly.length;j++){
      const next=[],axis=j%2===0?'x':'y',edge=uv[j],sign=j<2?1:-1
      let a=poly.at(-1)
      for(const b of poly){
        const u=sign*(a.uv[axis]-edge),v=sign*(b.uv[axis]-edge)
        if((u<0)!==(v<0)){
          const t=u/(u-v)
          next.push({uv:a.uv.clone().lerp(b.uv,t),p:a.p.clone().lerp(b.p,t)})
        }
        if(v>=0)next.push(b)
        a=b
      }
      poly=next
    }
    if(poly.length<3)continue
    triangles++
    for(const vertex of poly){
      const p=vertex.p.applyMatrix4(m)
      if(Math.max(Math.abs(p.x),Math.abs(p.y),Math.abs(p.z))>1.00001)clipped++
      count++
      box.expandByPoint(p)
    }
  }
  return {mesh:mesh.name,material:mesh.material.name,count,triangles,clipped,
    min:box.min.toArray(),max:box.max.toArray()}
}

export async function create(canvas,config,data,report) {
  const timing={}
  const root=await decode(data,report,timing)
  const assembled=performance.now()
  report('正在准备摄影棚')
  await next()
  const world=studio(canvas,config.axes)
  const {scene,renderer,floor}=world
  const overhead=optimise(root,renderer,world.lift)
  scene.add(root)
  const rig=mechanism(root,config.axes),lights=dashboard(root),reflectors=mirrors(root,world,config.axes)
  const trim=cutaway(root)
  let active=false,pending=null,shadow=true,contact=true,reflect=true,floorDirty=true,animating=false,shroud=false
  let state={},frames=0,stamps=[],frameCost=0,contactTime=0,shadowTime=0,demo=false
  const focus=cameras(canvas,renderer,config.axes,rig,request)
  const interior=new Set(['Driver','Onboard','CockpitRear','ColumnDetail','Pedals','Backrest','Buckle','Harness','Mirror'])
  const gl=renderer.getContext(),debug=gl.getExtension('WEBGL_debug_renderer_info')
  const gpu=debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)
  const status={...overhead,gpu,...timing,studioMS:Math.round(performance.now()-assembled)}
  report('正在准备车漆、碳纤维和灯光')
  await next()
  const start=performance.now()
  // 反射使用线性颜色目标。先把此批程序送入着色队列，避免首帧和首次转头时同步逐个编译。
  const trial=new T.PerspectiveCamera()
  trial.layers.enable(2)
  renderer.setRenderTarget(world.gloss.target)
  renderer.compile(root,trial,scene)
  renderer.setRenderTarget(null)
  await renderer.compileAsync(scene,trial)
  status.compileMS=Math.round(performance.now()-start)
  report('正在绘制首帧')
  await next()

  function draw() {
    pending=null
    if(!active || !focus.camera)return
    const then=performance.now()
    if(gl.isContextLost())return
    const camera=focus.camera
    camera.updateMatrixWorld(true)
    root.updateMatrixWorld(true)
    focus.fit(demo)
    for(const glow of rig.glows)glow.view(camera,state.rain)
    if(contact && floor.visible && (!animating || then-contactTime>115)){
      world.contact()
      contact=false
      contactTime=then
    }
    if(shadow && (!animating || then-shadowTime>65)){
      renderer.shadowMap.needsUpdate=true
      shadow=false
      shadowTime=then
    }
    world.gloss.mute()
    reflectors.update(camera,reflect,animating)
    world.gloss.update(camera,animating,interior.has(focus.item.id),floorDirty)
    floorDirty=false
    renderer.render(scene,camera)
    reflect=false
    frames++
    frameCost=performance.now()-then
    if(animating){
      if(stamps.length>0 && then-stamps.at(-1)>1500)stamps=[]
      stamps.push(then)
      if(stamps.length>120)stamps.shift()
    }
  }
  function request() {
    if(pending===null && active)pending=requestAnimationFrame(draw)
  }
  function show(item,s) {
    active=true
    shroud=s.shroud
    trim.set(item,shroud)
    const below=item.id==='Underfloor'
    world.lighting(below,item.power,item.disc,item.id==='RearBrake')
    floor.position.y=deck(item)
    floor.visible=!item.isolate && !below
    scene.background=item.isolate?null:world.horizon
    scene.environmentIntensity=item.isolate?1.02:item.disc?.95:.79
    if(item.id==='RearBrake')world.fill.position.set(-.54,-.23,.91)
    else if(item.disc)world.fill.position.set(-.82,.49,-.72)
    else world.fill.position.set(.35,.51,1.5)
    world.fill.intensity=item.isolate?1.26:item.disc?.79:item.id==='Driver'?.84:item.id==='Pedals'?.68:0
    world.bounce.intensity=item.isolate || below || item.power || item.disc?0:.95
    renderer.toneMappingExposure=item.isolate?1.32:item.disc?1.18:1.07
    focus.frame(item)
    contact=reflect=shadow=floorDirty=true
    request()
  }
  function apply(s,playing,auto) {
    if(!active)return
    if(shroud!==s.shroud){
      shroud=s.shroud
      trim.set(focus.item,shroud)
      contact=shadow=reflect=true
    }
    if(s.service!==state.service || s.steer!==state.steer)contact=shadow=true
    if(s.service!==state.service || (!playing && animating))reflect=true
    if(s.aero!==state.aero || s.up!==state.up || s.down!==state.down || s.clutch!==state.clutch ||
       s.throttle!==state.throttle || s.brake!==state.brake)shadow=true
    if(s.roll!==state.roll && (!playing || focus.item.disc))reflect=shadow=true
    if(shadow || contact || s.roll!==state.roll || s.rain!==state.rain || (animating && !playing))floorDirty=true
    if(playing && !animating)stamps=[]
    animating=playing
    demo=auto
    rig.apply(s)
    // 仅自动演示中的连续数值允许限频。手动改变仪表或翼面时立即同步，即使拨片还在回位。
    lights.paint(s,auto)
    state={...s}
    request()
  }
  function hide() {
    active=false
    if(pending!==null)cancelAnimationFrame(pending)
    pending=null
  }
  async function present() {
    if(pending!==null)cancelAnimationFrame(pending)
    draw()
    await next()
    await next()
  }
  function stats() {
    const fps=stamps.length>2?(stamps.length-1)*1000/(stamps.at(-1)-stamps[0]):0
    return {...status,frames,fps,frameCost,reflectedFloors:world.gloss.count,drawCalls:renderer.info.render.calls,
      pixels:[canvas.width,canvas.height],materials:renderer.info.programs?.length,
      textures:renderer.info.memory.textures,contextLost:gl.isContextLost()}
  }
  function inspect() {
    const transforms={}
    const camera=focus.camera
    root.updateMatrixWorld(true)
    for(const [key,o] of Object.entries(rig.nodes)){
      if(!key)continue
      const world=o.getWorldPosition(new T.Vector3())
      transforms[key]={position:o.position.toArray(),world:world.toArray(),screen:world.project(camera).toArray(),
        rotation:o.rotation.toArray().slice(0,3),quaternion:o.quaternion.toArray(),parent:o.parent?.name}
    }
    const visible=[],parts={power:0,left:0,right:0,monocoque:0,airbox:0,other:0}
    root.traverseVisible(o=>{
      if(!o.isMesh)return
      visible.push(o.name)
      if(focus.item.power){
        const names=[]
        for(let p=o;p;p=p.parent)names.push(p.name.replaceAll('_',' '))
        const match=names.includes('CoolerL')?'left':names.includes('CoolerR')?'right':
          names.includes('Powertrain')?'power':names.some(n=>n.startsWith('Cell • monocoque'))?'monocoque':
          names.some(n=>n.startsWith('Cell • lower airbox'))?'airbox':'other'
        parts[match]++
      }
    })
    if(focus.item.power || focus.item.id==='Hero')parts.light=trim.sample()
    const links=rig.links.map(({obj,target,rest})=>{
      const ray=target.getWorldPosition(new T.Vector3()).sub(obj.getWorldPosition(new T.Vector3())).normalize()
      return {node:obj.name,target:target.name,dot:obj.getWorldDirection(new T.Vector3()).dot(ray),
        angle:obj.quaternion.angleTo(rest)}
    })
    const brake=focus.item.disc || focus.item.id==='Brake'?trim.brakeSample():undefined
    return {nodes:transforms,dash:lights.inspect(),mirrors:reflectors.stats(),visible,parts,brake,links,
      rods:rig.rods.map(rod=>rod.inspect()),
      rain:[...rig.red].map(m=>m.emissiveIntensity),
      redEmitters:rig.glows.map(g=>g.count),
      camera:{eye:camera.position.toArray(),up:camera.up.toArray(),fov:camera.fov,zoom:camera.zoom,
        orthographic:!!camera.isOrthographicCamera,floor:floor.visible,floorY:floor.position.y,lift:world.lift.value,
        direction:camera.getWorldDirection(new T.Vector3()).toArray(),bounds:focus.limits()},
      glError:gl.getError()}
  }
  function luminance() {
    // 仅离线验收取样。直接读取当前帧中心小块的亮度分布，不保存任何图像。
    if(pending!==null)cancelAnimationFrame(pending)
    draw()
    const w=Math.min(256,Math.floor(canvas.width*.3)),h=Math.min(192,Math.floor(canvas.height*.34))
    const values=new Uint8Array(w*h*4),hist=new Uint32Array(256)
    gl.readPixels((canvas.width-w)>>1,(canvas.height-h)>>1,w,h,gl.RGBA,gl.UNSIGNED_BYTE,values)
    for(let i=0;i<values.length;i+=4)hist[(54*values[i]+183*values[i+1]+19*values[i+2])>>8]++
    const q=f=>{
      let n=0
      for(let j=0;j<256;j++)if((n+=hist[j])>=w*h*f)return j
    }
    return {pixels:w*h,p10:q(.1),median:q(.5),p90:q(.9),glError:gl.getError()}
  }
  function boundary(group='',ink) {
    // 验收遍历实际顶点，独立核对默认取景，不以自动取景的凸包数据代替测量。
    const camera=focus.camera,view=new T.Matrix4(),m=new T.Matrix4(),p=new T.Vector3()
    const bounds=new T.Box3()
    let count=0,clipped=0
    root.updateMatrixWorld(true)
    camera.updateMatrixWorld(true)
    view.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    if(ink){
      const mesh=root.getObjectByName(ink.mesh.replaceAll(' ','_'))
      return printBoundary(mesh,ink.uv,camera)
    }
    const subtree=group?rig.nodes[group]:root
    subtree.traverseVisible(o=>{
      if(!o.isMesh)return
      const attr=o.geometry.attributes.position
      m.multiplyMatrices(view,o.matrixWorld)
      for(let i=0;i<attr.count;i++){
        p.fromBufferAttribute(attr,i).applyMatrix4(m)
        bounds.expandByPoint(p)
        if(Math.max(Math.abs(p.x),Math.abs(p.y),Math.abs(p.z))>1.00001)clipped++
      }
      count+=attr.count
    })
    return {group:group||'visible',count,clipped,min:bounds.min.toArray(),max:bounds.max.toArray()}
  }
  return {show,apply,hide,present,stats,inspect,boundary,luminance,hasShroud:trim.hasShroud,resize:focus.resize,look:focus.look,magnify:focus.magnify,
    mirrorTest:()=>reflectors.verify(focus.camera),readout:lights.sample}
}

