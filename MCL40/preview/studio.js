/* 2026-12-26 · Codex。基于 R26/source/showroom.js 的反射棚和 W17 的遮蔽。 */
import * as T from 'three'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {HorizontalBlurShader} from 'three/addons/shaders/HorizontalBlurShader.js'
import {VerticalBlurShader} from 'three/addons/shaders/VerticalBlurShader.js'
import {RectAreaLightUniformsLib} from 'three/addons/lights/RectAreaLightUniformsLib.js'
import {Reflector} from 'three/addons/objects/Reflector.js'
import panels from './softboxes.json' with {type:'json'}

const cards=panels.body

const point=a=>new T.Vector3(...a)
const shroudName=/shroud|brake[ _]+(shield|cover)|drum[ _]+shell/i
const discName=/^Shroud[ _]•[ _]disc[ _]/
const rearName=/^Shroud[ _]•[ _]rear[ _]/
const pinName=/^Caliper[ _]•[ _]pin[ _]bank[ _]RL/
const frameName=/^Shroud[ _]•[ _]rear[ _]window[ _]frame[ _]RL/
const frontShell=/^Shroud[ _]•[ _]disc[ _](?:jacket|caliper[ _]duct)[ _]F[LR]$/
const jacket=name=>rearName.test(name)?3:discName.test(name)?2:shroudName.test(name)?1:0
// GLTFLoader 将节点名称中的空格清理为下划线，需同时支持原始名称和浏览器名称。
const cellName=/^Cell[ _]•[ _](?:monocoque|lower[ _]airbox)/
const fabricWeights=new Map([['Microfibre',.087],['Harness twill',.192]])
const lamps=T.ShaderChunk.lights_fragment_begin.replace('rectAreaLight = rectAreaLights[ i ];',[
  'rectAreaLight = rectAreaLights[ i ];',
  '#if UNROLLED_LOOP_INDEX < 3',
  'rectAreaLight.color *= lightPaths[ UNROLLED_LOOP_INDEX ];',
  '#endif'
].join('\n'))

function shade(m,lift) {
  // 满足可见的光路再叠加高光，避免车尾灯箱穿透整车照亮前翼。保持原材质透明度。
  m.customProgramCacheKey=()=>'MCL40-AO'
  m.onBeforeCompile=shader=>{
    shader.uniforms.lift=lift
    shader.vertexShader='attribute vec4 _mclao; varying float panelLight; varying vec3 lightPaths; uniform float lift;\n'+shader.vertexShader
      .replace('#include <begin_vertex>','#include <begin_vertex>\n panelLight=lift>=3.?mix(_mclao.x,1.,.55):_mclao.x; lightPaths=lift==1.?vec3(1.):_mclao.yzw;')
    shader.fragmentShader='varying float panelLight; varying vec3 lightPaths; uniform float lift;\n'+shader.fragmentShader
      .replace('#include <lights_fragment_begin>',lamps)
      .replace('#include <aomap_fragment>',[
        '#include <aomap_fragment>',
        'reflectedLight.indirectDiffuse*=panelLight;',
        'reflectedLight.indirectSpecular*=mix(.35,1.,panelLight);',
        '#ifdef USE_CLEARCOAT',
        'clearcoatSpecularIndirect*=mix(.52,1.,panelLight);',
        '#endif'
      ].join('\n'))
      .replace('#include <opaque_fragment>',[
        // Khronos Neutral 暗部呈二次衰减。仅补回中性深色的部分环境光，保留碳纹与暗色树脂层次。
        'float low=max(0.,min(outgoingLight.r,min(outgoingLight.g,outgoingLight.b)));',
        'float high=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b));',
        'outgoingLight+=mix(.405,.175,min(lift,1.))*(1.-smoothstep(.075,.19,high))*max(0.,sqrt(.16*low)-low);',
        '#include <opaque_fragment>'
      ].join('\n'))
  }
}

// GLTFLoader 为多材质紧固件增加一层纯容器。仅在它本地矩阵为单位阵且无运动时展开。
// 子网格仍然隶属原 Spin 或 Camber，后续只能在该转轴和同材质内合批。
function collectFasteners(root,identity){
  const groups=[]
  root.traverse(o=>{
    if(!o.isGroup || !/^(Spin|Camber)[FR][LR]$/.test(o.parent?.name))return
    if(!/^(Axle|Bobbin|Caliper|Hub)[ _]•[ _]/.test(o.name) || pinName.test(o.name))return
    if(o.matrix.equals(identity) && o.children.length>1 &&
      o.children.every(child=>child.isMesh && !child.children.length))groups.push(o)
  })
  for(const group of groups){
    const parent=group.parent
    parent.add(...group.children)
    parent.remove(group)
  }
  return groups.length
}

// 同一张原图可能有多个采样器。等所有使用者都已交给 WebGL 后释放解码位图。
// 仪表底图独立保留。设备丢失时由首页重载本地数据，重新取得全部纹理。
function releaseUploadedBitmaps(materials){
  const subscribers=new Map(),stats={unique:0,closed:0,decodedBytes:0,releasedBytes:0}
  if(!globalThis.ImageBitmap)return stats
  for(const mat of materials){
    for(const texture of Object.values(mat)){
      if(!texture?.isTexture || !(texture.image instanceof ImageBitmap))continue
      const image=texture.image
      if(!subscribers.has(image))subscribers.set(image,new Set())
      subscribers.get(image).add(texture)
    }
  }
  for(const [image,textures] of subscribers){
    stats.unique++
    const bytes=image.width*image.height*4
    stats.decodedBytes+=bytes
    if([...textures].some(t=>t.onUpdate))continue
    for(const texture of textures){
      texture.onUpdate=()=>{
        texture.onUpdate=null
        textures.delete(texture)
        if(!textures.size){
          image.close()
          stats.closed++
          stats.releasedBytes+=bytes
        }
      }
    }
  }
  return stats
}

export function optimise(root,renderer,lift) {
  const batches=new Map(),prepared=new Set(),residue=[]
  const maxFilter=Math.min(8,renderer.capabilities.getMaxAnisotropy())
  const stats={sourceMeshes:0,meshes:0,triangles:0,fabric:[],paint:[]}
  root.updateMatrixWorld(true)
  const identity=new T.Matrix4()
  stats.fasteners=collectFasteners(root,identity)
  root.traverse(o=>{
    if(!o.isMesh)return
    stats.sourceMeshes++
    const g=o.geometry,m=o.material
    stats.triangles+=(g.index?.count||g.attributes.position.count)/3
    const clear=/windscreen|glass|clear/i.test(m.name)
    const film=((m.transparent&&m.map)||m.alphaTest>0)&&!clear
    o.castShadow=!film && !clear
    o.receiveShadow=true
    if(!prepared.has(m)){
      prepared.add(m)
      for(const tex of [m.map,m.roughnessMap,m.normalMap,m.emissiveMap]){
        if(tex)tex.anisotropy=maxFilter
      }
      // 母版中的绒面权重来自 materials.py 和 cockpit.py。若导出器只保留白色光泽色，
      // 则恢复对应权重。已带权重的材质保持原值。
      if(fabricWeights.has(m.name) && m.sheen===1 && m.sheenColor?.toArray().every(c=>c===1)){
        m.sheen=fabricWeights.get(m.name)
        stats.fabric.push([m.name,m.sheen])
      }
      if(m.name.startsWith('MCL40 • ')){
        stats.paint.push({name:m.name,base:m.color.getHexString(),coat:m.clearcoat,
          roughness:m.clearcoatRoughness,specular:m.specularIntensity,
          normalMap:!!m.normalMap,roughnessMap:!!m.roughnessMap})
      }
      if(film){
        m.polygonOffset=true
        m.polygonOffsetFactor=-1
        m.polygonOffsetUnits=-1
        // 原件是连续透明度贴花，保留缩小时的笔画覆盖率。
        m.alphaTest=.01
        m.transparent=true
        m.depthWrite=false
        m.forceSinglePass=true
      }
      if(m.transmission>0){
        m.transmission=0
        m.opacity=.22
        m.transparent=true
      }
      if(m.transparent)m.depthWrite=false
      if(g.attributes._mclao)shade(m,lift)
    }
    // 前罩与进风口虽有同材质邻件，仍需独立的测量点。保留两孔、后窗和针阵元数据。
    if(o.children.length || !g.index || m.transparent || !o.parent || cellName.test(o.name) ||
      pinName.test(o.name) || frameName.test(o.name) || frontShell.test(o.name) ||
      /^(Mirror|LCD|Rev\d)/.test(o.parent.name) || /^Mirror /.test(m.name) ||
      o.isSkinnedMesh || o.morphTargetInfluences?.length)return
    const cover=jacket(o.name)
    // 不越过转轴、镜片、可拆罩壳和材质边界。属性格式也须完全相同。
    const sig=Object.entries(g.attributes).map(([key,a])=>[key,a.itemSize,a.normalized,a.array.constructor.name].join('/')).sort()
    // 保留贯孔盘自身的网格名，便于将其实际顶点与固定的盘罩相比较。
    const gallery=/^Rotor[ _]•[ _]open[ _]galleries/.test(o.name)
    const key=[o.parent.uuid,m.uuid,cover,gallery,...sig].join('-')
    if(!batches.has(key))batches.set(key,[])
    batches.get(key).push(o)
  })
  for(const batch of batches.values()){
    if(batch.length<2)continue
    const base=batch[0],parent=base.parent
    const geometries=batch.map(o=>o.matrix.equals(identity)?o.geometry:o.geometry.clone().applyMatrix4(o.matrix))
    const merged=mergeGeometries(geometries)
    if(!merged)continue
    const mesh=new T.Mesh(merged,base.material)
    mesh.castShadow=base.castShadow
    mesh.receiveShadow=base.receiveShadow
    mesh.name=base.name
    for(const o of batch){
      parent.remove(o)
      residue.push(o.geometry)
    }
    parent.add(mesh)
  }
  const retained=new Set()
  let triangles=0
  root.traverse(o=>{
    if(!o.isMesh)return
    retained.add(o.geometry)
    stats.meshes++
    triangles+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3
  })
  for(const g of residue)if(!retained.has(g))g.dispose()
  if(triangles!==stats.triangles)throw Error('合批前后网格面数不符')
  prepared.delete([...prepared].find(m=>m.name==='Telemetry'))
  stats.bitmaps=releaseUploadedBitmaps(prepared)
  return stats
}

function lightRoom(r,scene,axes) {
  const room=new T.Scene()
  const directCards=[]
  RectAreaLightUniformsLib.init()
  const pearl=[.945,.97,1],warm=[1,.706,.49]
  const longitudinal=[0,0,1],horizontal=[1,0,0],vertical=[0,1,0]
  room.background=new T.Color(.053,.068,.091)
  function panel(eye,aim,w,h,gain,tint=pearl,along=longitudinal,direct=0,reflection=gain>.1) {
    const c=new T.Color(...tint).multiplyScalar(gain)
    const surface=new T.MeshBasicMaterial({color:c,side:T.DoubleSide,toneMapped:false})
    const box=new T.Mesh(new T.PlaneGeometry(w,h),surface)
    const z=point(eye).sub(point(aim)).normalize(),y=z.clone().cross(point(along)).normalize()
    box.position.copy(point(eye))
    box.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(y.clone().cross(z),y,z))
    room.add(box)
    if(reflection){
      // 灯面位于实际摄影棚坐标，只有后视镜和地面反射相机能看到。车轮与尾翼仍正常遮挡。
      const card=box.clone()
      card.material=surface.clone()
      // 摄影棚的灯板局部 +Z 向外，朝向车身发光的是 −Z 面。
      card.material.side=T.BackSide
      card.geometry=box.geometry.clone()
      card.layers.set(2)
      scene.add(card)
    }
    if(direct){
      // 轮廓、尾部及前翼灯箱保留实际距离与视差，其余光箱由环境预滤波处理。
      const source=new T.RectAreaLight(new T.Color(...tint),direct,w,h)
      source.position.copy(box.position)
      source.quaternion.copy(box.quaternion)
      directCards.push(source)
      scene.add(source)
    }
  }
  // 卡片的方向与尺寸沿用 source/stage.py。强度按实时渲染曝光单独校准。
  for(const l of cards)panel(l.eye,l.aim,l.width,l.height,l.card,l.tint,l.along,l.direct)
  panel([.34,4.5,-.28],[0,.32,0],6.8,1.26,4.42)
  panel([-4.4,2.1,-1.51],[0,.43,-.36],5.85,1.73,6.15)
  panel([-3.2,.58,.84],[0,.42,-.45],4.3,.082,8.93,[.54,.73,1])
  panel([.25,2.19,-4.6],[0,.47,-1.51],3.4,.42,10.02,[1,.93,.84],horizontal)
  panel([-.23,3.58,1.4],[-.18,.53,.33],2.2,2.3,2.15)
  panel([-2.44,1.05,2.95],[0,.48,.47],2.31,.22,3.15,warm,vertical,0,false)
  panel([4,2.35,-.99],[0,.523,-.36],5.8,1.48,4.7)
  panel([.835,4.44,.26],[0,.62,.02],6.18,.207,8.2)
  panel([-.647,.416,3.849],[0,.22,1.874],1.948,.344,6.15,[.749,.872,1],horizontal)
  panel([.912,.879,3.107],[.11,.401,1.984],.842,.237,9.8,[1,.93,.84],horizontal)
  panel([-2.2,2.75,-.09],[0,.6,0],5.75,.24,.003)
  panel([2.46,2.41,.4],[0,.5,.18],5.48,.32,.004)
  panel([0,-.08,0],[0,1,0],27,27,.058)
  const gen=new T.PMREMGenerator(r)
  const env=gen.fromScene(room,.016,.04,33,{size:256})
  scene.environment=env.texture
  scene.environmentIntensity=.74
  gen.dispose()
  room.children.forEach(mesh=>{mesh.material.dispose();mesh.geometry.dispose()})
  const key=new T.DirectionalLight(0xf1f4ff,1.31)
  key.position.set(-1.65,5.2,-1.1)
  key.castShadow=true
  key.shadow.mapSize.set(2048,2048)
  Object.assign(key.shadow.camera,{left:-3.38,right:3.38,bottom:-3.38,top:3.38,near:.1,far:12})
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.bias=-.00022
  key.shadow.normalBias=.0019
  const rim=new T.DirectionalLight(0xffdebe,.23)
  rim.position.set(1.05,1.7,3.8)
  scene.add(key,rim,new T.HemisphereLight(0xe6f0ff,0x685e54,.32))
  // 复用已有的三盏矩形灯，避免切换底板机位时改变灯数、触发所有材质的重新编译。
  // 仰视时停用顶置灯的静态可见度，按 stage.py 的 Lift 组灯位和尺寸重新布光。
  const lift={value:0}
  const underbody=[
    {eye:[-.36,-2.51,-.36],aim:[0,0,-.26],width:5.24,height:1.09,tint:pearl,direct:7.1},
    {eye:[1.18,-2.09,.475],aim:[0,.11,.43],width:4.78,height:.411,tint:[.665,.8,1],direct:10.8},
    {eye:[-1.384,-1.231,.711],aim:[0,.13,.611],width:4.27,height:.221,tint:[1,.93,.84],direct:14.9}
  ]
  // 拆解状态复用两盏工作台灯和第一盏外壳轮廓灯，光路采样与此处共用灯位。
  const workshop=[...panels.bench,cards[0]]
  // 轮胎、导风罩和车身移出后，拆解台上的三盏灯分别勾出盘罩、倒角和贯孔。
  const wheelLights=[
    {eye:[-1.33,1.13,-1.47],aim:[-.75,.4,-1.68],width:.95,height:.48,tint:pearl,direct:4.9},
    {eye:[-.35,.71,-2.28],aim:[-.745,.48,-1.8],width:.56,height:.23,tint:[1,.9,.78],direct:5.8,along:vertical},
    {eye:[-.54,.35,-1.17],aim:[-.755,.35,-1.68],width:.66,height:.16,tint:[.7,.83,1],direct:6.9,along:vertical}
  ]
  // 左后检视从轮轴下方看向车头。围绕真实后轴移灯，在开窗外缘补一条低位轮廓光。
  const rearPoint=([x,y,z])=>[x+axes.front.x-axes.rear.x,y+axes.rear.y-axes.front.y,axes.rear.z+axes.front.z-z]
  const rearLights=wheelLights.map(l=>({...l,eye:rearPoint(l.eye),aim:rearPoint(l.aim)}))
  rearLights[1].eye=[-.45,.19,axes.rear.z+.58]
  function lighting(on,bench,disc,rear) {
    const mode=on?1:bench?2:rear?4:disc?3:0
    if(lift.value===mode)return
    lift.value=mode
    const panels=on?underbody:bench?workshop:rear?rearLights:disc?wheelLights:cards
    for(const [i,source] of directCards.entries()){
      const panel=panels[i]
      const z=point(panel.eye).sub(point(panel.aim)).normalize()
      const y=z.clone().cross(point(panel.along||longitudinal)).normalize()
      source.position.copy(point(panel.eye))
      source.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(y.clone().cross(z),y,z))
      source.color.setRGB(...panel.tint)
      source.width=panel.width
      source.height=panel.height
      source.intensity=panel.direct
    }
    key.position.y=on?-5.2:5.2
    key.intensity=on?.68:1.31
    key.shadow.normalBias=on?.0011:.0019
  }
  return {lift,lighting}
}

function sweep(envMap) {
  // 无缝棚景与远端底色相接，俯视时仍能看清前翼和扩散器轮廓。
  const floor=new T.Group()
  const surface=new T.PlaneGeometry(28,28,140,140)
  const pos=surface.attributes.position,colors=[]
  const c=new T.Color(),edge=new T.Color(0x0d1018)
  const mid=new T.Color(0x20232d),center=new T.Color(0x252831)
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i)+.22,y=pos.getY(i)-.34
    const dist=Math.hypot(x,y*.79)
    c.copy(center).lerp(mid,T.MathUtils.smoothstep(dist,.5,4.6)).lerp(edge,T.MathUtils.smoothstep(dist,3.75,8.5))
    colors.push(c.r,c.g,c.b,1-T.MathUtils.smoothstep(Math.hypot(x,y),3.2,8.9))
  }
  surface.setAttribute('color',new T.Float32BufferAttribute(colors,4))
  // 和 Cycles 棚景相同的细颗粒哑光地面，预计算微表面图，使用各向异性过滤。
  const grain=new Uint8Array(256*256*4)
  T.MathUtils.seededRandom(40)
  for(let i=0;i<grain.length;i+=4){
    const r=T.MathUtils.seededRandom()
    grain.set([255*r,234+21*r,0,255],i)
  }
  const finish=new T.DataTexture(grain,256,256)
  finish.wrapS=finish.wrapT=T.RepeatWrapping
  finish.repeat.setScalar(28*119/256)
  finish.minFilter=T.LinearMipmapLinearFilter
  finish.magFilter=T.LinearFilter
  finish.generateMipmaps=true
  finish.anisotropy=4
  finish.needsUpdate=true
  const mat=new T.MeshPhysicalMaterial({vertexColors:true,metalness:.033,roughness:.365,envMap,envMapIntensity:.51,
    roughnessMap:finish,bumpMap:finish,bumpScale:.000043,
    specularIntensity:.66,transparent:true,depthWrite:false})
  const ground=new T.Mesh(surface,mat)
  ground.renderOrder=-4
  ground.rotation.x=-Math.PI/2
  ground.position.y=-.0025
  const shadow=new T.Mesh(new T.PlaneGeometry(12,12),new T.ShadowMaterial({opacity:.035,depthWrite:false}))
  shadow.rotation.x=-Math.PI/2
  shadow.position.y=-.0019
  shadow.receiveShadow=true
  shadow.renderOrder=-2
  floor.add(ground,shadow)
  return floor
}

function soften(renderer) {
  // 接地阴影和地面反射共用 Three.js 两次一维高斯滤波，避免采样粗糙 mip 层时出现方块。
  const horizontal=new T.ShaderMaterial(HorizontalBlurShader)
  const vertical=new T.ShaderMaterial(VerticalBlurShader)
  const blurScene=new T.Scene(),blurCamera=new T.OrthographicCamera(-1,1,1,-1,0,2)
  blurCamera.position.z=1
  const quad=new T.Mesh(new T.PlaneGeometry(2,2),horizontal)
  blurScene.add(quad)
  return (from,to,temp,h,v)=>{
    horizontal.uniforms.tDiffuse.value=from.texture
    vertical.uniforms.tDiffuse.value=temp.texture
    horizontal.uniforms.h.value=h
    vertical.uniforms.v.value=v
    quad.material=horizontal
    renderer.setRenderTarget(temp)
    renderer.render(blurScene,blurCamera)
    quad.material=vertical
    renderer.setRenderTarget(to)
    renderer.render(blurScene,blurCamera)
  }
}

function floorGloss(renderer,scene,floor,blur) {
  // 平面反射相机只画车和有效灯面。较远的灯面倒影在粗糙地面上逐渐扩散。
  const ground=floor.children[0]
  const probe=new Reflector(ground.geometry,{textureWidth:704,textureHeight:352,samples:0,clipBias:.0001})
  probe.position.copy(ground.position)
  probe.quaternion.copy(ground.quaternion)
  probe.camera.layers.enable(2)
  probe.updateMatrixWorld(true)
  const tex=probe.getRenderTarget().texture
  if(!renderer.extensions.has('EXT_color_buffer_float'))tex.type=T.UnsignedByteType
  tex.generateMipmaps=true
  tex.minFilter=T.LinearMipmapLinearFilter
  const enabled={value:0}
  const target=probe.getRenderTarget()
  const swap=()=>new T.WebGLRenderTarget(352,176,{type:tex.type,depthBuffer:false})
  const smooth=swap(),broad=swap(),temp=swap()
  const {textureMatrix}=probe.material.uniforms
  ground.material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,{textureMatrix,tDiffuse:{value:smooth.texture},tBroad:{value:broad.texture},reflectFloor:enabled})
    shader.vertexShader='uniform mat4 textureMatrix; varying vec4 floorUV;\n'+shader.vertexShader
      .replace('#include <begin_vertex>','#include <begin_vertex>\n floorUV=textureMatrix*vec4(position,1.);')
    shader.fragmentShader='uniform sampler2D tDiffuse,tBroad; uniform float reflectFloor; varying vec4 floorUV;\n'+shader.fragmentShader
      .replace('#include <opaque_fragment>',[
        'if(reflectFloor>.5){',
        '  vec2 projected=floorUV.xy/floorUV.w;',
        '  float grazing=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);',
        '  vec4 closeLight=texture2D(tDiffuse,projected);',
        '  vec4 broadLight=texture2D(tBroad,projected);',
        '  float spread=smoothstep(.02,.65,max(closeLight.r,max(closeLight.g,closeLight.b)));',
        '  vec4 reflected=mix(closeLight,broadLight,.33+.58*spread);',
        '  float fresnel=.022+.165*pow(grazing,4.);',
        '  outgoingLight=outgoingLight*(1.-.39*reflected.a)+reflected.rgb*fresnel;',
        '}',
        '#include <opaque_fragment>'
      ].join('\n'))
  }
  let count=0,last=-Infinity
  const previous=new T.Matrix4(),matrix=new T.Matrix4()
  function update(camera,animated,inside,dirty) {
    enabled.value=0
    if(!floor.visible || !camera.isPerspectiveCamera || inside || camera.position.y<floor.position.y+.015)return
    if(probe.position.y!==floor.position.y+ground.position.y){
      probe.position.y=floor.position.y+ground.position.y
      probe.updateMatrixWorld(true)
      previous.identity()
    }
    enabled.value=1
    const time=performance.now()
    matrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    if(count && matrix.equals(previous) && (!dirty || (animated && time-last<100)))return
    const background=scene.background,shadow=renderer.shadowMap.needsUpdate,output=renderer.getRenderTarget()
    try{
      floor.visible=false
      scene.background=null
      renderer.shadowMap.needsUpdate=false
      probe.onBeforeRender(renderer,scene,camera)
      blur(target,smooth,temp,.0047,.0094)
      blur(smooth,broad,temp,.013,.026)
      previous.copy(matrix)
      count++
      last=time
    }finally{
      scene.background=background
      renderer.setRenderTarget(output)
      renderer.shadowMap.needsUpdate=shadow
      floor.visible=true
    }
  }
  return {update,mute:()=>{enabled.value=0},target,get count(){return count}}
}

function contactMap(renderer,scene,floor,blur) {
  const w=4.28,h=6.42
  const camera=new T.OrthographicCamera(-w/2,w/2,h/2,-h/2,.001,.58)
  camera.position.set(0,-.004,-.31)
  camera.up.set(0,0,1)
  camera.lookAt(0,.7,-.31)
  const depth=new T.MeshDepthMaterial({side:T.DoubleSide})
  const source=new T.WebGLRenderTarget(512,768)
  const swap=()=>new T.WebGLRenderTarget(512,768,{depthBuffer:false})
  const temp=swap(),edge=swap(),broad=swap()
  const mat=new T.ShaderMaterial({
    uniforms:{sharp:{value:edge.texture},soft:{value:broad.texture}},
    transparent:true,depthWrite:false,side:T.DoubleSide,forceSinglePass:true,
    vertexShader:'varying vec2 vUv; void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:[
      'uniform sampler2D sharp,soft; varying vec2 vUv;',
      'void main(){',
      'float closeDepth=texture2D(sharp,vUv).r;',
      'float broadDepth=texture2D(soft,vUv).r;',
      'float contact=1.-(1.-.91*pow(closeDepth,3.8))*(1.-.81*broadDepth);',
      'gl_FragColor=vec4(.002,.003,.005,contact);',
      '}'
    ].join('\n')
  })
  const stain=new T.Mesh(new T.PlaneGeometry(w,h),mat)
  stain.position.set(0,-.0009,-.31)
  stain.rotation.x=Math.PI/2
  stain.renderOrder=-1
  floor.add(stain)
  // 正交深度直接取自当前姿态，滚动不重复烘焙。拆轮和转向后重新计算接地。
  return ()=>{
    const old=renderer.getRenderTarget(),background=scene.background
    const visible=floor.visible,shadow=renderer.shadowMap.needsUpdate
    camera.position.y=floor.position.y-.004
    try{
      floor.visible=false
      renderer.shadowMap.needsUpdate=false
      scene.background=new T.Color(0)
      scene.overrideMaterial=depth
      renderer.setRenderTarget(source)
      renderer.render(scene,camera)
      blur(source,edge,temp,.014/w,.014/h)
      blur(edge,broad,temp,.033/w,.033/h)
      blur(broad,broad,temp,.062/w,.062/h)
    }finally{
      scene.background=background
      scene.overrideMaterial=null
      floor.visible=visible
      renderer.shadowMap.needsUpdate=shadow
      renderer.setRenderTarget(old)
    }
  }
}

export function studio(canvas,axes) {
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance'})
  renderer.outputColorSpace=T.SRGBColorSpace
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=1.08
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.needsUpdate=true
  const scene=new T.Scene()
  const horizon=new T.Color(0x030711)
  scene.background=horizon
  const lights=lightRoom(renderer,scene,axes)
  const floor=sweep(scene.environment)
  const fill=new T.DirectionalLight(0xe8f1ff,0)
  fill.position.set(.35,.51,1.5)
  // 用鼻锥投影面积近似漆面的一次暖色反弹，给 Halo 下缘和座舱内侧补光。
  const bounce=new T.RectAreaLight(new T.Color(1,.195,.027),.95,.365,.87)
  bounce.position.set(0,axes.rack[1]+.03,axes.rack[2]-.55)
  bounce.rotation.x=Math.PI*.5
  scene.add(floor,fill,bounce)
  const blur=soften(renderer)
  return {renderer,scene,floor,fill,bounce,horizon,...lights,contact:contactMap(renderer,scene,floor,blur),
    gloss:floorGloss(renderer,scene,floor,blur)}
}

export function cutaway(root) {
  const rack=root.getObjectByName('Rack')
  const pieces=[],covers=[],illumination=[]
  let profile=0,station='FL'
  root.traverse(o=>{
    if(!o.isMesh)return
    let wheel=false,carrier=false,spin=false,axle='',cover=0,power=false,cooler=false
    let pinBank=false,windowFrame=false,pins=0,windows=0
    for(let p=o;p;p=p.parent){
      if(p===rack)wheel=true
      if(p.name==='CarrierFL' || p.name==='CarrierRL')carrier=true
      if(p.name==='SpinFL' || p.name==='SpinRL')spin=true
      if(p.name==='CamberFL' || p.name==='CamberRL')axle=p.name.slice(-2)
      if(pinName.test(p.name))pinBank=true
      if(frameName.test(p.name))windowFrame=true
      if(p.userData.pins)pins=Number(p.userData.pins)
      if(p.userData.windows)windows=Number(p.userData.windows)
      // 多材质螺钉在 GLTFLoader 中拆成网格子级，需沿父层读取盘罩名称。
      cover=Math.max(cover,jacket(p.name))
      // 下侧小支撑属于外部进气口。整车保留独立节点，拆罩时和外壳一起移开。
      if(p.name==='Powertrain' || /^Cell[ _]•[ _]monocoque/.test(p.name))power=true
      if(p.name==='CoolerL' || p.name==='CoolerR')cooler=true
    }
    if(cover)covers.push(o)
    if(power && o.geometry.attributes._mclbench){
      // 拆解状态只有约五万个顶点改变。按机位改写既有缓冲，不随帧重复上传。
      const g=o.geometry
      const { _mclao:field, _mclbench:bench, _mclheaders:headers }=g.attributes
      const states=[field.array.slice(),bench.array,headers?.array]
      illumination.push({field,states})
      g.deleteAttribute('_mclbench')
      g.deleteAttribute('_mclheaders')
    }
    pieces.push({o,wheel,carrier,spin,axle,cover,power,cooler,pinBank,windowFrame,pins,windows})
  })
  function set(item,shroud) {
    station=item.id==='RearBrake'?'RL':'FL'
    const target=item.id==='Headers'?2:item.power?1:0
    if(profile!==target){
      for(const {field,states} of illumination){
        if(!states[target])continue
        field.array.set(states[target])
        field.needsUpdate=true
      }
      profile=target
    }
    for(const entry of pieces){
      const {o,wheel,carrier,spin,axle,cover,power,cooler}=entry
      if(item.isolate)o.visible=wheel
      else if(item.power)o.visible=power && !(item.id==='Headers' && cooler)
      else if(item.id==='Shield' || item.id==='RearBrake'){
        const ownCover=cover===(station==='RL'?3:2)
        o.visible=axle===station && !carrier && (!cover || (ownCover && !shroud))
      }else if(item.id==='Rotor')o.visible=axle==='FL' && spin && !carrier && !cover
      else o.visible=!(cover && shroud) && !(item.id==='Brake' && axle==='FL' && (carrier || cover===2))
    }
  }
  function sample() {
    // 只在验收时统计活动状态实际上传的顶点数量和数值。
    let count=0,total=0,wrong=0
    for(const {field,states} of illumination){
      if(!states[profile])continue
      count+=field.count
      for(let i=0;i<field.array.length;i++){
        total+=field.array[i]
        if(field.array[i]!==states[profile][i])wrong++
      }
    }
    return {profile,count,total,wrong}
  }
  function brakeSample() {
    // 与源模型的每个可见三角面核对，并跟踪实际几何上的参考点。
    const counts={carrier:0,rotating:0,stationary:0,jacket:0,outer:0,other:0}
    const anchors={}
    let duct=null
    let galleries=0,pinBank=0,ventCloth=0,pins=0,windows=0
    const rear=station==='RL'
    for(const entry of pieces){
      const {o,carrier,spin,axle,cover}=entry
      if(!o.visible)continue
      const group=axle!==station?'other':carrier?'carrier':spin?'rotating':
        cover===(rear?3:2)?'jacket':cover?'outer':'stationary'
      const geometry=o.geometry
      const triangles=(geometry.index?.count||geometry.attributes.position.count)/3
      counts[group]+=triangles
      if(axle!==station || carrier)continue
      const name=o.name.replaceAll('_',' ')
      const shield=rear?entry.windowFrame:name.startsWith('Shroud • disc jacket')
      const inlet=!rear && name==='Shroud • disc caliper duct FL'
      if(inlet){
        const m=o.material
        duct={triangles,material:m.name,mouths:o.userData.vent_mouths,centresMM:o.userData.mouth_centres_mm,
          base:!!m.map,normal:!!m.normalMap,roughness:!!m.roughnessMap}
      }
      const key=name.startsWith('Rotor • open galleries')?'rotor':shield?'shield':inlet?'duct':
        entry.pinBank?'pins':group==='stationary' && o.material.name===(rear?'Caliper • rear anodised':'Caliper • billet')?'caliper':''
      if(key==='rotor')galleries+=triangles
      if(entry.pinBank){
        pinBank+=triangles
        pins=Math.max(pins,entry.pins)
      }
      if(entry.windowFrame)windows=Math.max(windows,entry.windows)
      if(o.material.name==='Brake • vent cloth')ventCloth+=triangles
      if(key && !anchors[key]){
        anchors[key]=new T.Vector3().fromBufferAttribute(geometry.attributes.position,0)
          .applyMatrix4(o.matrixWorld).toArray()
      }
    }
    return {station,counts,anchors,galleries,...(rear?{pinBank,ventCloth,pins,windows}:{duct})}
  }
  return {set,sample,brakeSample,hasShroud:covers.length>0}
}

