// 2026-12-26 Codex · 基于 R26/source/showroom.js 的柔光箱、环境预滤波与合批策略。
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import {GroundedSkybox} from 'three/addons/objects/GroundedSkybox.js'

export function studio(renderer,scene,readOutdoor){
  const room=new T.Scene()
  room.background=new T.Color(.077,.082,.09)
  function box(loc,w,h,power,color=0xffffff){
    const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({side:T.DoubleSide,color:new T.Color(color).multiplyScalar(power)}))
    mesh.position.fromArray(loc)
    mesh.lookAt(0,0,0)
    room.add(mesh)
  }
  box([0,4,0],2.65,8.2,2.95,0xeff6ff)
  box([3.4,2.2,-.2],8.1,.68,7.9)
  box([3.6,1.65,-.2],8.1,.09,6.3)
  box([-4,2.2,0],7.4,.91,7.8,0xe6efff)
  box([4.1,.24,-2],.7,3.9,2.9,0xfff0e2)
  box([-3.3,.54,1.8],.66,4.1,3.1)
  box([0,2.2,4],5.8,.43,6.9,0xffeadb)
  box([0,.22,5.3],4.2,.23,3.7)
  box([0,1.48,-4],5.1,.42,9.8,0xeaf6ff)
  box([0,-1,0],12,12,.24,0xced6d2)
  const generator=new T.PMREMGenerator(renderer)
  const studioLight=generator.fromScene(room,.016,.1,30,{size:256}).texture
  generator.dispose()
  room.children.forEach(o=>{o.material.dispose();o.geometry.dispose()})
  let skybox,landscape
  function airfield(){
    const {data,width,height,type}=new HDRLoader().parse(readOutdoor().buffer)
    // 太阳对应 HDR 像素 (1229,408)。直射和遮挡交给方向光，保留环境中的亮云。
    const limit=T.DataUtils.toHalfFloat(14)
    for(let j=0;j<data.length;j++)if(data[j]>limit)data[j]=limit
    const hdr=new T.DataTexture(data,width,height,T.RGBAFormat,type)
    hdr.colorSpace=T.LinearSRGBColorSpace
    hdr.minFilter=hdr.magFilter=T.LinearFilter
    hdr.flipY=true
    hdr.needsUpdate=true
    const pmrem=new T.PMREMGenerator(renderer)
    landscape=pmrem.fromEquirectangular(hdr).texture
    pmrem.dispose()
    skybox=new GroundedSkybox(hdr,1.6,46,128)
    skybox.position.y=1.596
    skybox.renderOrder=-100
    skybox.frustumCulled=false
    scene.add(skybox)
  }
  const key=new T.DirectionalLight()
  key.castShadow=true
  key.shadow.mapSize.set(2048,2048)
  Object.assign(key.shadow.camera,{left:-3.46,right:3.46,bottom:-3.46,top:3.46,near:.1,far:16})
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.bias=-.00014
  key.shadow.normalBias=.0017
  const edge=new T.DirectionalLight()
  edge.position.set(-2.1,1.1,-4.8)
  const sky=new T.HemisphereLight(0xe3edff,0x655850)
  scene.add(key,edge,sky)
  const floor=new T.Mesh(new T.PlaneGeometry(40,40),new T.ShadowMaterial({color:0x14211d,opacity:.24,depthWrite:false}))
  floor.rotation.x=-Math.PI/2
  floor.position.y=-.0015
  floor.receiveShadow=true
  floor.renderOrder=-10
  scene.add(floor)
  const presets=[
    [[2.2,6.8,1.8],0xfff9f2,2.28,0xf3f8ff,1.24,.67,.64,1.02,.074,.34],
    [[-4.75,4.56,3.48],0xffecd0,4.2,0xffd9b6,.43,1.54,.48,1.08,.415,.82],
    [[-3,4,2.5],0xd3e5ff,.71,0xe9f8fc,1.52,.41,.43,.96,.30,1.37],
    [[4.61,1.88,3.35],0xffebd3,4.15,0xf1f9ff,.25,.18,.85,1.1,.51,Math.PI/2]
  ]
  return i=>{
    const [pos,tint,level,rim,back,fill,env,exp,opacity,turn]=presets[i]
    if(i===3&&!skybox)airfield()
    if(skybox)skybox.visible=i===3
    scene.environment=i===3?landscape:studioLight
    key.position.fromArray(pos)
    if(i===3){
      // 与跑道方向对齐，背景、投影和漆面反射共用同一方位。
      skybox.rotation.y=turn
      key.position.applyEuler(skybox.rotation)
    }
    key.color.set(tint)
    key.intensity=level
    edge.color.set(rim)
    edge.intensity=back
    sky.intensity=fill
    scene.environmentIntensity=env
    scene.environmentRotation.y=turn
    renderer.toneMappingExposure=exp
    floor.material.opacity=opacity
    renderer.shadowMap.needsUpdate=true
    document.body.dataset.light=i
  }
}

// 从车底实际投影生成两级软遮蔽，胎下增加接地暗边。
export function ground(root,{service=false}={}){
  const canvas=document.createElement('canvas'),raw=document.createElement('canvas')
  raw.width=canvas.width=1024
  raw.height=canvas.height=2048
  const ctx=raw.getContext('2d'), output=canvas.getContext('2d')
  const points=[]
  const v=new T.Vector3()
  root.updateMatrixWorld(true)
  root.traverse(o=>{
    if(!o.isMesh||!o.visible)return
    const pos=o.geometry.attributes.position
    const ix=o.geometry.index
    const verts=new Float32Array(pos.count*3)
    for(let i=0;i<pos.count;i++){
      v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
      if(!service&&i%8===0)points.push(v.clone())
      verts[3*i]=512+229*v.x
      verts[3*i+1]=v.y
      verts[3*i+2]=1024+229*v.z
    }
    ctx.beginPath()
    for(let i=0;i<(ix?.count||pos.count);i+=3){
      const a=(ix?ix.getX(i):i)*3,b=(ix?ix.getX(i+1):i+1)*3,c=(ix?ix.getX(i+2):i+2)*3
      if(verts[a+1]>.22||verts[b+1]>.22||verts[c+1]>.22)continue
      const ax=verts[a],bx=verts[b],cx=verts[c],ay=verts[a+2],by=verts[b+2],cy=verts[c+2]
      if((bx-ax)*(cy-ay)<(by-ay)*(cx-ax))continue
      ctx.moveTo(ax,ay)
      ctx.lineTo(bx,by)
      ctx.lineTo(cx,cy)
      ctx.closePath()
    }
    ctx.fill()
  })
  if(service){
    // 卸轮后，较高的制动鼓不应留下与胎面同等强的接地暗斑。
    const axle=root.getObjectByName('wheel_'+service).getWorldPosition(v)
    const x=512+229*axle.x,y=1024+229*axle.z
    const lift=ctx.createRadialGradient(x,y,24,x,y,80)
    lift.addColorStop(0,'#000b')
    lift.addColorStop(1,'transparent')
    ctx.globalCompositeOperation='destination-out'
    ctx.fillStyle=lift
    ctx.fillRect(x-80,y-80,160,160)
  }
  for(const [blur,alpha] of [[42,.57],[13,.52],[4,.23]]){
    output.filter='blur('+blur+'px)'
    output.globalAlpha=alpha
    output.drawImage(raw,0,0)
  }
  output.filter='none'
  output.globalAlpha=1
  for(const x of [-1,1])for(const z of [-1.92,1.479]){
    if(service===(z>0?'f':'r')+(x>0?'l':'r'))continue
    output.save()
    output.translate(512+229*x*(z>0?.777:.7367),1024+229*z)
    output.scale(z>0?62:67,30)
    const grad=output.createRadialGradient(0,0,.22,0,0,1)
    grad.addColorStop(0,'black')
    grad.addColorStop(1,'transparent')
    output.fillStyle=grad
    output.fillRect(-1,-1,2,2)
    output.restore()
  }
  const material=new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,depthWrite:false,toneMapped:false})
  const surface=new T.Mesh(new T.PlaneGeometry(1024/229,2048/229),material)
  surface.rotation.x=-Math.PI/2
  surface.position.y=-.0005
  surface.renderOrder=-9
  return {surface,points}
}

export function optimise(root,renderer){
  root.updateMatrixWorld(true)
  const batches=new Map()
  const configured=new Set()
  root.traverse(o=>{
    if(!o.isMesh)return
    const m=o.material
    o.castShadow=o.receiveShadow=true
    if(!configured.has(m)){
      configured.add(m)
      if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
      if(/^force_india_carbon/.test(m.name)){
        m.envMapIntensity=.52
        m.specularIntensity=.73
        m.clearcoat*=.68
      }
      if(/force_india_(sw_decals|decals|number_14)/i.test(m.name)){
        m.alphaTest=.26
        m.alphaToCoverage=true
        m.transparent=false
        m.depthWrite=true
        m.polygonOffset=true
        m.polygonOffsetFactor=-1
        m.polygonOffsetUnits=-1
      }
      if(m.transmission>0){
        m.transmission=0
        m.opacity=.23
        m.transparent=true
        m.depthWrite=false
      }
    }
    if(o.children.length||!o.geometry.index||m.transparent||o.isSkinnedMesh||o.morphTargetInfluences||/^(LED_|LCD_|mirror_)/.test(m.name))return
    if(/^(steer_|steering_wheel|wheel_|upright_|front_flap|drs_flap)/.test(o.name))return
    // 拆轮时，刹车盘、风道和轮毂虽同轴，也不能按同一金属材质合批。
    if(/^wheel_/.test(o.parent.name))return
    const k=o.parent.uuid+'-'+m.uuid+'-'+Object.keys(o.geometry.attributes).sort().join(',')
    if(!batches.has(k))batches.set(k,[])
    batches.get(k).push(o)
  })
  for(const group of batches.values()){
    if(group.length<2)continue
    const base=group[0], parent=base.parent
    const merged=mergeGeometries(group.map(o=>o.geometry.clone().applyMatrix4(o.matrix)))
    if(!merged)continue
    const mesh=new T.Mesh(merged,base.material)
    mesh.castShadow=mesh.receiveShadow=true
    mesh.name=base.name
    for(const o of group)parent.remove(o)
    parent.add(mesh)
  }
  return root
}
