/* 2026-12-26 · Codex。沿用 R26 的相机切换和 W17 图集，浏览图库时不读取三维资源。 */
import {panel} from './motion.js'

const config=window.exhibit
const $=id=>document.getElementById(id)
const {shots}=config
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v))
const nextFrame=()=>new Promise(resolve=>requestAnimationFrame(resolve))
const two=n=>String(n).padStart(2,'0')
const scene=$('scene'),photo=$('photo'),picture=$('picture'),rail=$('rail')
const photoButtons=[],gridButtons=[]
const find=id=>shots.findIndex(s=>s.id===id)
const photos=config.gallery.map(find),models=shots.map((_,i)=>i)
const order=()=>live?models:photos
let lastPhoto=photos[0],lastModel=find('Hero'),shot=lastPhoto
let live=false,loading=false,controller,view,loadMS=0,look='',focus=''
let requested=false,railMode=null
let magnification=1,xOffset=0,yOffset=0,width=1,height=1
let drag,pinch,pendingError,interrupted=false
const fingers=new Map()
$('partsInfo').hidden=!shots.some(s=>s.power)
// 优先解码入口图，其余六张缩略预览直接共用各自的原 PNG。
const opening=location.hash.split('/').at(-1).replace(/^#/,'').toLowerCase()
const selected=photos.find(i=>shots[i].id.toLowerCase()===opening)
if(selected!==undefined)lastPhoto=selected
photo.src=shots[lastPhoto].img

// 图像和轨道手势由 Pointer Events 处理。阻止浏览器把快速拖动当作页面惯性滚动，
// 否则部分触屏浏览器会吞掉紧跟其后的复位按钮点击。
for(const surface of [picture,$('stage')]){
  for(const type of ['touchstart','touchmove']){
    surface.addEventListener(type,e=>{if(e.cancelable)e.preventDefault()},{passive:false})
  }
}

function status(text,error=false) {
  clearTimeout(pendingError)
  $('status').hidden=!text
  $('spin').hidden=error
  $('message').textContent=text||''
  if(error)pendingError=setTimeout(()=>status(''),7000)
}

function centeredZoom(scale,x=0,y=0) {
  const ratio=clamp(scale,1,7)/magnification
  xOffset=x-(x-xOffset)*ratio
  yOffset=y-(y-yOffset)*ratio
  magnification=clamp(scale,1,7)
  const dx=Math.max(0,(width*magnification-scene.clientWidth)/2)
  const dy=Math.max(0,(height*magnification-scene.clientHeight)/2)
  xOffset=clamp(xOffset,-dx,dx)
  yOffset=clamp(yOffset,-dy,dy)
  // 让浏览器以放大后的目标尺寸重新采样 PNG。仅用 transform 拉伸小画布会损失细字与碳纹。
  photo.style.width=width*magnification+'px'
  photo.style.height=height*magnification+'px'
  photo.style.transform='translate3d(calc(-50% + '+xOffset+'px),calc(-50% + '+yOffset+'px),0)'
  picture.classList.toggle('zoomed',magnification>1)
  $('zoom').textContent=Math.round(magnification*100)+'%'
  $('minus').disabled=magnification===1
  $('plus').disabled=magnification===7
}

function photoFit(clear=false) {
  const ratio=shots[shot].size[0]/shots[shot].size[1]
  const {clientWidth:w,clientHeight:h}=scene
  width=Math.min(w,h*ratio)
  height=width/ratio
  photo.className=w-width>2?'side':h-height>2?'edge':''
  centeredZoom(clear?1:magnification)
}

function point(e) {
  const bounds=picture.getBoundingClientRect()
  return [e.clientX-bounds.left-bounds.width*.5,e.clientY-bounds.top-bounds.height*.5]
}

function touchDistance() {
  const [a,b]=Array.from(fingers.values())
  return Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))
}

picture.addEventListener('pointerdown',e=>{
  if(e.button!==0)return
  picture.setPointerCapture(e.pointerId)
  const [x,y]=point(e)
  fingers.set(e.pointerId,[x,y])
  if(fingers.size===1)drag=[x,y,xOffset,yOffset]
  else if(fingers.size===2){
    drag=null
    const [a,b]=Array.from(fingers.values())
    pinch={distance:touchDistance(),zoom:magnification,
      u:((a[0]+b[0])*.5-xOffset)/magnification,v:((a[1]+b[1])*.5-yOffset)/magnification}
  }
})
picture.addEventListener('pointermove',e=>{
  if(!fingers.has(e.pointerId))return
  const [x,y]=point(e)
  fingers.set(e.pointerId,[x,y])
  if(fingers.size===2 && pinch){
    const [a,b]=Array.from(fingers.values())
    // 将两指中点下的局部细节固定住，允许缩放、平移同时进行。
    magnification=clamp(pinch.zoom*touchDistance()/pinch.distance,1,7)
    xOffset=(a[0]+b[0])*.5-pinch.u*magnification
    yOffset=(a[1]+b[1])*.5-pinch.v*magnification
    centeredZoom(magnification)
  }else if(drag && magnification>1){
    xOffset=drag[2]+x-drag[0]
    yOffset=drag[3]+y-drag[1]
    centeredZoom(magnification)
  }
})
picture.addEventListener('pointerup',e=>{
  fingers.delete(e.pointerId)
  if(pinch && fingers.size===1){
    const [x,y]=fingers.values().next().value
    drag=[x,y,xOffset,yOffset,true]
    pinch=null
    return
  }
  if(drag){
    const [x,y]=point(e)
    const dx=x-drag[0],dy=y-drag[1]
    if(!drag[4] && Math.hypot(dx,dy)<5)centeredZoom(magnification===1?2.3:1,x,y)
    else if(!drag[4] && magnification===1 && Math.abs(dx)>50 && Math.abs(dx)>1.3*Math.abs(dy))step(-Math.sign(dx))
  }
  drag=pinch=null
})
picture.addEventListener('pointercancel',e=>{
  fingers.delete(e.pointerId)
  drag=pinch=null
})
picture.addEventListener('wheel',e=>{
  e.preventDefault()
  centeredZoom(magnification*Math.exp(-e.deltaY*.0022),...point(e))
},{passive:false})

// 切换模式时重建当前菜单。三维机位只用编号和部位名称，不发起同名图片请求。
function buildMenu() {
  railMode=live
  document.body.classList.toggle('realtime',live)
  const label=live?'3D 机位':'全部图片'
  $('all').querySelector('span').textContent=label
  $('all').setAttribute('aria-label',label)
  $('all').title='浏览'+label+' (C)'
  $('cameras').querySelector('h2').textContent=live?label:'影棚图集'
  const active=order()
  for(const [bar,list] of [[rail,photoButtons],[$('grid'),gridButtons]]){
    list.length=0
    bar.replaceChildren()
    for(const [n,i] of active.entries()){
      const item=shots[i]
      const btn=document.createElement('button')
      btn.type='button'
      btn.title=item.title
      btn.dataset.view=item.id
      btn.setAttribute('aria-label',item.title)
      if(live){
        const meta=document.createElement('small')
        meta.textContent=two(n+1)+'  /  '+item.section
        btn.append(meta)
      }else{
        const img=document.createElement('img')
        img.alt=''
        img.src=item.img
        img.decoding='async'
        img.fetchPriority='low'
        img.draggable=false
        btn.append(img)
      }
      btn.append(document.createTextNode(item.title))
      btn.onclick=()=>{
        if($('cameras').open)$('cameras').close()
        go(i)
      }
      list[i]=btn
      bar.append(btn)
    }
  }
  const groups=$('groups')
  groups.replaceChildren()
  for(const name of ['全部',...new Set(active.map(i=>shots[i].section))]){
    const b=document.createElement('button')
    b.textContent=name
    b.onclick=()=>filterGrid(name)
    groups.append(b)
  }
  if($('cameras').open)filterGrid('全部')
}
function filterGrid(label) {
  for(const tab of $('groups').children)tab.setAttribute('aria-pressed',String(tab.textContent===label))
  gridButtons.forEach((button,i)=>{
    button.hidden=label!=='全部' && label!==shots[i].section
  })
  $('grid').scrollTop=0
}
rail.addEventListener('wheel',e=>{
  if(!e.deltaY || Math.abs(e.deltaX)>Math.abs(e.deltaY))return
  e.preventDefault()
  rail.scrollBy({left:e.deltaY*1.4,behavior:'instant'})
},{passive:false})

function highlight() {
  if(railMode!==live)buildMenu()
  const active=order()
  for(const i of active){
    for(const btn of [photoButtons[i],gridButtons[i]]){
      btn.setAttribute('aria-pressed',String(i===shot))
    }
    photoButtons[i].tabIndex=i===shot?0:-1
  }
  const b=photoButtons[shot]
  if(rail.contains(document.activeElement))b.focus({preventScroll:true})
  const delta=b.getBoundingClientRect().left-rail.getBoundingClientRect().left
  if(delta<0 || delta+b.clientWidth>rail.clientWidth)rail.scrollBy({left:delta-(rail.clientWidth-b.clientWidth)*.5,behavior:'instant'})
  $('counter').innerHTML='<b>'+two(active.indexOf(shot)+1)+'</b> / '+two(active.length)
  $('shotname').textContent=shots[shot].title
  if(live)$('original').removeAttribute('href')
  else $('original').href=shots[shot].img
  $('parts').hidden=!live || !shots[shot].power
  $('gallery').setAttribute('aria-pressed',String(!live))
  $('live').setAttribute('aria-pressed',String(live))
  $('zoomBar').hidden=live
  $('rigBar').hidden=!live
  $('stage').hidden=!live
  $('wash').hidden=picture.hidden=live
  $('mirrors').hidden=!live || shots[shot].id!=='Driver'
  const brake=shots[shot].id
  $('discTools').hidden=!live || !shots[shot].disc
  $('discTools').setAttribute('aria-label',brake==='RearBrake'?'左后制动器独立检视':'左前制动器独立检视')
  $('discCover').hidden=brake!=='Shield' && brake!=='RearBrake'
  $('discSwitch').hidden=brake==='RearBrake'
  $('discSwitch').textContent=brake==='Shield'?'贯孔特写':'返回总成'
  $('discAxle').hidden=brake==='Rotor'
  $('discAxle').textContent=brake==='RearBrake'?'切到左前':'切到左后'
  $('cutaway').hidden=!live || !view?.hasShroud || !!shots[shot].disc
  $('footwell').hidden=!live || shots[shot].id!=='Pedals'
  scene.classList.toggle('isolated',live && shots[shot].isolate)
  if(!live)togglePanel(false)
  const hash='#'+(live?'3d/':'')+shots[shot].id
  if(location.hash!==hash)history.replaceState(null,'',hash)
}

function step(delta) {
  const list=order()
  go(list[(list.indexOf(shot)+delta+list.length)%list.length])
}

function magnify(factor) {
  if(live)view.magnify(factor)
  else centeredZoom(magnification*factor)
}

function togglePanel(show) {
  $('panel').hidden=!show
  $('tune').setAttribute('aria-expanded',String(show))
  document.body.classList.toggle('tuning',show)
}

function driverLook(side) {
  look=side
  for(const [key,tag] of [['lookL','L'],['ahead',''],['lookR','R']])$(key).setAttribute('aria-pressed',String(look===tag))
  if(live)view.look(side)
}

function go(index) {
  const prior=shots[shot]
  shot=order().includes(index)?index:live?lastModel:lastPhoto
  if(live)lastModel=shot
  else lastPhoto=shot
  const item=shots[shot]
  highlight()
  if(live){
    if(focus!==item.id){
      controller.brakeView(!!item.disc)
      controller.serviceView(item.id==='Service')
      focus=item.id
      if(item.isolate || item.id==='Driver')controller.tab('display')
      else if(item.mechanical || prior.isolate || prior.id==='Driver')controller.tab('mechanics')
    }
    view.show(item,controller.state)
    if(item.id==='Driver')driverLook('')
    controller.refresh(true)
  }else{
    photo.alt='McLaren MCL40 1 号 · '+item.title
    if(photo.getAttribute('src')!==item.img)photo.src=item.img
    $('wash').style.setProperty('--matte','url("'+item.img+'")')
    photoFit(true)
  }
}

function inject(url) {
  return new Promise((resolve,reject)=>{
    const el=document.createElement('script')
    el.src=url
    el.onload=()=>{el.remove();resolve()}
    el.onerror=()=>{el.remove();reject(Error('未找到离线资源，请保留 preview 文件夹。'))}
    document.head.append(el)
  })
}

async function mode(toLive) {
  requested=toLive
  if(loading){
    status(toLive?'正在准备本地模型':'')
    return
  }
  if(toLive===live)return
  if(!toLive){
    live=false
    focus=''
    controller.pause()
    controller.serviceView(false)
    controller.brakeView(false)
    view.hide()
    go(lastPhoto)
    return
  }
  if(interrupted){
    history.replaceState(null,'','#3d/'+shots[lastModel].id)
    location.reload()
    return
  }
  loading=true
  status('正在读取本地模型')
  const start=performance.now()
  try {
    if(!view){
      await nextFrame()
      if(!window.WebGL2RenderingContext || !window.DecompressionStream)throw Error('请使用支持 WebGL 2 和 DecompressionStream 的浏览器。')
      await Promise.all([
        window.MCL40Live?null:inject(config.engine),
        window.MCL40Data?null:inject(config.model)
      ])
      if(window.MCL40Data?.hash!==config.hash)throw Error('模型版本与首页不一致，请重新生成本地预览。')
      const data=window.MCL40Data
      delete window.MCL40Data
      view=await window.MCL40Live.create($('stage'),config,data,text=>{if(requested)status(text)})
      if(interrupted)throw Error('图形上下文已中断，重新打开交互 3D 可重试。')
    }
    // 首次解包期间保留图集操作，用户可改变机位，或留在图集让模型在后台准备好。
    if(!requested){
      status('')
      return
    }
    live=true
    loading=false
    controller.pause(false)
    go(lastModel)
    await view.present()
    if(!loadMS)loadMS=performance.now()-start
    status('')
  }catch(error){
    console.error(error)
    requested=false
    loading=false
    live=false
    controller.pause()
    view?.hide()
    go(lastPhoto)
    status(error.message||'模型读取失败。',true)
  }finally{
    loading=false
  }
}

function clean(on) {
  document.body.classList.toggle('clean',on)
  $('restore').hidden=!on
}

function showHelp() {
  $('performance').hidden=!view
  if(view){
    const report=view.stats()
    $('performance').textContent='首次载入 '+(loadMS/1000).toFixed(2)+' 秒 · '+report.triangles.toLocaleString()+' 个三角面'+(report.fps?' · 最近演示 '+report.fps.toFixed(1)+' FPS':'')
  }
  $('instructions').showModal()
}

function showGrid() {
  filterGrid('全部')
  $('cameras').showModal()
  gridButtons[shot].focus({preventScroll:true})
  gridButtons[shot].scrollIntoView({block:'nearest',behavior:'instant'})
}

function deepLink() {
  const bits=location.hash.slice(1).toLowerCase().split('/')
  const startLive=bits[0]==='3d'
  const key=bits[startLive?1:0]||''
  const id=shots.findIndex(s=>s.id.toLowerCase()===key)
  if(startLive){
    lastModel=id>=0?id:find('Hero')
    if(live)go(lastModel)
    else{
      go(lastPhoto)
      mode(true)
    }
  }else{
    if(live || loading)mode(false)
    go(photos.includes(id)?id:photos[0])
  }
}

$('prev').onclick=()=>step(-1)
$('next').onclick=()=>step(1)
$('all').onclick=showGrid
$('help').onclick=showHelp
$('gallery').onclick=()=>mode(false)
$('live').onclick=()=>mode(true)
$('reset').onclick=$('zoom').onclick=()=>go(shot)
$('plus').onclick=()=>magnify(1.45)
$('minus').onclick=()=>magnify(1/1.45)
$('tune').onclick=()=>togglePanel($('panel').hidden)
$('dismiss').onclick=()=>togglePanel(false)
$('clean').onclick=()=>clean(true)
$('restore').onclick=()=>clean(false)
$('lookL').onclick=()=>driverLook(look==='L'?'':'L')
$('lookR').onclick=()=>driverLook(look==='R'?'':'R')
$('ahead').onclick=()=>driverLook('')
$('discSwitch').onclick=()=>go(find(shots[shot].id==='Shield'?'Rotor':'Shield'))
$('discAxle').onclick=()=>go(find(shots[shot].id==='RearBrake'?'Shield':'RearBrake'))
$('stage').addEventListener('webglcontextlost',()=>{
  interrupted=true
  if(live)mode(false)
  status('图形上下文已中断，已返回图集。重新打开交互 3D 可重试。',true)
})
$('expand').onclick=async()=>{
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }catch{clean(true)}
}
photo.onerror=()=>status('找不到此机位的渲染图，请检查 renders 文件夹。',true)
for(const dialog of document.querySelectorAll('dialog')){
  dialog.querySelector('[data-close]').onclick=()=>dialog.close()
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return
    const b=dialog.getBoundingClientRect()
    if(e.clientX<b.left || e.clientX>b.right || e.clientY<b.top || e.clientY>b.bottom)dialog.close()
  })
  dialog.addEventListener('close',()=>{if(live)controller.pause(false)})
  new MutationObserver(()=>{if(live && dialog.open)controller.pause()}).observe(dialog,{attributes:true,attributeFilter:['open']})
}

function mirrorShortcut(side) {
  if(shots[shot].id!=='Driver')go(shots.findIndex(s=>s.id==='Driver'))
  driverLook(look===side?'':side)
}

$('grid').addEventListener('keydown',e=>{
  const choices=order().map(i=>gridButtons[i]).filter(b=>!b.hidden)
  const columns=getComputedStyle($('grid')).gridTemplateColumns.split(' ').length
  const jumps={ArrowLeft:-1,ArrowRight:1,ArrowUp:-columns,ArrowDown:columns}
  const index=choices.indexOf(document.activeElement)
  const next=e.key==='Home'?0:e.key==='End'?choices.length-1:index+jumps[e.key]
  if(index<0 || !Number.isFinite(next))return
  e.preventDefault()
  choices[clamp(next,0,choices.length-1)].focus()
})

document.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase()
  if(e.ctrlKey || e.altKey || e.metaKey || e.isComposing || document.querySelector('dialog[open]'))return
  if(e.target.matches?.('input') && (k.startsWith('arrow') || ['home','end','pageup','pagedown'].includes(k)))return
  if(k==='arrowleft'||k==='arrowright'){
    e.preventDefault()
    step(k==='arrowleft'?-1:1)
    return
  }
  if(['+','=','-'].includes(k)){
    e.preventDefault()
    magnify(k==='-'?1/1.16:1.16)
    return
  }
  if(e.repeat)return
  if(k==='escape'){
    if(loading && requested)mode(false)
    else if(document.body.classList.contains('clean'))clean(false)
    else if(!$('panel').hidden)togglePanel(false)
    else go(shot)
    return
  }
  if(k==='home'||k==='end'){
    e.preventDefault()
    go(k==='home'?order()[0]:order().at(-1))
    return
  }
  const hot={1:'Hero',2:'Driver',3:'WheelFront',4:'WheelBack',5:'FrontWing',6:'RearWing',7:'Service',8:'Underfloor'}
  if(!live && /^[1-7]$/.test(k))return go(photos[Number(k)-1])
  if(live && hot[k] && find(hot[k])!==-1)return go(find(hot[k]))
  const actions={v:()=>mode(!requested),c:showGrid,i:showHelp,h:()=>clean(!document.body.classList.contains('clean')),f:()=>$('expand').click(),r:()=>go(shot)}
  if(actions[k])return actions[k]()
  if(!live)return
  const id={t:'tune',p:'demo',g:e.shiftKey?'wingSlow':'wing',z:'downshift',x:'upshift'}[k]
  if(id)$(id).click()
  if(k==='q'||k==='e')mirrorShortcut(k==='q'?'L':'R')
  controller.key(k,true)
})
document.addEventListener('keyup',e=>controller.key(e.key.toLowerCase(),false))
window.addEventListener('blur',()=>{for(const k of 'wasd')controller.key(k,false)})
window.addEventListener('hashchange',deepLink)
document.addEventListener('visibilitychange',()=>controller.pause(!live || document.hidden))
new ResizeObserver(()=>{
  if(live)view.resize()
  else photoFit()
}).observe(scene)

controller=panel(config.axes,(state,playing,demo)=>{if(live)view.apply(state,playing,demo)})
if(new URLSearchParams(location.search).has('verify')){
  // 自动验收用独立入口，以实际渲染器和节点变换为准。普通预览不公开调试对象。
  window.inspection={
    report:()=>({live,loading,requested,loadMS,shot:shots[shot].id,look,playing:controller.playing,
      state:{...controller.state},stats:view?.stats(),zoom:magnification}),
    wing:()=>controller.wing,inspect:()=>view.inspect(),boundary:(group,ink)=>view.boundary(group,ink),luminance:()=>view.luminance(),mirror:()=>view.mirrorTest(),lcd:()=>view.readout(),
    present:()=>view.present()
  }
}
deepLink()

