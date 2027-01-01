import {Plan} from './map.mjs'
import {Gallery} from './world.mjs'
import {positions,clamp,rad} from './walk.mjs'
import cars from './collection.json' with {type:'json'}
import shots from './cameras.json' with {type:'json'}
import measures from '../checks/geometry.json' with {type:'json'}
const $=id=>document.getElementById(id)
const icon=id=>`<svg aria-hidden="true"><use href="#${id}"/></svg>`
const btn=(id,sym,txt)=>$(id).innerHTML=icon(sym)+txt
const byline=$('byline'),title=$('title'),canvas=$('world'),screen=$('screen'),stage=$('stage')
const overlay=$('overlay'),picks=$('picks'),photo=$('print'),picture=$('picture'),panel=$('panel')
const isTouch=matchMedia('(pointer: coarse)').matches
const spots=[['Hall','中庭全景'],['Arrival','入口视角'],['Balcony','高处俯瞰'],['East','东侧廊道'],['West','西侧廊道'],['Timeline','历代赛车'],['Six','2026 赛季'],['Twins','奥迪双车']]
const views=[['portrait','全车'],['front','正面'],['tail','后侧'],['plan','俯视'],['cockpit','座舱'],['wing','前翼']]
const floors=['中央展台','历代赛车','2026 赛季']
const two=n=>String(n).padStart(2,'0')
const label=i=>cars[i].name+(cars[i].team==='Audi'?' · '+(i===8?'柏林版':'27 号'):'')
const displayName=i=>cars[i].team+' '+label(i)
const numberKeys='12345678'
const loop=(i,n)=>((i%n)+n)%n
let simulated=false,requested=false,edgeX=0,edgeY=0,edgeFrame=0
const locked=()=>simulated||document.pointerLockElement===canvas
function leave(){
  requested=false
  if(simulated){simulated=false;lockChanged()}
  if(document.pointerLockElement===canvas)document.exitPointerLock()
}
let gallery,ready=false,failed=false,mode='loading',selected=-1,angle=0,hall=0,level=0,touring=false,elapsed=0,interrupted=false
let lastHit=-1,nearest=0,notice,hidden=false,screenTimer,lockTime=0
let scale=1,ox=0,oy=0,bw=0,bh=0,intent=0
function toast(s,delay=2700){
  clearTimeout(notice);$('toast').textContent=s;$('toast').hidden=false
  notice=setTimeout(()=>$('toast').hidden=true,delay)
}
function clean(status){
  hidden=status;document.body.classList.toggle('hidden',hidden)
  $('restore').hidden=!hidden
  for(const ui of document.querySelectorAll('.ui'))ui.inert=hidden
}
let mapEnabled=false
const map=new Plan($('floorplan'),i=>{walk(i);toggleMap(false)})
function toggleMap(state){
 mapEnabled=state
 $('plan').setAttribute('aria-pressed',String(state))
 $('floorplan').hidden=!state||mode!=='walk'
 if(state)map.set(gallery.walker)
}
$('plan').onclick=()=>toggleMap(!mapEnabled)
$('floorplan').querySelector('button').onclick=()=>toggleMap(false)
function updateReadout(){
   if(mode==='walk'){
     byline.textContent=`${two(level+1)} / 03     ·     ${['CENTRE','HERITAGE','SEASON 26'][level]}`
     title.textContent=floors[level]
   }else if(selected>=0){
     const car=cars[selected]
     byline.textContent=car.team+'   /   '+car.year
     title.innerHTML=car.name+(car.team==='Audi'?`<em>${selected===8?'柏林版':'27 号'}</em>`:'')
   }else{
     byline.textContent=`GALLERY      ${two(hall+1)} / ${two(spots.length)}`
     title.textContent=spots[hall][1]
   }
}
function feedback(w,hit,near,d){
  if(mode!=='walk')return
  map.set(w)
  const f=w.base<.68?0:w.base<2.26?1:2
  if(f!==level){level=f;updateReadout()}
  nearest=near;lastHit=hit
  const aimed=hit>=0?hit:d<4.5?near:-1
  $('reticle').classList.toggle('on',hit>=0)
  $('actionHint').hidden=aimed<0||!locked()
  const content=aimed<0?'':displayName(aimed)+'<b> E · 近看</b>'
  if($('actionHint').innerHTML!==content)$('actionHint').innerHTML=content
}
function hud(){
  const walking=mode==='walk',printing=mode==='photo',show=selected>=0
  document.body.classList.toggle('walk',walking)
  document.body.classList.toggle('focus',show)
  document.body.classList.toggle('printing',printing)
  $('back').hidden=walking||(!ready&&!show)
  $('back').innerHTML=`<svg class="flip"><use href="#arr"/></svg>${show&&printing?'返回全景':'继续步行'}`
  $('plan').hidden=!walking
  toggleMap(mapEnabled)
  $('guide').hidden=false
  $('touchStick').hidden=$('mobileControls').hidden=!(walking&&isTouch)
  $('reticle').hidden=!walking||!locked()
  $('actionHint').hidden=true
  $('details').hidden=!show
  $('walkMode').hidden=!show||!ready||touring
  $('tour').hidden=!ready||(show&&!touring)
  $('tour').setAttribute('aria-pressed',String(touring))
  btn('tour',touring?'stop':'play',touring?'结束导览':'自动导览')
  $('track').hidden=!touring
  $('mode').hidden=failed||mode==='loading'||touring
  if(printing)btn('mode',show?'cube':'walk',show?'3D 环绕':'步行参观')
  else btn('mode','photo',show?'高清摄影':'全馆摄影')
  $('resetView').hidden=!(mode==='orbit'&&!touring||printing&&scale>1)
  $('lenses').replaceChildren()
  if(show&&!touring)for(const [i,view] of views.entries()){
     const button=document.createElement('button')
     button.textContent=view[1];button.setAttribute('aria-pressed',String(angle===i))
     button.title=(i+1)+' · '+view[1];button.onclick=()=>setShot(i)
     $('lenses').appendChild(button)
  }
  $('instructions').innerHTML=touring?'按空格键暂停或继续':walking?
    (isTouch?'左侧摇杆移动 · 右侧拖动转向':'<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>移动　·　点击画面启用鼠标'):
    printing?(show?'':'点击赛车查看 · 滚轮缩放'):''
  $('next').title=walking?'下一层':show?'下一辆车':'下一个机位'
  $('prev').title=walking?'上一层':show?'上一辆车':'上一个机位'
  $('next').setAttribute('aria-label',$('next').title);$('prev').setAttribute('aria-label',$('prev').title)
  updateReadout()
}
function writeURL(){
  const hash=mode==='walk'?'walk':mode==='orbit'?cars[selected].key:'photo-'+(selected>=0?cars[selected].key+'-'+views[angle][0]:spots[hall][0])
  try{history.replaceState(null,'','#'+hash)}catch{}
}
function clearMode(){
  leave();$('tip').hidden=true;$('actionHint').hidden=true
  touring=false;interrupted=false;elapsed=0
  if(gallery){gallery.tour=false;gallery.stop()}
  if(overlay.open)overlay.close()
  clearTimeout(notice);$('toast').hidden=true
  intent++
}
function walk(i=-1,to){
  if(!ready)return
  clearMode();mode='walk';selected=-1
  canvas.hidden=false;photo.hidden=true
  gallery.walk(i,to);gallery.setActive(true);gallery.pose();$('low').textContent=gallery.walker.crouch?'站立':'低视角'
  const w=gallery.walker;feedback(w,-1,0,20)
  hud();writeURL()
}
function orbit(i,shot=0,tour=false){
  if(!ready){photograph(i,shot);return}
  clearMode();mode='orbit';selected=loop(i,cars.length);angle=loop(shot,views.length)
  touring=tour;elapsed=0
  canvas.hidden=false;photo.hidden=true
  gallery.focus(selected,views[angle][0],tour);gallery.setActive(true)
  if(tour)gallery.orbit.az-=.197
  hud();writeURL()
}
function tourTick(dt){
  if(!touring||interrupted||overlay.open)return
  const t=elapsed/8
  elapsed+=dt
  const b=Math.min(1,elapsed/8)
  gallery.orbit.az+=(b-t)*.394
  gallery.orbit.el+=(Math.sin(b*Math.PI)-Math.sin(t*Math.PI))*.096
  gallery.repaint=true
  $('track').firstElementChild.style.transform='scaleX('+b+')'
  if(b>=1)orbit(selected+1,0,true)
}
function toggleTour(){
  if(touring){walk();return}
  orbit(selected>=0?selected:0,0,true)
}
function stopOrbit(){
   if(!touring)return
   touring=gallery.tour=false;hud()
}
function back(){
  if(overlay.open){overlay.close();return}
  if(hidden){clean(false);return}
  if(locked()){leave();return}
  if(mode==='walk'&&mapEnabled){toggleMap(false);return}
 if(mode==='photo'&&scale>1){resetView();return}
  if(mode==='photo'&&selected>=0)photograph(-1)
  else if(mode==='orbit'||mode==='photo')walk()
  else if(mode==='walk')walk(-1,0)
}
function resetView(){
 if(mode==='walk')walk(-1,0)
 else if(mode==='orbit')orbit(selected,angle)
 else{scale=1;ox=oy=0;fit();hud()}
}
function setShot(i){
 if(mode==='walk'){walk(-1,loop(i,3));return}
 if(selected<0){hall=loop(i,spots.length);photograph(-1);return}
 if(mode==='orbit')orbit(selected,i)
 else photograph(selected,i)
}
function change(step){
 if(mode==='walk')setShot(level+step)
 else if(selected<0)setShot(hall+step)
 else if(mode==='orbit')orbit(selected+step,angle,touring)
 else photograph(loop(selected+step,cars.length),angle)
}
function visit(){
 if(mode!=='walk')return
 const hit=gallery.pick()
 const distances=gallery.vectors.map(p=>p.distanceTo(gallery.camera.position))
 const closest=distances.indexOf(Math.min(...distances))
 if(!locked()&&distances[closest]<9.6)orbit(closest)
 else if(hit>=0||distances[closest]<7.75)orbit(hit>=0?hit:closest)
 else toast('请靠近赛车或将视线对准车身')
}
function progress(n,total){
 $('progress').hidden=n>=total
 $('progress').querySelector('span').textContent=n===total-1?'正在准备灯光':'正在布置展厅　'+Math.floor(n/total*100)+'%'
 $('progress').querySelector('i').style.transform='scaleX('+n/total+')'
}
function fallback(msg){
  failed=true;ready=false;$('progress').hidden=true
  photograph(selected,angle);toast(msg,6500)
}
function quality(i,status){
  if(status==='failed')toast('高清模型加载失败，仍可继续参观。')
}

function drawPhoto(){
   const ax=Math.max(0,(bw*scale-innerWidth)/2),ay=Math.max(0,(bh*scale-innerHeight)/2)
   ox=clamp(ox,-ax,ax);oy=clamp(oy,-ay,ay)
   photo.style.transform=`translate3d(${ox}px,${oy}px,0) scale(${scale})`
   picks.style.cursor=scale>1?'grab':'zoom-in'
   $('resetView').hidden=scale===1
}
function fit(){
   if(ready)gallery.resize()
   const cover=Math.min(Math.max(innerWidth/16,innerHeight/9),Math.min(innerWidth/16,innerHeight/9)*(selected<0?1.055:1.015))
   bw=16*cover;bh=9*cover
   Object.assign(photo.style,{width:bw+'px',height:bh+'px',left:(innerWidth-bw)/2+'px',top:(innerHeight-bh)/2+'px'})
   if(mode==='photo'||mode==='loading')drawPhoto()
}
function magnify(value,x=innerWidth/2,y=innerHeight/2){
   const ratio=clamp(value,1,5)/scale
   scale*=ratio
   ox=(x-innerWidth/2)*(1-ratio)+ox*ratio
   oy=(y-innerHeight/2)*(1-ratio)+oy*ratio
   drawPhoto()
}
function createPicks(key){
  picks.replaceChildren()
  const fixed={Twins:['r26','r26-27'],Timeline:['mp421','e20','w11','w14','rb20'],Six:['w17','sf26','r26','r26-27','rb22','mac26']}
  for(const [id,x,y,u,v] of shots[key].hot){
    if(fixed[key]&&!fixed[key].includes(id))continue
    const i=cars.findIndex(c=>c.key===id)
    const el=document.createElement('button');el.setAttribute('aria-label',displayName(i))
    const height=Math.max(.043,v-y),width=Math.min(u-x,.48)
    Object.assign(el.style,{left:((x+u-width)*50)+'%',top:((v+y-height)*50)+'%',height:height*100+'%',width:width*100+'%'})
    el.dataset.index=i
    el.onpointerenter=()=>{if(!isTouch)$('tip').innerHTML=`<b>${cars[i].year}</b>${displayName(i)}`}
    el.onpointermove=e=>{
      if(isTouch||e.buttons)return
      const box=$('tip')
      box.hidden=false
      box.style.left=clamp(e.clientX+16,5,innerWidth-box.offsetWidth-8)+'px';box.style.top=clamp(e.clientY-52,5,innerHeight-48)+'px'
    }
    el.onpointerleave=()=>$('tip').hidden=true
    el.onclick=e=>{if(e.detail===0)photograph(i)}
    picks.appendChild(el)
  }
}
async function photograph(i,shot=0){
   clearMode();mode='photo';selected=i;angle=loop(shot,views.length)
   gallery?.setActive(false)
   const id=intent
   const key=i<0?spots[hall][0]:cars[i].key+'_'+views[angle][0]
   const next=new Image();next.src='plates/'+key+'.webp'
   try{await next.decode()}catch{if(id===intent)toast('找不到图像文件 '+key);return}
   if(id!==intent)return
   picture.src=next.src;picture.alt=i<0?spots[hall][1]:displayName(i)+' · '+views[angle][1]
   scale=1;ox=oy=0
   photo.hidden=false;canvas.hidden=true
   fit();createPicks(key);hud();writeURL()
}
function switchMode(){
 if(mode==='photo')selected<0?walk():orbit(selected,angle)
 else photograph(selected,angle)
}
const notes=[
 '从低矮的鼻锥向后看，封闭轮罩和座舱盖连成两道曲面。绕到车后，可以看到尾翼下方的两台风扇。',
 '镜面银色车身会映出展厅的灯带。靠近前轮，可以观察轮胎表面的纵向沟槽，以及前翼和鼻锥的连接方式。',
 '沿金色饰线看向鼻锥，前悬架上方的高度变化十分明显。开放式座舱也能从侧面直接看清。',
 '从银色车头沿青绿色腰线向后看，车身逐渐过渡到深色的星形图案。正面机位能看清前翼各层翼片之间的间隙。',
 '黑色车身与青绿色饰线形成对照。在座舱附近降低视线，可以观察进气口、侧箱和底板的相对高度。',
 '先看黄色鼻锥两侧的悬架，再沿深蓝色侧箱走到后轮前方，观察气流通道如何收窄。',
 '从正面绕向侧方，留意银色表面在不同角度如何映出顶灯，以及青绿色线条如何绕过侧箱。',
 '红色车身和白色引擎盖形成清晰的分界。沿车侧向后走，可以看到后轮前方车身向内收拢的曲面。',
 '柏林发布版。观察银色侧箱与后部红色区域的分界，再与右侧的 27 号车比较车身标识、轮毂和座舱。',
 '27 号车。与左侧的柏林发布版并排陈列。切换到俯视机位，可以对照两辆车的鼻锥、侧箱和车尾。',
 '从黄色鼻锥沿深蓝色车身移向后轮，可以观察红牛图案跨过的曲面。切换到前翼机位查看翼片、端板和轮胎。',
 '黑白涂装在左右两侧呈现不同的明暗分布。绕过车头，从另一侧回看侧箱上的图案。',
 '2018 赛季，Max Verstappen 驾驶的 33 号赛车。沿着前翼向后看，留意侧箱前方的导流板和轮胎的黄色软胎标识。',
 '2018 年 2 月 19 日，Daniel Ricciardo 在银石驾驶 3 号赛车首次出场。这辆展车使用发布照片中的白色标识 P ZERO 光头胎。'
]
function modal(kicker,heading,body,small=true){
 leave();gallery?.stop()
 overlay.classList.toggle('small',small)
 $('kicker').textContent=kicker;$('panelTitle').textContent=heading;panel.innerHTML=body
 if(!overlay.open)overlay.showModal()
 overlay.scrollTop=0
}
function catalog(){
   // Group the three ground-floor exhibits without changing model IDs or the tour order.
   const order=cars.map((c,i)=>i).sort((i,j)=>positions[i].base-positions[j].base||i-j)

   modal('VALE DOURADO   /   XIV','展车目录',`<div class="grid">${order.map(i=>`<button style="--accent:#${cars[i].color}" data-car="${i}" aria-current="${i===selected}" aria-label="${displayName(i)}"><img alt="" src="plates/${cars[i].key}-small.webp"><small>${cars[i].team}<span>${cars[i].year==='CONCEPT'?'概念车':cars[i].year}</span></small><strong>${label(i)}</strong></button>`).join('')}</div><p class="fine">${mode==='walk'?'选择赛车后，你会站在对应的展台前。按 E 近看车身。':'选择赛车查看整车。方向键可以切换车型和机位。'}</p>`,false)
   panel.querySelectorAll('[data-car]').forEach(el=>el.onclick=()=>{
      const i=+el.dataset.car
      if(mode==='walk')walk(i)
      else if(mode==='orbit')orbit(i)
      else photograph(i)
   })
}
function details(){
  const i=selected>=0?selected:lastHit>=0?lastHit:nearest
  const c=cars[i],values=measures[c.key].span
  modal(`${two(i+1)} / ${cars.length}     ·     ${c.year}`,displayName(i),`<img class="feature" src="plates/${c.key}-small.webp" alt="${displayName(i)}">
  <p>${notes[i]}</p><div class="spec">${[2,0,1].map((a,j)=>`<div>${['车长','车宽','车高'][j]}<b>${values[a].toFixed(3)} m</b></div>`).join('')}</div>
  <p class="fine">尺寸根据当前展车模型的外包范围测量。${i===0?'X-01 为原创概念赛车。':''}</p>
  <div id="more"></div>`)
  const links=$('more')
  if(ready){
    const button=document.createElement('button');button.className='gold'
    button.innerHTML=icon('walk')+'走到展台前';button.onclick=()=>walk(i)
    links.appendChild(button)
  }
  const jump=document.createElement('button');jump.className='outline'
  jump.innerHTML=icon('photo')+'高清摄影';jump.onclick=()=>photograph(i)
  links.appendChild(jump)
}
function help(){
 modal('1996UNO    /    GALLERY','参观指南',`<h3>步行参观</h3>
 <p>中央的 X-01 两侧陈列着两辆 RB14，前方一层是 2006 至 2024 年的赛车，最上层陈列 2026 赛季的六辆车。两侧楼梯通往上层。按 M 可以选择展车。</p>
 <dl><dt>W A S D</dt><dd>前进、向左、后退、向右</dd>
 <dt>点击画面</dt><dd>使用鼠标自由转向，Esc 释放鼠标。也可以按住左键拖动。若浏览器无法锁定鼠标，移到窗口边缘可持续转向。</dd>
 <dt>Shift　/　C</dt><dd>按住快走，按 C 切换低视角</dd>
 <dt>滚轮　/　方向键</dt><dd>调节视野，或用键盘转向</dd>
 <dt>1　2　3</dt><dd>中央展台、历代赛车、2026 赛季</dd>
 <dt>E　/　P</dt><dd>近看面前的赛车，或切换高清摄影</dd>
 <dt>G</dt><dd>显示或隐藏导览图。地图上的金色箭头表示你的位置和朝向。</dd>
 <dt>M　/　I</dt><dd>打开目录或查看展车资料</dd>
 <dt>R　/　H　/　F</dt><dd>复位、隐藏界面、全屏</dd></dl>
 <h3>近看与摄影</h3><p>近看时拖动旋转，右键拖动平移，滚轮缩放。左右方向键切换赛车，上下方向键切换机位。按 Esc 返回，按空格键暂停或继续自动导览。</p>
 <p>高清摄影使用 Blender 在同一座展厅中渲染。点击照片或滚动滚轮放大，拖动查看细节。触屏可以双指缩放。</p>
 <hr><h3>模型与授权</h3>
 <p class="fine">E20、W14 由 VTX 制作，按 CC BY-NC-SA 4.0 许可使用，限非商业用途，改编模型沿用同一许可。W17、SF-26、R26、RB22 和 MAC-26 的基础模型由 Dave Love SketchFab 制作，采用 CC BY 4.0 许可。展览使用了经过调整的网格、材质和车身组件。</p>
 <a href="credits.html" target="_blank" rel="noopener">完整署名与授权 ↗</a>`)
}
$('home').onclick=()=>ready?walk(-1,0):photograph(-1)
$('back').onclick=back
$('catalog').onclick=catalog
$('guide').onclick=help
$('details').onclick=details
$('prev').onclick=()=>change(-1)
$('next').onclick=()=>change(1)
$('clean').onclick=()=>clean(true)
$('restore').onclick=()=>clean(false)
$('dismiss').onclick=()=>overlay.close()
$('resetView').onclick=resetView
$('mode').onclick=()=>switchMode()
$('walkMode').onclick=()=>walk(selected)
$('tour').onclick=toggleTour
$('low').onclick=()=>crouch()
$('examine').onclick=visit
overlay.addEventListener('click',e=>{
 if(e.target!==overlay)return
 const r=overlay.getBoundingClientRect()
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)overlay.close()
})
function crouch(){
 if(mode!=='walk')return
 gallery.walker.crouch=!gallery.walker.crouch;gallery.repaint=true
 $('low').textContent=gallery.walker.crouch?'站立':'低视角'
}
async function fullscreen(){
 try{
   if(document.fullscreenElement)await document.exitFullscreen()
   else await document.documentElement.requestFullscreen()
 }catch{toast('浏览器未开放全屏功能。')}
}
$('full').onclick=fullscreen
document.addEventListener('fullscreenchange',()=>{
  const full=!!document.fullscreenElement
  $('full').innerHTML=icon(full?'contract':'expand')
  $('full').title=full?'退出全屏':'全屏 (F)'
})
if(!document.fullscreenEnabled)$('full').hidden=true
const keys=['KeyW','KeyS','KeyA','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ShiftLeft','ShiftRight']
addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||overlay.open||mode==='loading')return
 const k=e.code
 if(k==='Escape'){
   if(simulated){leave();return}
   if(locked()||performance.now()-lockTime<280)return
   e.preventDefault();back();return
 }
 if(k==='Space'&&document.activeElement?.tagName==='BUTTON'&&!touring)return
 if(mode==='walk'&&keys.includes(k)){
   e.preventDefault();gallery.keys.add(k);return
 }
 if(e.repeat)return
 if(k==='KeyH'){clean(!hidden);return}
 if(k==='KeyF'){fullscreen();return}
 if(k==='KeyG'&&mode==='walk'){toggleMap(!mapEnabled);return}
 if(k==='KeyM'){catalog();return}
 if(k==='KeyI'){details();return}
 if(k==='Slash'){help();return}
 if(k==='KeyR'){resetView();return}
 if(k==='KeyP'&&ready){switchMode();return}
 if(k==='KeyC'&&mode==='walk'){crouch();return}
 if(k==='KeyE'||k==='Enter'&&document.activeElement?.tagName!=='BUTTON'){
   if(mode==='walk')visit();else back()
   return
 }
 if(k==='Space'&&touring){
    e.preventDefault();interrupted=!interrupted
    $('instructions').textContent=interrupted?'导览已暂停 · 空格键继续':'按空格键暂停或继续'
    return
 }
 if(k==='KeyT'&&ready){toggleTour();return}
 const digit=numberKeys.indexOf(e.key)
 if(digit>=0&&digit<(mode==='walk'?3:selected<0?8:6)){setShot(digit);return}
 if(k==='ArrowLeft'||k==='ArrowRight'){e.preventDefault();change(k==='ArrowLeft'?-1:1)}
 if(k==='ArrowUp'||k==='ArrowDown'){
   e.preventDefault();setShot((selected<0?hall:angle)+(k==='ArrowUp'?-1:1))
 }
 if(mode!=='walk'&&ready&&['KeyW','KeyA','KeyS','KeyD'].includes(k)){
    walk(selected);gallery.keys.add(k)
 }
})
addEventListener('keyup',e=>gallery?.keys.delete(e.code))
document.documentElement.addEventListener('mouseleave',()=>{edgeX=edgeY=0})
addEventListener('blur',()=>{leave();gallery?.stop();pointers.clear();document.body.classList.remove('grab')})
document.addEventListener('visibilitychange',()=>{if(document.hidden)gallery?.stop()})
document.addEventListener('pointerlockchange',()=>{
 simulated=false;requested=false
 if(mode!=='walk'&&document.pointerLockElement===canvas){document.exitPointerLock();return}
 lockChanged()
})
function lockChanged(){
 edgeX=edgeY=0;cancelAnimationFrame(edgeFrame);edgeFrame=0
 const on=locked()
 document.body.classList.toggle('locked',on);$('tip').hidden=true
 $('reticle').hidden=!on
 $('actionHint').hidden=true
 lockTime=performance.now();pointers.clear();document.body.classList.remove('grab')
 if(!on){gallery?.stop();$('toast').hidden=true}
 else {gallery.repaint=true;toast('WASD 移动　·　Shift 快走　·　G 导览图　·　Esc 释放鼠标',2900)}
}
// Headless windows, embedded WebViews and restricted file pages can reject Pointer Lock.
// Keep relative look usable there, including continuous rotation at the viewport boundary.
function noLock(){
 if(!requested||mode!=='walk'||overlay.open||locked())return
 requested=false;simulated=true;lockChanged()
 toast('鼠标转向　·　G 导览图　·　C 低视角　·　Esc 释放鼠标',2600)
}
function edgeLook(){
 if(edgeFrame)return
 let previous=performance.now()
 function tick(t){
   edgeFrame=0
   if(!simulated||(!edgeX&&!edgeY))return
   gallery.rotate(edgeX,edgeY,clamp(t-previous,1,52)*.00144)
   previous=t;edgeFrame=requestAnimationFrame(tick)
 }
 edgeFrame=requestAnimationFrame(tick)
}
function lock(){
 requested=true
 if(!canvas.requestPointerLock){noLock();return}
 try{canvas.requestPointerLock()?.catch(noLock)}catch{noLock()}
}
document.addEventListener('pointerlockerror',noLock)
document.addEventListener('mousemove',e=>{
 if(mode==='walk'&&locked()){
    if(performance.now()-lockTime>25)gallery.rotate(e.movementX,e.movementY)
    if(simulated){
       edgeX=clamp((e.clientX-innerWidth+36)/35,0,1)-clamp((36-e.clientX)/35,0,1)
       edgeY=clamp((e.clientY-innerHeight+28)/27,0,1)-clamp((28-e.clientY)/27,0,1)
       edgeLook()
    }
    return
 }
 if(hidden){
   document.body.classList.add('showRestore');clearTimeout(screenTimer)
   screenTimer=setTimeout(()=>document.body.classList.remove('showRestore'),1450)
 }
})
const pointers=new Map()
function spacing(){
 const [a,b]=[...pointers.values()]
 return b?Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)):1
}
stage.addEventListener('contextmenu',e=>e.preventDefault())
stage.addEventListener('pointerdown',e=>{
 if(mode==='loading'||overlay.open)return
 if(locked()){if(e.button===2)leave();else if(e.button===0)visit();return}
 stage.setPointerCapture(e.pointerId)
 const i=e.target.closest('[data-index]')?.dataset.index
 pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,ox:e.clientX,oy:e.clientY,button:e.button,moved:false,index:i})
 if(pointers.size>1)pointers.forEach(q=>q.moved=true)
 document.body.classList.add('grab');$('tip').hidden=true
})
stage.addEventListener('pointermove',e=>{
 const state=pointers.get(e.pointerId);if(!state||locked())return
 const old=spacing(),dx=e.clientX-state.x,dy=e.clientY-state.y
 state.x=e.clientX;state.y=e.clientY
 if(Math.hypot(state.x-state.ox,state.y-state.oy)>4)state.moved=true
 if(!state.moved)return
 if(mode==='orbit')stopOrbit()
 if(pointers.size===2){
   const ratio=spacing()/old
   if(mode==='photo')magnify(scale*ratio)
   else gallery.zoom(-Math.log(ratio)/.0012)
 }else if(mode==='photo'){
   if(scale>1){ox+=dx;oy+=dy;drawPhoto()}
 }else if(mode==='walk')gallery.rotate(dx*1.45,dy*1.45)
 else if(state.button===2||e.shiftKey)gallery.pan(dx,dy)
 else gallery.rotate(dx,dy)
})
stage.addEventListener('pointerup',e=>{
 const state=pointers.get(e.pointerId);pointers.delete(e.pointerId)
 if(!pointers.size)document.body.classList.remove('grab')
 if(locked()||!state||state.button!==0)return
 if(state.moved){
    const dx=state.ox-state.x
    if(mode==='photo'&&scale===1&&Math.abs(dx)>76&&Math.abs(dx)>Math.abs(state.oy-state.y)*1.55)
       setShot((selected<0?hall:angle)+Math.sign(dx))
    return
 }
 if(mode==='walk'){
    if(e.pointerType==='mouse')lock()
    else{const i=gallery.pick(state.x,state.y);if(i>=0)orbit(i)}
 }else if(mode==='photo'){
    if(state.index!==undefined)photograph(+state.index)
    else magnify(scale>1?1:2.12,state.x,state.y)
 }else if(mode==='orbit'){
    const i=gallery.pick(state.x,state.y)
    if(i>=0&&i!==selected)orbit(i)
 }
})
stage.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);document.body.classList.remove('grab')})
stage.addEventListener('wheel',e=>{
 e.preventDefault()
 const delta=e.deltaY*(e.deltaMode===1?18:1)
 if(mode==='photo')magnify(scale*Math.exp(-delta*.00138),e.clientX,e.clientY)
 else if(ready){stopOrbit();gallery.zoom(delta)}
},{passive:false})
const stick=$('touchStick')
function stickMove(e){
 const b=stick.getBoundingClientRect(),x=e.clientX-b.x-b.width/2,y=e.clientY-b.y-b.height/2
 const d=Math.max(31,Math.hypot(x,y))
 gallery.walker.stick=[x/d,y/d]
 stick.firstElementChild.style.transform=`translate(${31*x/d}px,${31*y/d}px)`
}
stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);stickMove(e)}
stick.onpointermove=e=>{if(stick.hasPointerCapture(e.pointerId))stickMove(e)}
stick.onlostpointercapture=()=>{gallery.walker.stick=[0,0];stick.firstElementChild.style.transform='none'}
addEventListener('resize',fit)
const route=()=>{
 const ref=location.hash.slice(1)
 if(ref.startsWith('photo-')){
   const name=ref.slice(6)
   const i=cars.findIndex(c=>name.startsWith(c.key+'-')&&views.some(v=>name===c.key+'-'+v[0]))
   hall=Math.max(0,spots.findIndex(v=>v[0]===name))
   photograph(i,i<0?0:views.findIndex(v=>name.endsWith('-'+v[0])))
 }else{
   const i=cars.findIndex(c=>c.key===ref)
   if(ready)i>=0?orbit(i):walk(-1,0)
   else photograph(i)
 }
}
addEventListener('hashchange',()=>{if(ready||failed)route()})
async function boot(){
 $('hud').hidden=true
 $('catalog').disabled=true
 fit();progress(0,14)
 try{
   gallery=new Gallery(canvas,{quality,progress,location:feedback,error:fallback,advance:tourTick})
   await gallery.load()
   ready=true
 }catch(err){console.error(err);failed=true;ready=false;$('progress').hidden=true}
 $('hud').hidden=false;$('catalog').disabled=false
 route()
 if(failed)toast('无法启用三维视图，已切换到高清摄影。请使用支持 WebGL 2 的浏览器。',6300)
}
boot()
