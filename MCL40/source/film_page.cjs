/* 2026-12-27 · Codex。仅在本地依次运行桌面和触屏会话，不生成截图、视频或新媒体。 */
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const root = path.resolve(__dirname, '..')
const output = path.join(root, 'checks', 'cinema', 'film_page')
const scratch = path.join(root, 'work', 'film_page', 'tmp')
fs.mkdirSync(output, {recursive:true})
fs.mkdirSync(scratch, {recursive:true})
process.env.TEMP = process.env.TMP = process.env.TMPDIR = scratch
const {chromium} = require('../preview/node_modules/playwright')
const target = pathToFileURL(path.join(root, 'film.html')).href
const desktop = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const mobile = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
const devices = [
  {name:'desktop',browser:desktop,width:1440,height:900,layouts:[[960,720],[1280,720],[1920,1080],[2560,1080]]},
  {name:'mobile',browser:mobile,width:390,height:844,layouts:[[320,640],[360,800],[475,750],[570,756],[571,760],[620,750],[844,390]]}
]
const times = [0,4,7.5,11,14.5,17.5,21,24.5,28.5,31,34,37,41]
const groups = {
  '赛道':['Apex','Afterglow'],
  '棚拍':['Hero','RearQuarter','Service','Underfloor','Obsidian','Profile','Vertical'],
  '车身与翼面':['Nose','FrontWing','RearWing','FrontActuator','Inlet','Suspension'],
  '驾驶舱':['Cockpit','Halo','WheelFace','Buckle','Pedals'],
  '机械':['Brake','Lock','Shield','RearBrake','Rotor','PowerUnit','Headers','Cooling','UpperCooler','Exhaust']
}

function readSize(file) {
  const block = Buffer.alloc(24)
  const fd = fs.openSync(file, 'r')
  try {
    assert.equal(fs.readSync(fd,block), block.length)
    assert.equal(block.toString('hex',0,8), '89504e470d0a1a0a')
    const dims = [block.readUInt32BE(16),block.readUInt32BE(20)]
    assert(dims.every(n=>n>0))
    return dims
  } finally { fs.closeSync(fd) }
}

async function layout(page, device, record) {
  for (const [width,height] of [...device.layouts,[device.width,device.height]]) {
    await page.setViewportSize({width,height})
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
    const view = await page.evaluate(()=>{
      const box = selector=>document.querySelector(selector).getBoundingClientRect()
      const player = box('#cinema'), action = box('.launch'), tools = box('.bar')
      return {
        viewport:[innerWidth,innerHeight],player:[player.width,player.height],
        spill:document.documentElement.scrollWidth-innerWidth,
        navGap:box('.mast nav').left-box('.identity').right,
        navEnd:innerWidth-box('.mast nav').right,
        controlsGap:tools.left-action.right,
        contained:action.left>=player.left && tools.right<=player.right+1 &&
          action.top>=player.top && tools.bottom<=player.bottom+1,
        rail:box('#chapters').width,filters:box('#filters').width
      }
    })
    record.views.push(view)
    assert.equal(view.spill,0)
    assert(view.navGap>=3 && view.navEnd>=0,JSON.stringify(view))
    assert(view.controlsGap>=0 && view.contained, JSON.stringify(view))
    assert(view.rail>150 && view.filters>220)
  }
}

async function inspectMotion(page,tap,device,record,circuit,display=false) {
  // 在暂停时跨镜头单步。分别核对播放器所示工程帧号、媒体时间和实际呈交的解码帧。
  const keyboard=device.name==='desktop'
  const total=display?192:circuit?240:1152
  const split=display||circuit?120:744
  const labels=n=>circuit ? (n<120?'A':'B')+String(n%120+1).padStart(4,'0') : (display?'D':'F')+String(n+1).padStart(4,'0')
  record.frames=[]
  record.rates=[]
  record.controls=[]
  for (const [width,height] of [...device.layouts,[device.width,device.height]]) {
    await page.setViewportSize({width,height})
    const rects = await page.evaluate(()=>{
      const tags=['#prevFrame','#play','#nextFrame','.elapsed','#seek','#end','#rate','#audio','#loudness','#full']
      const stage=document.querySelector('#cinema').getBoundingClientRect()
      const rects=tags.map(s=>[s,document.querySelector(s).getBoundingClientRect()]).filter(([,r])=>r.width>0 && r.height>0)
      const hits=[]
      for (let i=0;i<rects.length;i++) {
        const [id,a]=rects[i]
        if(a.left<stage.left-1 || a.right>stage.right+1 || a.top<stage.top-1 || a.bottom>stage.bottom+1) hits.push(id)
        for (const [other,b] of rects.slice(i+1)) {
          if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 &&
             Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1) hits.push([id,other])
        }
      }
      return {viewport:[innerWidth,innerHeight],hits,seek:document.querySelector('#seek').getBoundingClientRect().width}
    })
    record.controls.push(rects)
    assert(rects.seek>62 && !rects.hits.length, JSON.stringify(rects))
  }
  for (const rate of [.5,.25,1]) {
    if (keyboard && rate===.25) await page.keyboard.press('s')
    else await tap('#rate')
    const actual=await page.locator('#movie').evaluate(v=>[v.playbackRate,v.defaultPlaybackRate,v.paused])
    assert.deepEqual(actual,[rate,rate,true])
    assert.equal(await page.locator('#rate').textContent(),rate+'×')
    record.rates.push(rate)
  }
  const seek=async index=>{
    await page.locator('#movie').evaluate((v,n)=>{
      window.anchorFrame=null
      v.requestVideoFrameCallback((now,info)=>{window.anchorFrame=Math.round(info.mediaTime*24)})
      v.currentTime=(n+.25)/24
    },index)
    await page.waitForFunction(n=>{
      const v=document.querySelector('#movie')
      return !v.seeking && v.paused && v.readyState>=2 && Math.abs(v.currentTime*24-n-.25)<.01 && window.anchorFrame===n
    },index)
  }
  const single=async (direction,index,needsNewFrame=true)=>{
    if (needsNewFrame) await page.evaluate(()=>{
      const v=document.querySelector('#movie')
      window.paintedTime=null
      v.requestVideoFrameCallback((now,info)=>{window.paintedTime=info.mediaTime})
    })
    if (keyboard && direction<0) await page.keyboard.press(',')
    else if(keyboard && index===split) await page.keyboard.press('.')
    else await tap(direction>0?'#nextFrame':'#prevFrame')
    await page.waitForFunction(([name,observe])=>{
      const v=document.querySelector('#movie')
      return !v.seeking && v.paused && v.readyState>=2 &&
        (!observe || window.paintedTime!=null) && !document.querySelector('#sourceFrame').hidden &&
        document.querySelector('#sourceFrame').textContent===name
    },[labels(index),needsNewFrame])
    const sample=await page.evaluate(observe=>({
      time:document.querySelector('#movie').currentTime,
      painted:observe ? window.paintedTime : null,
      readout:document.querySelector('#sourceFrame').textContent,
      title:document.querySelector('#sourceFrame').title,
      shot:Number(document.querySelector('#chapters [aria-current]').dataset.start)
    }),needsNewFrame)
    record.frames.push(sample)
    assert.equal(Math.floor(sample.time*24+.00001),index)
    if (needsNewFrame) assert.equal(Math.round(sample.painted*24),index,JSON.stringify(sample))
    if(index===split) assert.equal(sample.shot,split/24)
    if(index===split-1) assert(sample.shot<split/24)
  }
  await seek(split-1)
  await single(1,split)
  await single(-1,split-1)
  await seek(1)
  await single(-1,0)
  await single(-1,0,false)
  await seek(total-2)
  await single(1,total-1)
  await single(1,total-1,false)
  await seek(8)
}

async function shortPlayback(page, tap, device, record, display) {
  // 在同一播放器检查影片切换时的海报、章节、音量和下载入口。
  const track = record[display?'instruments':'track'] = {views:[],played:[]}
  const starts = [0,2.5,5,display?6.5:7.5]
  const name = display?'displayLink':'trackLink'
  const hash = display?'#instruments':'#track'
  const seconds = display?8:10
  await tap('#'+name)
  await page.waitForFunction(([target,total])=>{
    const v = document.querySelector('#movie')
    return location.hash===target && v.readyState>=1 && v.duration===total
  },[hash,seconds])
  await layout(page,device,track)
  const state = await page.evaluate(async()=>{
    const v = document.querySelector('#movie')
    const cover = new Image()
    cover.src = v.poster
    await cover.decode()
    return {
      duration:v.duration,video:[v.videoWidth,v.videoHeight],poster:[cover.naturalWidth,cover.naturalHeight],
      chapters:Array.from(document.querySelectorAll('#chapters button'),b=>Number(b.dataset.start)),
      file:v.src.split('/').pop(),title:document.querySelector('#lead h1').textContent,
      selected:document.querySelector('.mast a[aria-current]')?.id,
      paused:v.paused,
      links:Array.from(document.querySelectorAll('a.master,#notice a,#downloadFilm')).every(a=>a.href===v.src)
    }
  })
  assert.equal(state.file,display?'MCL40-Instruments.mp4':'MCL40-Circuit.mp4')
  assert.equal(state.selected,name)
  assert(state.title.endsWith(display?'仪表':'赛道') && state.links && state.paused)
  assert.equal(state.video[0]*9,state.video[1]*16)
  assert.equal(state.poster[0]*9,state.poster[1]*16)
  assert.deepEqual(state.chapters,starts)
  Object.assign(track,state)
  await tap('#audio')
  for (const t of starts) {
    await tap('#chapters [data-start="'+t+'"]')
    await page.waitForFunction(start=>{
      const v = document.querySelector('#movie')
      return !v.paused && !v.seeking && v.readyState>=2 && Math.abs(v.currentTime-start)<1.5 &&
        Number(document.querySelector('#chapters [aria-current]')?.dataset.start)===start
    },t)
    track.played.push(t)
    await tap('#play')
  }
  await inspectMotion(page,tap,device,track,!display,display)
  await tap('#filmLink')
  await page.waitForFunction(()=>{
    const v = document.querySelector('#movie')
    return location.hash==='#top' && v.readyState>=1 && v.duration===48
  })
  assert(await page.evaluate(()=>{
    const v = document.querySelector('#movie')
    return v.paused && v.muted && v.currentTime===0 && document.querySelector('#cinema').classList.contains('cover') &&
      document.querySelector('#downloadFilm').href===v.src && document.querySelectorAll('#chapters button').length===13
  }))
  await tap('#audio')
  await page.goBack()
  await page.waitForFunction(([target,total])=>document.querySelector('#movie').duration===total && location.hash===target,[hash,seconds])
  await page.goForward()
  await page.waitForFunction(()=>document.querySelector('#movie').duration===48 && location.hash==='#top')
  track.history = true
  assert(await page.locator('#notice').isHidden())
}

async function playback(page, tap, touch, record, device) {
  const playing = ()=>page.waitForFunction(()=>{
    const v = document.querySelector('#movie')
    return !v.paused && !v.seeking && v.currentTime>0 && v.readyState>=2
  })
  await page.waitForFunction(()=>document.querySelector('#movie').readyState>=1)
  const meta = record.movie = await page.evaluate(async()=>{
    const v = document.querySelector('#movie'), poster = new Image()
    poster.src = v.poster
    await poster.decode()
    return {
      duration:v.duration,video:[v.videoWidth,v.videoHeight],poster:[poster.naturalWidth,poster.naturalHeight],
      starts:Array.from(document.querySelectorAll('#chapters button'),x=>Number(x.dataset.start)),
      master:document.querySelector('a.master').href===v.src,
      initiallyPaused:v.paused,muted:v.muted
    }
  })
  assert(meta.master && meta.initiallyPaused && !meta.muted)
  assert(Math.abs(meta.duration-48)<.05)
  assert(Math.abs(meta.video[0]/meta.video[1]-2.4)<.01)
  assert(meta.poster.every(n=>n>0))
  assert.deepEqual(meta.starts,times)
  if (touch) {
    await tap('#later')
    await page.waitForFunction(()=>document.querySelector('#chapters').scrollLeft>20)
    await tap('#earlier')
    await page.waitForFunction(()=>document.querySelector('#chapters').scrollLeft<1)
  }
  await tap('#audio')
  assert(await page.locator('#movie').evaluate(v=>v.muted))
  await tap('#launch')
  await playing()
  await tap('#play')
  assert(await page.locator('#movie').evaluate(v=>v.paused))
  if (touch) await tap('#audio')
  else await page.keyboard.press('m')
  assert(await page.locator('#movie').evaluate(v=>!v.muted))
  if (!touch) {
    await page.locator('#loudness').press('ArrowLeft')
    assert(Math.abs(await page.locator('#movie').evaluate(v=>v.volume)-.99)<.001)
    await page.locator('#loudness').press('End')
    await page.locator('#cinema').focus()
    const at = await page.locator('#movie').evaluate(v=>v.currentTime)
    await page.keyboard.press('Shift+ArrowRight')
    assert(Math.abs(await page.locator('#movie').evaluate(v=>v.currentTime)-at-5)<.05)
    await page.keyboard.press('ArrowLeft')
    assert(Math.abs(await page.locator('#movie').evaluate(v=>v.currentTime)-at-3)<.05)
    await page.keyboard.press('Space')
    await playing()
    await page.keyboard.press('k')
  }
  await inspectMotion(page,tap,device,meta,false)
  await tap('#seek')
  await page.waitForFunction(()=>Math.abs(document.querySelector('#movie').currentTime-24)<1)
  await tap('#full')
  await page.waitForFunction(()=>!!document.fullscreenElement || document.querySelector('#cinema').classList.contains('expanded'))
  meta.fullscreen = await page.evaluate(()=>document.fullscreenElement?.id || 'expanded')
  await tap('#full')
  await page.waitForFunction(()=>!document.fullscreenElement && !document.querySelector('#cinema').classList.contains('expanded'))
  meta.played = []
  for (const start of times) {
    await tap('#chapters [data-start="'+start+'"]')
    await page.waitForFunction(t=>{
      const v = document.querySelector('#movie')
      return !v.paused && !v.seeking && v.readyState>=2 && Math.abs(v.currentTime-t)<1.5 &&
        Number(document.querySelector('#chapters [aria-current]')?.dataset.start)===t
    },start)
    meta.played.push(start)
    await tap('#play')
  }
  await page.locator('#movie').evaluate(v=>{ v.currentTime = v.duration-.35 })
  await tap('#play')
  await page.waitForFunction(()=>document.querySelector('#movie').ended && document.querySelector('#cinema').classList.contains('cover'))
  await tap('#launch')
  await playing()
  assert(await page.locator('#movie').evaluate(v=>v.currentTime<2))
  await tap('#photoLink')
  await page.waitForFunction(()=>document.querySelector('#movie').paused && location.hash==='#photographs')
  assert(await page.locator('#notice').isHidden())
  meta.replay = true
}

// 用浏览器真实触点检查单指换图、双指缩放和缩放后的平移。
async function touchGestures(page, box, checkPhoto) {
  const session = await page.context().newCDPSession(page)
  const x = box.x+box.width/2, y = box.y+box.height/2
  const send = (type,offsets)=>session.send('Input.dispatchTouchEvent',{
    type,touchPoints:offsets.map((dx,id)=>({id:id+1,x:x+dx,y}))
  })
  async function drag(start,end) {
    await send('touchStart',start)
    for (let step=1;step<=6;step++) {
      await send('touchMove',start.map((n,i)=>n+(end[i]-n)*step/6))
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>resolve())))
    }
    await send('touchEnd',[])
  }
  try {
    await drag([100],[-100])
    await checkPhoto('Afterglow')
    await drag([-100],[100])
    await checkPhoto('Apex')
    await drag([-38,38],[-100,100])
    await page.waitForFunction(()=>document.querySelector('#loupe').classList.contains('zoomed'))
    const before = await page.locator('#photo').boundingBox()
    await drag([0],[55])
    const after = await page.locator('#photo').boundingBox()
    assert(Math.abs(after.x-before.x)>20)
    await page.touchscreen.tap(x,y)
    assert(!await page.locator('#loupe').evaluate(e=>e.classList.contains('zoomed')))
    await page.touchscreen.tap(x,y)
    assert(await page.locator('#loupe').evaluate(e=>e.classList.contains('zoomed')))
  } finally { await session.detach() }
}

async function gallery(page, tap, touch, record) {
  const ordered = Object.values(groups).flat().sort()
  const machine = new Set(JSON.parse(fs.readFileSync(path.join(root,'preview/build.json'),'utf8')).views.map(v=>v.id))
  const angles = {Apex:'Hero', Afterglow:'Tail', Profile:'Side', Vertical:'Spine', Obsidian:'Low'}
  record.cameras = {}
  record.notes = {}
  const filters = page.locator('#filters button')
  assert.deepEqual(await filters.allTextContents(),['全部',...Object.keys(groups)])
  const thumbs = record.thumbs = await page.locator('#gallery img').evaluateAll(async nodes=>{
    const sizes = {}
    for (const img of nodes) {
      img.loading = 'eager'
      await img.decode()
      sizes[img.closest('button').dataset.id] = [img.getAttribute('src'),img.naturalWidth,img.naturalHeight]
    }
    return sizes
  })
  assert.deepEqual(Object.keys(thumbs).sort(),ordered)
  record.png = {}
  for (const id of ordered) {
    const folder = groups['赛道'].includes(id)?'circuit':'plates'
    const [url,w,h] = thumbs[id]
    assert.equal(url,'renders/thumbs/'+id+'.jpg')
    const size = readSize(path.join(root,'renders',folder,id+'.png'))
    record.png[id] = size
    assert(w>0 && h>0 && Math.abs((w/h)/(size[0]/size[1])-1)<.01,id+' 缩略图比例')
  }
  const checkFilter = async (index,expected)=>{
    const btn = filters.nth(index)
    if (touch) await btn.tap()
    else await btn.click()
    assert.equal(await btn.getAttribute('aria-pressed'),'true')
    assert.equal(Number(await page.locator('#count').innerText()),expected.length)
    const ids = await page.locator('.print:visible').evaluateAll(nodes=>nodes.map(el=>el.dataset.id).sort())
    assert.deepEqual(ids,[...expected].sort())
  }
  for (const [i,ids] of Object.values(groups).entries()) await checkFilter(i+1,ids)
  await checkFilter(0,ordered)
  const checkPhoto = async id=>{
    const folder = groups['赛道'].includes(id)?'circuit':'plates'
    const url = 'renders/'+folder+'/'+id+'.png'
    await page.waitForFunction(src=>{
      const image = document.querySelector('#photo')
      return document.querySelector('#viewer').open && image.getAttribute('src')===src &&
        image.complete && image.naturalWidth>0 && document.querySelector('#pictureStatus').hidden
    },url)
    const state = await page.evaluate(()=>{
      const image = document.querySelector('#photo'), save = document.querySelector('#save')
      const bounds=image.getBoundingClientRect(), frame=document.querySelector('#loupe').getBoundingClientRect()
      const controls = [...document.querySelectorAll('#viewer button,#viewer a')]
      return {
        size:[image.naturalWidth,image.naturalHeight],
        inset:[bounds.left-frame.left,bounds.top-frame.top,frame.right-bounds.right,frame.bottom-bounds.bottom],
        open:document.querySelector('#original').getAttribute('href'),
        live:document.querySelector('#modelAngle').getAttribute('href'),
        note:document.querySelector('#plateNote').textContent,
        overlaps:document.querySelector('#loupe').getBoundingClientRect().bottom >
          document.querySelector('#plateNote').getBoundingClientRect().top + .5,
        save:save.getAttribute('href'),name:save.download,
        serial:document.querySelector('#serial').textContent,
        spill:controls.some(el=>{
          const rect = el.getBoundingClientRect()
          return rect.left < -1 || rect.right > innerWidth+1 || rect.bottom > innerHeight+1
        })
      }
    })
    assert.deepEqual(state.size,record.png[id])
    assert.equal(state.open,url)
    const camera = angles[id] || id
    assert.equal(state.live,'index.html#3d/'+camera)
    assert(machine.has(camera))
    record.cameras[id] = camera
    assert(state.note.length>=23 && !state.overlaps,id+' 说明排版')
    record.notes[id] = state.note.length
    assert.equal(state.save,url)
    assert.equal(state.name,'MCL40-'+id+'.png')
    assert.equal(state.spill,false)
    record.opened.push(id)
    return state
  }
  await tap('.print[data-id="Apex"]')
  await checkPhoto('Apex')
  await tap('#captionToggle')
  assert(await page.locator('#plateNote').isHidden())
  if(touch)await tap('#captionToggle')
  else await page.keyboard.press('i')
  assert(await page.locator('#plateNote').isVisible())
  await tap('#zoomRatio')
  assert.equal(await page.locator('#zoomRatio').textContent(),'100%')
  assert(Math.abs((await page.locator('#photo').boundingBox()).width-record.png.Apex[0])<1)
  await tap('#zoomFit')
  await tap('#plus')
  assert(await page.locator('#loupe').evaluate(el=>el.classList.contains('zoomed')))
  await tap('#minus')
  assert(!await page.locator('#loupe').evaluate(el=>el.classList.contains('zoomed')))
  const stage = await page.locator('#loupe').boundingBox()
  if (touch) {
    await touchGestures(page, stage, checkPhoto)
    await tap('#zoomFit')
    await tap('#forward')
    await checkPhoto('Afterglow')
    await tap('#backward')
    await checkPhoto('Apex')
    await tap('#dismiss')
  } else {
    const x = stage.x+stage.width/2, y = stage.y+stage.height/2
    await page.mouse.move(x,y)
    await page.mouse.wheel(0,-320)
    await page.waitForFunction(()=>document.querySelector('#loupe').classList.contains('zoomed'))
    const before = await page.locator('#photo').boundingBox()
    await page.mouse.down()
    await page.mouse.move(x+70,y,{steps:6})
    await page.mouse.up()
    assert(Math.abs((await page.locator('#photo').boundingBox()).x-before.x)>30)
    await page.keyboard.press('0')
    await page.keyboard.press('ArrowRight')
    await checkPhoto('Afterglow')
    await page.keyboard.press('ArrowLeft')
    await checkPhoto('Apex')
    await page.keyboard.press('End')
    await checkPhoto('Exhaust')
    await page.keyboard.press('Home')
    await checkPhoto('Apex')
    await page.keyboard.press('Escape')
  }
  await page.locator('#viewer').waitFor({state:'hidden'})
  await checkFilter(2,groups['棚拍'])
  await tap('.print[data-id="Vertical"]')
  assert.match((await checkPhoto('Vertical')).serial,/\/ 07$/)
  const fit = await page.locator('#photo').boundingBox()
  const verticalStage=await page.locator('#loupe').boundingBox()
  // 图注换行会改变每张照片的可用空间，必须测本张照片的视窗。
  assert(fit.height>fit.width && fit.height<=verticalStage.height+1 && fit.width<=verticalStage.width+1)
  record.vertical={landscapeHeight:stage.height,portraitHeight:verticalStage.height,displayed:[fit.width,fit.height]}
  await tap('#dismiss')
  await checkFilter(1,groups['赛道'])
  await tap('.print[data-id="Apex"]')
  await tap('#backward')
  assert.equal((await checkPhoto('Afterglow')).serial,'02 / 02')
  await tap('#dismiss')
  await checkFilter(0,ordered)
  // 逐一打开正式 PNG，核实 30 张原图均可解码，标题、下载和 3D 深链随图片同步。
  const items = await page.locator('#gallery button.print').evaluateAll(nodes=>nodes.map(o=>o.dataset.id))
  assert.deepEqual([...items].sort(),ordered)
  await tap('.print[data-id="'+items[0]+'"]')
  record.insets={}
  for(const [index, id] of items.entries()){
    if(index>0)await tap('#forward')
    const shot=await checkPhoto(id)
    record.insets[id]=shot.inset
    assert(shot.inset.every(n=>n>=-.75) && Math.min(...shot.inset)<=.75,JSON.stringify({id,inset:shot.inset}))
  }
  assert.equal(Object.keys(record.notes).length,30)
  assert.equal(Object.keys(record.cameras).length,30)
  await tap('#dismiss')
  await tap('#filmLink')
  await page.waitForFunction(()=>location.hash==='#top' && scrollY<=1)
}

async function run(device) {
  const touch = device.name==='mobile'
  const viewport = {width:device.width,height:device.height}
  const result = {author:'Codex',started:new Date().toISOString(),device:device.name,viewport,
    url:target,views:[],opened:[],errors:[],external:[],warnings:[],ok:false}
  let browser
  try {
    browser = await chromium.launch({headless:true,executablePath:device.browser,
      args:['--disable-background-networking','--disable-component-update','--disable-extensions',
        '--disable-gpu','--renderer-process-limit=1']})
    result.browser = [device.browser,browser.version()]
    const context = await browser.newContext({
      viewport,locale:'zh-CN',offline:true,isMobile:touch,hasTouch:touch,
      acceptDownloads:false,reducedMotion:'reduce'
    })
    const page = await context.newPage()
    page.setDefaultTimeout(15000)
    page.on('pageerror',error=>result.errors.push(String(error)))
    page.on('console',message=>{
      if (message.type()==='error') result.errors.push(message.text())
      if (message.type()==='warning') result.warnings.push(message.text())
    })
    page.on('request',req=>{ if (/^https?:/.test(req.url())) result.external.push(req.url()) })
    page.on('requestfailed',req=>{
      const reason = req.failure()?.errorText
      if (reason!=='net::ERR_ABORTED') result.errors.push(req.url()+' '+reason)
    })
    const tap = selector=>touch?page.locator(selector).tap():page.locator(selector).click()
    await page.goto(target,{waitUntil:'domcontentloaded'})
    await layout(page,device,result)
    await shortPlayback(page,tap,device,result,false)
    await shortPlayback(page,tap,device,result,true)
    await playback(page,tap,touch,result,device)
    await gallery(page,tap,touch,result)
    assert.deepEqual(result.errors,[])
    assert.deepEqual(result.external,[])
    result.ok = true
    console.log(device.name,'通过',result.views.length,'个画幅',result.movie.played.length+result.track.played.length+result.instruments.played.length,'个片段',
      Object.keys(result.thumbs).length,'幅静帧',result.opened.length,'次原图切换')
  } catch (error) {
    result.failure = error.stack
    throw error
  } finally {
    if (browser) await browser.close()
    result.ended = new Date().toISOString()
    fs.writeFileSync(path.join(output,device.name+'.json'),JSON.stringify(result,null,2)+'\n')
  }
}

async function main() {
  const filters = process.argv.slice(2)
  const selected = devices.filter(d=>!filters.length || filters.includes('--'+d.name))
  assert(selected.length,'可选参数为 --desktop 或 --mobile')
  for (const device of selected) await run(device)
}
main().catch(error=>{ console.error(error); process.exitCode = 1 })
