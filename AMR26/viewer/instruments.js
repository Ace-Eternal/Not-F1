// 2026-12-26 Codex · 复用 interior/lcd.py 的版面和颜色，数值只作展示。
import * as T from 'three'

const mint='#85dbcb', lime='#bbee41', white='#f2fafc', slate='#264043'
const lamps=['#43dd8c','#ff4840','#559aff']
const ratio=[0,99,134,171,205,240,272,299,340]

export function telemetry(speed,aero){
  const gear=ratio.findIndex(v=>v>=speed)
  const rpm=gear ? Math.round(3500+9000*speed/ratio[gear]) : 3500
  const lit=T.MathUtils.clamp(Math.floor((rpm-8500)/265),0,15)
  return {speed,aero,gear,rpm,lit,soc:94-Math.round(speed*.07)}
}

export function instruments(root){
  const board=document.createElement('canvas')
  board.width=1024
  board.height=576
  const ctx=board.getContext('2d')
  const tex=new T.CanvasTexture(board)
  tex.colorSpace=T.SRGBColorSpace
  tex.flipY=false
  tex.anisotropy=4
  const screen=new T.MeshBasicMaterial({name:'LCD_14',map:tex,toneMapped:false,side:T.DoubleSide})
  const diodes=new Map()
  const flags=new Map()
  let panelCount=0, memo='', last
  root.traverse(o=>{
    if(!o.isMesh)return
    const name=o.material.name
    if(name==='LCD_14'){
      o.material=screen
      panelCount++
    }
    if(/^LED_\d\d$/.test(name)){
      const n=Number(name.slice(-2))-1
      if(!diodes.has(n))diodes.set(n,new T.MeshBasicMaterial({name,toneMapped:false,side:T.DoubleSide}))
      o.material=diodes.get(n)
    }
    if(/^FLAG_[LR][123]$/.test(name)){
      const light=new T.MeshBasicMaterial({name,toneMapped:false,side:T.DoubleSide})
      flags.set(name,light)
      o.material=light
    }
  })
  function box(x,y,w,h,color){
    ctx.fillStyle=color
    ctx.fillRect(x,y,w,h)
  }
  function text(x,y,str,px,color=white){
    ctx.font='bold '+px+'px Consolas, monospace'
    const m=ctx.measureText(str)
    ctx.fillStyle=color
    ctx.fillText(str,x-m.width/2,y+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2)
  }
  // 展厅使用演示数据。赛道传入实时遥测，挡位、转速和电量直接取自游戏物理。
  function paint(speed,aero,live){
    const state=live?[speed,aero,live.rpm,live.gear,live.soc,live.lap,live.delta,live.mode,live.brake].join('_'):speed+'_'+aero
    if(memo===state)return
    memo=state
    last=live||telemetry(speed,aero)
    const {rpm,gear,lit,soc}=last
    box(0,0,1024,576,'#060c10')
    box(386,22,252,242,'#487778')
    box(390,26,244,234,'#102325')
    for(const y of [282,426])box(18,y,988,4,slate)
    for(const x of [357,665])box(x,301,3,107,slate)
    text(512,144,gear||'N',320)
    text(197,52,'SPEED',52,mint)
    text(197,157,speed,157)
    text(197,244,'KM/H',44)
    text(826,52,'RPM',52,mint)
    text(826,157,rpm,113)
    for(let i=0;i<15;i++){
      const color=lamps[Math.floor(i/5)]
      box(684+i*19,226,15,26,i<lit?color:'#273543')
      diodes.get(i)?.color.set(color).multiplyScalar(i<lit?1.75:.038)
    }
    // 预览时两侧三枚状态灯跟随翼片行程，未声称还原真实车队的信号定义。
    for(const [key,light] of flags){
      const active=aero>=(Number(key.slice(-1))-1)*33+1
      light.color.set(aero===100?'#61c0ff':'#ffc245').multiplyScalar(active?1.6:.014)
    }
    for(const [x,name,value,color] of [[188,live?'BRK':'BB',live?live.brake+'%':'55.7%'],[512,'SOC',soc+'%',lime],[844,'LAP',live?live.lap:'14/56',white]]){
      text(x,320,name,43,mint)
      text(x,381,value,78,color)
    }
    box(23,450,257,103,'#30260e')
    text(153,502,live?live.mode:'STR 4',66,'#ffc245')
    text(495,503,live?live.delta:(-speed*.00042).toFixed(3),live?79:93,lime)
    box(708,450,293,103,aero?'#005c4e':'#254246')
    text(856,481,'AERO',47)
    text(856,530,aero===100?'OPEN':aero?aero+'%':'CLOSED',49,lime)
    tex.needsUpdate=true
  }
  return {paint,report:()=>({...last,panelCount,diodes:diodes.size,flags:flags.size})}
}

// 由各镜面真实中心、顶点法线和观察位置求反射主光线，镜头模拟凸面广角。
export function mirrors(root,renderer,scene){
  const cameras=[]
  root.updateMatrixWorld(true)
  root.traverse(o=>{
    if(!o.isMesh||!/^mirror_[LR]$/.test(o.material.name))return
    const p=new T.Box3().setFromObject(o).getCenter(new T.Vector3())
    const n=new T.Vector3()
    const a=o.geometry.attributes.normal
    for(let i=0;i<a.count;i++)n.add(new T.Vector3().fromBufferAttribute(a,i))
    n.normalize().applyNormalMatrix(new T.Matrix3().getNormalMatrix(o.matrixWorld))
    const mirror=new T.PerspectiveCamera(13.25,3.6,.035,50)
    const rt=new T.WebGLRenderTarget(720,200,{samples:2})
    // 车手向前看，镜中左右反向，渲染目标的 V 原点在下方。
    rt.texture.repeat.set(-1,-1)
    rt.texture.offset.set(1,1)
    o.material=new T.MeshBasicMaterial({name:o.material.name,map:rt.texture,side:T.DoubleSide,color:0xe7f7ff})
    o.castShadow=false
    cameras.push({name:o.material.name,p,n,mirror,rt,o})
  })
  let passes=0
  function reflect(eye){
    const bg=scene.background
    scene.background=new T.Color([0xd8e1e6,0xcee6f5,0x526265,0x96bace][+document.body.dataset.light])
    for(const {o} of cameras)o.visible=false
    const target=renderer.getRenderTarget()
    for(const {p,n,mirror,rt} of cameras){
      const dir=p.clone().sub(eye).normalize().reflect(n)
      mirror.position.copy(p)
      mirror.lookAt(p.clone().add(dir))
      renderer.setRenderTarget(rt)
      renderer.render(scene,mirror)
      passes++
    }
    renderer.setRenderTarget(target)
    scene.background=bg
    for(const {o} of cameras)o.visible=true
  }
  return {reflect,report:(probe=false)=>cameras.map(({name,p,n,mirror,rt})=>{
    const stats={name,center:p.toArray(),normal:n.toArray(),ray:mirror.getWorldDirection(new T.Vector3()).toArray(),passes}
    if(probe){
      const data=new Uint8Array(rt.width*rt.height*4)
      renderer.readRenderTargetPixels(rt,0,0,rt.width,rt.height,data)
      const pixels=new Set()
      for(let i=0;i<data.length;i+=4)pixels.add(data[i]+(data[i+1]<<8)+(data[i+2]<<16))
      stats.colors=pixels.size
      stats.hash=data.reduce((h,b)=>Math.imul(h^b,16777619)>>>0,2166136261)
    }
    return stats
  })}
}
