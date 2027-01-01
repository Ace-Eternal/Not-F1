'use strict'
const byId = id => document.getElementById(id)
const captures = window.rb14Registration
const labels = {L:'银石左侧', R:'银石右侧', F:'棚拍正面', A:'棚拍左上', Q:'棚拍左前'}
const regions = {
  'engine bull':'机盖公牛',
  'sidepod word':'侧箱字样',
  'number':'车手号码',
  'upper sidepod cobalt':'侧箱蓝色块',
  'nose cobalt':'鼻锥蓝色块',
  'left inlet lip cobalt':'进气口上翼',
  'nose bull':'鼻锥公牛'
}
const notes = {
  'engine bull':'观察公牛的角尖、前蹄间隙和尾部缺口。两侧分别从银石赛道照片描边。',
  'sidepod word':'比较字母的倾斜程度和故意留白的像素缺口。观察角度变化时，侧箱曲面会压缩字距。',
  'number':'号码周围的留白决定了远处能否识别 3 号车。',
  'upper sidepod cobalt':'检查长条形蓝色块的转折和矩形缺口。表面高光会影响浅蓝色区域的识别。',
  'nose cobalt':'鼻锥沿中心线展开，比较跨越转折处的蓝色色块及两侧公牛之间的间隙。',
  'left inlet lip cobalt':'左侧进气口上方的小翼采用独立贴图区域。检查蓝色阶梯边缘和外侧折角。',
  'nose bull':'车鼻公牛的主体轮廓沿用原模型贴图中的图形，再参照照片重绘白色斑驳边缘。'
}
const vectors = {
  'bodyL':['左侧车身',20,15,4990,1670],
  'bodyR':['右侧车身',20,1710,4990,1580],
  'nose':['鼻锥展开',5050,10,3100,1870],
  'wing':['前翼底色',5050,1910,3100,1330],
  'side':['左右导流板',3460,3335,3090,710],
  'inlets':['进气口上翼',6580,3335,1494,716],
  'rear':['后翼端板',20,3335,1515,708],
  'full':['完整图稿',0,0,8192,4096]
}
const all = Object.entries(captures).flatMap(([key,info])=>info.marks.map((mark,i)=>({key,mark,info,i})))
const views = byId('views'), region = byId('regions'), pictures = byId('triptych')
const select = byId('sourceView'), ref = byId('ref')
const button = (container,title,selected,fn) => {
  const b = document.createElement('button')
  b.textContent = title
  b.setAttribute('aria-pressed',selected)
  b.addEventListener('click',fn)
  container.append(b)
  return b
}
const percent = n=>(n*100)+'%'
function fitImage(img,x,y,w,h,W,H) {
  const style = img.style
  style.left=percent(-x/w)
  style.top=percent(-y/h)
  style.width=percent(W/w)
  style.height=percent(H/h)
}
function chooseVector() {
  const [,x,y,w,h] = vectors[select.value]
  const viewport = byId('pattern')
  viewport.style.aspectRatio=w+'/'+h
  fitImage(byId('atlas'),x,y,w,h,8192,4096)
}
for (const [key,[title]] of Object.entries(vectors)) {
  select.add(new Option(title,key))
}
select.addEventListener('change',chooseVector)
function moveFocus(x,y) {
  pictures.style.setProperty('--x',percent(x))
  pictures.style.setProperty('--y',percent(y))
}
function setZoom() {
  const z=+byId('scale').value
  pictures.style.setProperty('--zoom',z)
  byId('factor').textContent=z+'×'
}
byId('scale').oninput=setZoom
byId('zero').onclick=()=>{
  byId('scale').value=1
  moveFocus(.5,.5)
  setZoom()
}
for(const crop of document.querySelectorAll('.crop')){
  crop.addEventListener('pointermove',event=>{
    const rect=crop.getBoundingClientRect()
    pictures.classList.add('inspect')
    moveFocus((event.clientX-rect.left)/rect.width,(event.clientY-rect.top)/rect.height)
  })
  crop.addEventListener('pointerleave',()=>pictures.classList.remove('inspect'))
  crop.addEventListener('click',()=>{
    byId('scale').value=+byId('scale').value===1?2:1
    setZoom()
  })
}
ref.onerror=()=>{
  byId('missing').hidden=false
  byId('refCrop').hidden=true
}
ref.onload=()=>{
  byId('missing').hidden=true
  byId('refCrop').hidden=false
}
let current=0
function show(idx,record=true){
  current=(idx+all.length)%all.length
  const {key,info,mark,i}=all[current]
  if(record)location.hash=key+'-'+(i+1)
  const focusId=document.activeElement?.dataset?.select
  views.replaceChildren()
  Object.keys(labels).forEach((tag,index)=>{
    const b=button(views,labels[tag],key===tag,()=>show(all.findIndex(a=>a.key===tag)))
    b.dataset.select='v'+tag
    const small=document.createElement('span')
    small.textContent=String(index+1).padStart(2,'0')
    b.prepend(small)
  })
  region.replaceChildren()
  info.marks.forEach(({feature},index)=>{
    const b=button(region,regions[feature],i===index,()=>show(current-i+index))
    b.dataset.select='m'+index
  })
  if(focusId)document.querySelector('[data-select="'+focusId+'"]')?.focus({preventScroll:true})
  const [x,y,X,Y]=mark.box, w=X-x, h=Y-y
  pictures.style.setProperty('--ratio',w/h)
  byId('area').textContent=w+' × '+h+' px'
  byId('count').textContent=String(current+1).padStart(2,'0')+' / '+all.length
  byId('photoLabel').href=info.url
  byId('linkOut').href=info.url
  const src='reference/'+encodeURIComponent(info.file)
  if(ref.getAttribute('src')!==src)ref.src=src
  fitImage(ref,x,y,w,h,...info.dimensions)
  byId('model').src=mark.render
  byId('diff').src=mark.difference
  for(const [id,label] of [['ref','照片'],['model','模型'],['diff','轮廓差异']]){
    byId(id).alt=labels[key]+'，'+regions[mark.feature]+'，'+label
  }
  byId('iou').textContent=mark.iou.toFixed(3)
  byId('offset').textContent=mark.centroid_difference_xy_px.map(v=>(v>0?'+':'')+v.toFixed(1)).join(' / ')
  byId('annotation').textContent=notes[mark.feature]
  const remark=mark.excluded_photo_floor_polygon
    ? ' 已排除照片中的浅色地面，保留地面时交并比为 '+mark.before_floor_exclusion.toFixed(3)+'。'
    : ''
  byId('explanation').textContent='共同覆盖 '+mark.intersection_px.toLocaleString('zh-CN')+' 像素，总覆盖 '+mark.union_px.toLocaleString('zh-CN')+' 像素。偏移量依次为水平和垂直方向，向右、向下为正。'+remark
  select.value=key==='R'?'bodyR':(key==='Q'||key==='F')?'nose':mark.feature==='left inlet lip cobalt'?'inlets':'bodyL'
  chooseVector()
  moveFocus(.5,.5)
}
byId('prevMark').onclick=()=>show(current-1)
byId('nextMark').onclick=()=>show(current+1)
document.addEventListener('keydown',event=>{
  if(['INPUT','SELECT'].includes(event.target.tagName)||event.ctrlKey||event.altKey||event.metaKey)return
  if(event.key==='ArrowLeft'||event.key==='ArrowRight'){
    event.preventDefault()
    show(current+(event.key==='ArrowRight'?1:-1))
  }
})
function hashIndex(){
  return Math.max(0,all.findIndex(a=>'#'+a.key+'-'+(a.i+1)===location.hash))
}
window.addEventListener('hashchange',()=>{if(hashIndex()!==current)show(hashIndex(),false)})
show(hashIndex(),false)
