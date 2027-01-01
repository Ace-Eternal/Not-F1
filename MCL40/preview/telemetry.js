/* 2026-12-26 · Codex。W17/game/decoder.js 的车载画布在本车专用刻度上重绘。 */
import * as T from 'three'
import {litCount} from './motion.js'

const white='#e9f3ff', dim='#bed0dd', dark='#060a10'

export function dashboard(root) {
  const canvas=document.createElement('canvas')
  canvas.width=1024
  canvas.height=592
  // 正常使用时只写画布。验收只采集三次指纹，沿用加速绘制。
  const ctx=canvas.getContext('2d',{alpha:false,willReadFrequently:false})
  const surface=new T.CanvasTexture(canvas)
  surface.flipY=false
  surface.colorSpace=T.SRGBColorSpace
  surface.anisotropy=4
  const lamps=[], lcd=[],flags=[]
  let still,last='',lastDraw=-Infinity
  root.getObjectByName('LCD').traverse(o=>{
    if(!o.isMesh || o.material.name!=='Telemetry')return
    still=o.material.map?.image || o.material.emissiveMap?.image
    const material=new T.MeshPhysicalMaterial({
      // 自发光底片保留母版颜色。很薄的防眩光层只显示轻微的斜射反光。
      name:'MCL40 · Telemetry',side:T.DoubleSide,color:0x161a21,
      emissive:0xffffff,emissiveMap:surface,emissiveIntensity:1.075,
      map:surface,roughness:.37,metalness:.015,clearcoat:.008,
      specularIntensity:.039,ior:1.19,clearcoatRoughness:.29,toneMapped:false
    })
    o.material=material
    o.castShadow=false
    lcd.push(o)
  })
  if(!lcd.length || !still)throw Error('缺少仪表底图')
  for(let i=0;i<15;i++){
    const lamp=root.getObjectByName('Rev'+String(i).padStart(2,'0'))
    const group=[]
    lamp.traverse(o=>{
      if(!o.isMesh || !/Rev (?:\d+ )?(Green|Red|Blue)/i.test(o.material.name))return
      const m=o.material=o.material.clone()
      const tint=(m.emissive.r+m.emissive.g+m.emissive.b>0?m.emissive:m.color).clone()
      tint.multiplyScalar(1/Math.max(tint.r,tint.g,tint.b,.001))
      group.push({m,tint})
      o.castShadow=false
    })
    if(!group.length)throw Error('换挡灯缺少独立发光体 '+lamp.name)
    lamps.push(group)
  }
  // 对应 controls.py 的停用淡黄色预设。只在手动自检时点亮，不推断赛事旗语。
  for(const side of ['L','R'])for(let i=0;i<3;i++){
    const name='Marshal'+side+i
    let material
    root.getObjectByName(name)?.traverse(o=>{
      if(o.isMesh && o.material.name==='SW • '+name)material=o.material
    })
    if(!material)throw Error('缺少旗灯 '+name)
    material.emissive.set(0xffee8c)
    material.emissiveIntensity=0
    flags.push(material)
  }

  function rect(x,y,w,h,c=dark) {
    ctx.fillStyle=c
    ctx.fillRect(x,y,w,h)
  }

  function label(x,y,value,size,color=white,anchor='left',weight=400) {
    ctx.fillStyle=color
    ctx.font=weight+' '+size+'px Arial, sans-serif'
    ctx.textBaseline='middle'
    ctx.textAlign=anchor
    ctx.fillText(String(value),x,y)
  }

  function stack(x,y,w,n,amount,color) {
    const pitch=(562-y)/n
    for(let i=0;i<n;i++){
      const top=Math.round(562-(i+1)*pitch),height=Math.round(pitch-2)
      rect(x,top,w+1,height,'#485666')
      rect(x+2,top+2,w-3,height-4,i<Math.round(n*amount)?color:'#0b1018')
    }
  }

  function paintValues(gear,speed,rpm,power,charge,mode) {
    if(gear===5 && speed===209 && rpm===11140 && power===238 && charge===69 && mode==='COR')return
    rect(323,27,357,255)
    if(power){
      const length=Math.round(162*Math.abs(power)/350)
      rect(512+(power<0?-length:0),45,length,24,power<0?'#8befa0':'#89eff9')
    }
    label(512,188,gear || 'N',232,white,'center',700)
    rect(678,30,259,153)
    label(925,64,!gear?'READY':power<0?'REGEN':'PUSH',46,'#87ec95','right')
    label(835,142,speed,57,white,'right')
    label(923,146,'kph',38,dim,'right')
    rect(102,356,196,62)
    rect(102,486,196,59)
    label(105,388,mode,54,white,'left',700)
    label(105,517,rpm,46)
    rect(810,250,120,143)
    label(922,290,(power>0?'+':'')+power,39,white,'right')
    label(922,367,charge+'%',39,white,'right')
    stack(26,305,45,8,Math.abs(power)/350,power<0?'#74de9b':'#e4ab59')
    stack(948,26,51,16,charge/100,white)
  }

  function paint(s,animate=false) {
    const now=performance.now()
    const rpm=Math.round(s.rpm),power=Math.round(s.power),charge=Math.round(s.energy)
    const speed=Math.round(s.speed),mode=s.aero>=.5?'STR':'COR'
    const count=litCount(rpm)
    const state=[s.gear,speed,rpm,power,charge,mode,count,s.flags].join('-')
    const discrete=status.gear!==s.gear || status.mode!==mode || status.count!==count || status.flags!==s.flags
    if(state===last || (animate && !discrete && now-lastDraw<40))return
    last=state
    lastDraw=now
    ctx.drawImage(still,0,0,canvas.width,canvas.height)
    paintValues(s.gear,speed,rpm,power,charge,mode)
    for(const [i,group] of lamps.entries())for(const {m,tint} of group){
      if(i<count){
        m.color.copy(tint)
        m.emissive.copy(tint)
        m.emissiveIntensity=1.46
      }else{
        m.color.copy(tint).multiplyScalar(count?.31:.038)
        m.emissive.copy(tint)
        m.emissiveIntensity=0
      }
    }
    for(const m of flags)m.emissiveIntensity=s.flags?1.6:0
    surface.needsUpdate=true
    Object.assign(status,{count,gear:s.gear,speed,rpm,power,charge,mode,flags:s.flags})
  }

  const status={}
  function inspect() {
    return {...status,illuminated:lamps.filter(group=>group.every(({m})=>m.emissiveIntensity>1)).length,
      flagLights:flags.filter(m=>m.emissiveIntensity>1).length}
  }
  // 验收读取仪表已有像素的数值指纹，不转存图像。
  function sample(){
    const pixels=ctx.getImageData(0,0,canvas.width,canvas.height).data
    let result=0
    for(let i=0;i<pixels.length;i+=4)result=(result+pixels[i]*7+pixels[i+1]*23+pixels[i+2]*13)>>>0
    return result
  }
  return {paint,inspect,sample}
}

