// 2026-12-26 · Codex。原图与渲染保持独立像素来源，实时比较按需打开单一展厅实例。
(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const official = 'https://www.formula1.com/en/latest/article/gallery-see-all-the-angles-of-alpines-2026-f1-car.29Ovl5O6FJcTNQgwE4Fuwx'
  const alpine = 'https://media.alpinecars.com/driving-pink-change-bwt-alpine-formula-one-team-unveils-the-a526-livery-as-formula-one-enters-a-new-era/?lang=eng'
  const campaign = 'https://media.alpinecars.com/bwt-alpine-formula-one-team-sets-sail-on-historic-2026-campaign-buoyed-by-new-regulations/?lang=eng'
  const early = 'https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren'
  // 每项依次为相机、原片、标题、等效横向焦距、观察位置和图片说明。
  const shots = [
    ['Studio','F1-4','左前方 · 冷光',37.6,.49,.684,'看前翼端板、侧箱下切和 BWT 下缘。两条轮轴的投影决定了这个角度的车身缩短量。'],
    ['HeadOn','F1-1','正面 · 低机位',34.5,.502,.666,'沿进气口中心线往下看，比较 Halo 支柱、鼻尖、前翼中央凹口和两侧胎肩。'],
    ['Pink','Alpine','左前方 · 粉雾',35.7,.485,.644,'Alpine 新闻稿主图。以同一套蓝粉车漆接受粉色灯光，涂装分界与冷光机位共用。'],
    ['Nose','F1-3','鼻锥与前翼',33.8,.462,.467,'对照鼻尖 Alpine 图形、粉色面板的黑色收边、两侧 BWT 字样和活动翼片。'],
    ['Wake','F1-5','尾翼与排气',41.4,.536,.436,'比较主翼弯度、端板内侧 MSC 和 EURODATACAR、中央作动器及排气口位置。'],
    ['Crown','F1-2','座舱肩部',46.8,.518,.453,'留意 MODO CASINO 与 CASTORE 下方的接缝和沉头件。近摄景深集中在座舱肩部。'],
    ['Halo','F1-6','Halo 与进气口',37.6,.536,.512,'从右前方看粉色 Halo 弧线、黑色过渡带、businessolver 字标和进气口外缘。'],
    ['Profile','launch2','正侧轮廓',35.5,.50,.53,'同日资料。观察前后轮心、上进气口、侧箱腰线，以及 10 号与后部粉色斜纹的关系。'],
    ['Ten','launch9','后罩 · 10 号',34.8,.50,.50,'左后视角是本车号码绘制的主要依据。右侧也沿用 10 号，两侧数字均保持正读。'],
    ['Bow','launch8','俯视前翼',35.8,.48,.49,'从斜上方检查粉色翼面、白色勾边、主翼曲率和鼻锥横向宽度。'],
    ['Airfoil','launch10','右翼与尾部',35.2,.5,.5,'原片这一侧为 43 号。这里只取翼面和机构的空间关系，模型双侧统一用 Gasly 的 10 号。'],
    ['Gantry','launch7','车库斜前方',44.3,.5,.56,'同日合影。只重制 A526，前景的其他车辆不在展厅中。'],
    ['Collection','launch1','发布合影',38,.5,.55,'同日合影。保留原片取景和留白，重制画面仅包含 A526。'],
    ['OnboardDetail','Steering','方向盘 · 熄屏',245,.50,.5,'赛季初方向盘特写，仅用于补全座舱。右侧为早期独立盘体对照，仪表熄屏。展厅可操作实体旋钮和换挡拨片。']
  ]
  const stage = $('stage'), surface = $('surface'), frame = $('model')
  const lensModes = document.querySelectorAll('[data-view]')
  const rows = []
  let index=0, mode='wipe', ratio=1.5, cut=50, preferLive=false, live=false, ready=false
  let zoom=1, x=0, y=0, pointer=null, currentModel='', failed=false
  const zi = i => String(i+1).padStart(2,'0')
  const clamp = (value,min,max) => Math.min(max,Math.max(min,value))
  // 2026-12-27 · Codex。已补拍的同日发布机位与主片共享分屏、缩放和实时切换。
  const extra = new Set((window.A526_MEDIA?.photos || []).map(p => p.id))
  const hasPlate = i => i < 7 || i === 13 || extra.has(shots[i][0])
  const groups = {0:['发布定妆照','07'],7:['同日补充机位','06'],13:['驾驶舱参考','01']}
  shots.forEach(([name,,title,f],i) => {
    if (groups[i]) {
      const h=document.createElement('h3')
      h.innerHTML=groups[i][0]+'<i>'+groups[i][1]+'</i>'
      $('catalog').appendChild(h)
    }
    const b=document.createElement('button')
    b.className='row'
    b.innerHTML='<span class="mono">'+zi(i)+'</span><span>'+title+'</span><small>'+f.toFixed(f===245?0:1)+' mm</small>'
    b.title=name+'　/　拟合焦距 '+f+' mm'
    b.onclick=() => choose(i)
    $('catalog').appendChild(b)
    rows.push(b)
  })
  function setCut(p) {
    cut=clamp(p,0,100)
    stage.style.setProperty('--cut',cut+'%')
    $('split').setAttribute('aria-valuenow',Math.round(cut))
  }
  function transform() {
    const w=$('ref').clientWidth, h=$('ref').clientHeight
    x=clamp(x,w*(1-zoom),0)
    y=clamp(y,h*(1-zoom),0)
    const tr='translate('+x+'px,'+y+'px) scale('+zoom+')'
    $('photo').style.transform=$('render').style.transform=tr
    stage.dataset.pan=zoom>1?'yes':'no'
    $('magnify').setAttribute('aria-pressed',String(zoom>1))
  }
  function layout() {
    const w=surface.clientWidth,h=surface.clientHeight
    const pair=mode==='pair', vertical=pair&&w/h<ratio
    const ar=pair?ratio*(vertical ? .5 : 2):ratio
    const width=Math.min(w,h*ar)
    stage.style.width=width+'px'
    stage.style.height=(width/ar)+'px'
    stage.dataset.vertical=vertical?'yes':'no'
    zoom=1;x=y=0
    transform()
  }
  function notify(text='') {
    $('status').textContent=text
    $('status').hidden=!text
  }
  function showModel(force=false) {
    if(!live||mode==='original') {notify();return}
    const key=shots[index][0]
    if(failed){notify('3D 无法启动，请在支持 WebGL 2 的浏览器中打开。');return}
    if(!frame.hasAttribute('src')){
      notify('正在打开本地 3D 模型…')
      frame.src='Showroom.html?shot='+key+'&compare=1'
    }else if(ready&&(force||key!==currentModel)){
      frame.contentWindow.postMessage({type:'A526:shot',shot:key},'*')
    }else if(!ready) notify('正在打开本地 3D 模型…')
    else notify()
  }
  window.addEventListener('message',event => {
    if(event.source!==frame.contentWindow||!event.data)return
    if(event.data.type==='A526:error'){failed=true;showModel();return}
    if(event.data.type!=='A526:ready')return
    ready=true;currentModel=event.data.shot
    if(live&&mode!=='original'&&currentModel!==shots[index][0])showModel()
    else notify()
  })
  function display(next=mode) {
    mode=next
    const still=hasPlate(index)
    live=preferLive||!still
    const in3d=live&&mode!=='original'
    stage.dataset.mode=mode
    frame.hidden=!in3d
    $('render').hidden=live
    $('live').disabled=!still
    $('live').title=still?'切换成片和实时模型':'同日补充角度直接使用实时模型'
    $('live').setAttribute('aria-pressed',String(live))
    $('only').textContent=live?'模型':'成片'
    $('magnify').disabled=in3d
    $('right').textContent=live?'实时 3D　/　10':index===13?'盘体对照 · 制作期':'Blender · Cycles'
    $('left').textContent=index===13?'赛季初参考':index<7?'官方定妆照':'同日原片'
    lensModes.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===mode)))
    layout()
    showModel()
  }
  function select(i) {
    index=(i+shots.length)%shots.length
    const [key,ref,title,,,,text]=shots[index]
    ratio=index===13?16/9:1.5
    $('title').textContent=title
    $('idx').textContent=zi(index)+' / 14'
    $('description').textContent=text
    $('enter').href='Showroom.html?shot='+key
    $('photo').src=$('openref').href='reference/'+ref+'.jpg'
    $('photo').alt=title+' · 参考照片'
    $('source').href=index===13?early:index>=7?campaign:key==='Pink'?alpine:official
    $('openstill').hidden=!hasPlate(index)
    $('spread').hidden=index===13||!hasPlate(index)
    if(!$('spread').hidden)$('spread').href=(extra.has(key)?'media/':'')+'comparisons/'+key+'.svg'
    if(!$('openstill').hidden){
      $('render').src=$('openstill').href=(extra.has(key)?'media/photos/':'previews/')+key+'.png'
      $('render').alt=title+' · 同机位 Cycles'
      $('openstill').textContent=index===13?'盘体对照 PNG':'高清 PNG'
    }else $('render').removeAttribute('src')
    rows.forEach((b,j)=>b.setAttribute('aria-current',String(j===index)))
    const strip=$('catalog')
    if(strip.scrollHeight>strip.clientHeight){
      const rect=rows[index].getBoundingClientRect(), area=strip.getBoundingClientRect()
      if(rect.top<area.top)strip.scrollTop+=rect.top-area.top-22
      else if(rect.bottom>area.bottom)strip.scrollTop+=rect.bottom-area.bottom+10
    }
    document.title=title+'　/　A526 · Gasly 10'
    setCut(50); display()
  }
  function choose(i) {
    const j=(i+shots.length)%shots.length
    if(location.hash.slice(1)===shots[j][0])select(j)
    else location.hash=shots[j][0]
  }
  function readHash(){select(Math.max(0,shots.findIndex(d=>d[0]===location.hash.slice(1))))}
  function reset() {setCut(50);layout();showModel(true)}
  function magnify() {
    if($('magnify').disabled)return
    if(zoom>1){layout();return}
    const [, , , ,cx,cy]=shots[index]
    zoom=index<3?2.1:1.85
    x=(.5-cx*zoom)*$('ref').clientWidth
    y=(.5-cy*zoom)*$('ref').clientHeight
    transform()
  }
  async function fullscreen() {
    if(document.fullscreenElement)await document.exitFullscreen()
    else if(surface.requestFullscreen)await surface.requestFullscreen()
  }
  $('prev').onclick=()=>choose(index-1);$('next').onclick=()=>choose(index+1)
  $('fullview').onclick=fullscreen;$('magnify').onclick=magnify;$('reset').onclick=reset
  $('live').onclick=()=>{preferLive=!preferLive;display(mode==='original'?'wipe':mode)}
  lensModes.forEach(b=>b.onclick=()=>display(b.dataset.view))
  stage.onpointerdown=e=>{
    if(e.button!==0||pointer!==null)return
    const split=mode==='wipe'&&(e.target.closest('#split')||(!live&&zoom===1))
    if(!split&&zoom===1)return
    e.preventDefault()
    pointer={id:e.pointerId,split,px:e.clientX,py:e.clientY,x,y}
    stage.setPointerCapture(e.pointerId)
    if(split)setCut((e.clientX-stage.getBoundingClientRect().left)/stage.clientWidth*100)
  }
  stage.onpointermove=e=>{
    if(!pointer||e.pointerId!==pointer.id)return
    if(pointer.split)setCut((e.clientX-stage.getBoundingClientRect().left)/stage.clientWidth*100)
    else{x=pointer.x+e.clientX-pointer.px;y=pointer.y+e.clientY-pointer.py;transform()}
  }
  stage.onlostpointercapture=stage.onpointerup=stage.onpointercancel=()=>{pointer=null}
  // 并排视图中两侧使用相同的放大中心和偏移值。
  stage.addEventListener('wheel',e=>{
    if($('magnify').disabled)return
    e.preventDefault()
    const rect=[$('ref'),$('shot')].map(o=>o.getBoundingClientRect())
      .find(r=>e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom)
    if(!rect)return
    const px=e.clientX-rect.left,py=e.clientY-rect.top
    const z=clamp(zoom*Math.exp(-e.deltaY*.0017),1,5)
    x=px-(px-x)*z/zoom;y=py-(py-y)*z/zoom;zoom=z;transform()
  },{passive:false})
  $('split').onkeydown=e=>{
    if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
      e.preventDefault();e.stopPropagation()
      setCut(e.key==='Home'?0:e.key==='End'?100:cut+(e.key==='ArrowLeft'?-2:2))
    }
  }
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();choose(index+(e.key==='ArrowLeft'?-1:1))}
    if(e.key.toLowerCase()==='r')reset()
    if(e.key.toLowerCase()==='f')fullscreen()
    if(e.key.toLowerCase()==='z')magnify()
    if(e.key.toLowerCase()==='c')display(mode==='pair'?'wipe':'pair')
  })
  window.addEventListener('hashchange',readHash)
  new ResizeObserver(layout).observe(surface)
  readHash()
})()
