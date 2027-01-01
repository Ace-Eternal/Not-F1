/* 2026-12-26 · Codex。复用 R26/source/browser.cjs 的 file:// 断网流程。 */
const path=require('node:path')
const fs=require('node:fs')
const {execFile}=require('node:child_process')
const {promisify}=require('node:util')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {createHash}=require('node:crypto')
const project=path.resolve(__dirname,'..')
const draft=process.argv.includes('--draft')
const quick=process.argv.includes('--quick')
const small=process.argv.includes('--mobile')
const root=draft?path.join(project,'work/web-draft'):project
const out=path.join(root,'checks',small?'web-mobile':'web')
const scratch=path.join(root,'work/web-temp')
for(const dir of [out,scratch])fs.mkdirSync(dir,{recursive:true})
process.env.TEMP=process.env.TMP=process.env.TMPDIR=scratch
const {chromium}=require('playwright')
const file=pathToFileURL(path.join(root,'index.html')).href+'?verify=1'
const read=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'))
const build=read('preview/build.json')
const axes=read('checks/axes.json')
const cameras=read('checks/cameras.json')
const hash=f=>createHash('sha256').update(fs.readFileSync(path.join(root,f))).digest('hex')
const binaryPaths=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']
const options={
  executablePath:process.env.CHROMIUM || binaryPaths.find(p=>fs.existsSync(p)),
  headless:true,args:['--disable-background-networking','--disable-component-update','--allow-pre-commit-input',
    ...(process.argv.includes('--software')?['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader']:
      process.platform==='win32'?['--enable-gpu','--use-gl=angle','--use-angle=d3d11']:[])]
}
const viewport=small?{width:393,height:852}:{width:1440,height:900}
const summary={date:new Date().toISOString(),author:'Codex',offline:true,draft,quick,viewport,
  index_sha256:hash('index.html'),source_sha256:hash('MCL40.glb'),warnings:[],errors:[]}
const near=(a,b,e=1e-5)=>assert.ok(Math.abs(a-b)<e,Math.abs(a-b)+' ≥ '+e+' ('+a+', '+b+')')
const elapsed=t=>Math.round(performance.now()-t)

// 只读取这次 Playwright 浏览器自身的进程树。GPU 进程还承载页面合成和浏览器基础开销。
async function processMemory(browser) {
  if(process.platform!=='win32')return null
  const cd=await browser.newBrowserCDPSession()
  try{
    const {processInfo}=await cd.send('SystemInfo.getProcessInfo')
    const code=[
      "$ErrorActionPreference='Stop'",
      "$picked=[int[]]($env:MCL40_BROWSER_PIDS -split ',')",
      "$apps=Get-Process -Id $picked -ErrorAction SilentlyContinue",
      "$gpu=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory | Where-Object { $_.Name -match '^pid_(\\d+)_' -and $picked -contains [int]$Matches[1] }",
      "[pscustomobject]@{processes=$apps.Count;privateBytes=($apps | Measure-Object -Property PrivateMemorySize64 -Sum).Sum;dedicatedBytes=($gpu | Measure-Object -Property DedicatedUsage -Sum).Sum;sharedBytes=($gpu | Measure-Object -Property SharedUsage -Sum).Sum} | ConvertTo-Json -Compress"
    ].join('\n')
    const env={...process.env,MCL40_BROWSER_PIDS:processInfo.map(p=>p.id).join(',')}
    const {stdout}=await promisify(execFile)('powershell.exe',['-NoProfile','-NonInteractive','-Command',code],
      {env,windowsHide:true,timeout:45000})
    return JSON.parse(stdout.trim())
  }catch(error){
    return {unavailable:String(error).slice(0,240)}
  }finally{
    await cd.detach()
  }
}

async function verify() {
  assert.equal(summary.index_sha256,build.index_sha256)
  assert.equal(summary.source_sha256,build.source_sha256)
  assert.equal(hash('preview/model.js'),build.script_sha256)
  assert.equal(hash('preview/live.min.js'),build.engine_sha256)
  const browser=await chromium.launch(options)
  summary.browser=browser.version()
  summary.application=path.basename(options.executablePath||'chromium')
  try{
    const page=await browser.newPage({viewport,deviceScaleFactor:1,reducedMotion:'no-preference',offline:true,hasTouch:small,isMobile:small})
    page.setDefaultTimeout(90000)
    const cdp=await page.context().newCDPSession(page)
    const sampleHeap=()=>cdp.send('Runtime.getHeapUsage')
    summary.memory={}
    const errors=summary.errors,loads=[]
    page.on('request',r=>{
      if(/^https?:/.test(r.url()))errors.push('Network '+r.url())
      if(r.url().startsWith('file:'))loads.push(r.url().split('/').at(-1))
    })
    page.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errors.push('Failed '+r.url())})
    page.on('pageerror',e=>{console.error('Page',e);errors.push(String(e))})
    page.on('console',e=>{
      const text=e.text()
      if(e.type()==='error' || /GL_INVALID|INVALID_VALUE|INVALID_OPERATION|CONTEXT_LOST|shader error/i.test(text)){
        console.error(text.slice(0,1000));errors.push(text.slice(0,2200))
      }else if(e.type()==='warning')summary.warnings.push(text.slice(0,520))
    })
    const inspect=()=>page.evaluate(()=>window.inspection.inspect())
    summary.clipping=[]
    const checkBoundary=async(name,group='')=>{
      const result=await page.evaluate(key=>window.inspection.boundary(key),group)
      summary.clipping.push({name,...result})
      assert.ok(result.count>0 && result.clipped===0,name+' '+JSON.stringify(result))
    }
    const report=()=>page.evaluate(()=>window.inspection.report())
    const present=()=>page.evaluate(()=>window.inspection.present())
    const act=selector=>small?page.locator(selector).tap():page.locator(selector).click()
    const choose=async key=>{
      await page.evaluate(id=>document.querySelector('#rail [data-view="'+id+'"]').click(),key)
      if((await report()).live)await present()
      else await page.locator('#photo').evaluate(img=>img.decode())
    }
    const adjust=async sliders=>{
      await page.evaluate(settings=>{
        for(const [id,value] of Object.entries(settings)){
          const input=document.getElementById(id)
          input.value=value
          input.dispatchEvent(new Event('input',{bubbles:true}))
        }
      },sliders)
      await present()
    }
    const measure=async()=>{
      const stats=await page.evaluate(()=>{
        const onScreen=s=>[...document.querySelectorAll(s)].filter(o=>o.offsetWidth && o.offsetHeight)
        const clips=onScreen('header button,header a,#overlay button,#overlay a,#discTools button,#prev,#next,#all,#panel button')
          .filter(o=>{const b=o.getBoundingClientRect();return b.left<-.5 || b.right>innerWidth+.5}).map(o=>o.id)
        const parts=onScreen('#brand,.modes,.utility,.caption,#zoomBar,#rigBar,#discTools')
        const railClips=onScreen('#rail button')
          .filter(b=>b.scrollWidth>b.clientWidth+1 || b.scrollHeight>b.clientHeight+1).map(b=>b.dataset.view)
        const overlap=[]
        for(const [i,el] of parts.entries())for(const second of parts.slice(i+1)){
          const a=el.getBoundingClientRect(),b=second.getBoundingClientRect()
          if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)overlap.push([el.className,second.className])
        }
        return {width:innerWidth,height:innerHeight,doc:document.documentElement.scrollWidth,clips,overlap,railClips,
          stage:[document.getElementById('scene').clientWidth,document.getElementById('scene').clientHeight]}
      })
      assert.equal(stats.width,stats.doc)
      assert.deepEqual(stats.clips,[])
      assert.deepEqual(stats.overlap,[])
      assert.deepEqual(stats.railClips,[])
      return stats
    }
    const start=performance.now()
    await page.goto(file,{waitUntil:'load'})
    assert.equal(await page.locator('#film').getAttribute('href'),'film.html')
    assert.equal(await page.locator('#film').getAttribute('title'),'主片、赛道、仪表、技术短片与 30 张摄影')
    assert.equal(await page.locator('#compare').getAttribute('href'),'comparison.html')
    await page.locator('#photo').evaluate(async image=>{
      await image.decode()
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
    })
    summary.galleryMS=elapsed(start)
    summary.memory.gallery=await sampleHeap()
    summary.lazy=loads.filter(s=>s.startsWith('model.js')||s.startsWith('live.min.js')).length===0
    assert.ok(summary.lazy)
    console.log('Offline gallery',summary.galleryMS+'ms,',build.photos.length,'cameras')
    summary.geometry=[await measure()]
    const photos=build.photos,models=build.views
    assert.equal(photos.length,7)
    assert.equal(await page.locator('#rail button').count(),7)
    assert.equal((await report()).shot,'Side')
    const available=id=>models.some(item=>item.id===id)
    if(!quick){
      const sizes=await page.evaluate(async()=>{
        const out=[]
        for(const b of document.querySelectorAll('#rail button')){
          b.click()
          const img=document.getElementById('photo')
          await img.decode()
          out.push([b.dataset.view,img.naturalWidth,img.naturalHeight])
        }
        await Promise.all(Array.from(document.querySelectorAll('#grid img,#rail img'),el=>el.decode()))
        return out
      })
      assert.deepEqual(sizes,build.photos.map(i=>[i.id,...i.size]))
      await choose('Side')
      const initialWidth=await page.locator('#photo').evaluate(el=>el.offsetWidth)
      await act('#picture')
      assert.ok((await report()).zoom>2)
      const zoomWidth=await page.locator('#photo').evaluate(el=>el.offsetWidth)
      assert.ok(zoomWidth>2*initialWidth)
      summary.zoomCanvas=[initialWidth,zoomWidth]
      await page.keyboard.press('r')
      near((await report()).zoom,1)
      await page.keyboard.press('=')
      near((await report()).zoom,1.16)
      await page.keyboard.press('-')
      near((await report()).zoom,1)
      await page.keyboard.press('End')
      assert.equal((await report()).shot,photos.at(-1).id)
      await page.keyboard.press('Home')
      assert.equal((await report()).shot,photos[0].id)
      if(small){
        const bounds=await page.locator('#picture').boundingBox()
        const x=Math.round(bounds.x+bounds.width/2),y=Math.round(bounds.y+bounds.height/2)
        const cdp=await page.context().newCDPSession(page)
        const touch=(type,positions)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:positions.map((x,id)=>({x,y,id}))})
        await touch('touchStart',[x-39,x+39])
        for(let i=1;i<=6;i++)await touch('touchMove',[x-39-i*9,x+39+i*13])
        await touch('touchEnd',[])
        await cdp.detach()
        summary.pinch=(await report()).zoom
        assert.ok(summary.pinch>2.3 && summary.pinch<3.1)
        await act('#zoom')
        near((await report()).zoom,1)
      }
      await act('#all')
      await act('#groups button:nth-child(3)')
      const cabin=photos.filter(p=>p.section==='驾驶舱')
      assert.deepEqual(await page.locator('#grid button:visible').evaluateAll(btn=>btn.map(b=>b.dataset.view)),cabin.map(p=>p.id))
      await page.locator('#grid [data-view="Driver"]').focus()
      await page.keyboard.press('ArrowRight')
      await page.keyboard.press('Enter')
      assert.equal((await report()).shot,'WheelFront')
      await page.locator('#help').click()
      await page.keyboard.press('Escape')
      await page.keyboard.press('h')
      assert.equal(await page.locator('header').isVisible(),false)
      await page.keyboard.press('Escape')
      assert.equal(await page.locator('header').isVisible(),true)
      await choose('Side')
      for(const [width,height] of (small?[[320,680],[390,844],[651,720],[844,390]]:[[1024,768],[1081,760],[1920,1080]])){
        await page.setViewportSize({width,height})
        await page.waitForTimeout(120)
        summary.geometry.push(await measure())
      }
      await page.setViewportSize(viewport)
    }
    if(!quick && !small){
      summary.intent=await page.evaluate(()=>{
        const click=id=>document.getElementById(id).click()
        click('live')
        const started=window.inspection.report()
        click('gallery')
        click('next')
        const cancelled=window.inspection.report()
        click('prev')
        click('live')
        const resumed=window.inspection.report()
        return {started:started.loading && started.requested,retained:!cancelled.live && !cancelled.requested,
          navigated:cancelled.shot!==started.shot,resumed:resumed.loading && resumed.requested && resumed.shot==='Side'}
      })
      assert.ok(Object.values(summary.intent).every(Boolean))
    }else await act('#live')
    await page.waitForFunction(()=>{
      const s=window.inspection.report()
      return !s.loading && (!s.live || s.loadMS>0)
    },null,{timeout:120000})
    const loaded=await report()
    assert.ok(loaded.live,JSON.stringify(errors))
    assert.equal(loaded.shot,'Hero')
    assert.equal(await page.locator('#rail button').count(),models.length)
    assert.equal(await page.locator('#rail img,#grid img').count(),0)
    summary.loadMS=Math.round(loaded.loadMS)
    summary.model=loaded.stats
    summary.memory.firstFrame=await sampleHeap()
    assert.ok(!loaded.stats.contextLost)
    assert.ok(loaded.stats.reflectedFloors>=1)
    assert.ok(loaded.stats.meshes<loaded.stats.sourceMeshes)
    const integrity=read('checks/web/integrity.json')
    assert.equal(integrity.pass,true)
    assert.equal(integrity.source_sha256,build.source_sha256)
    assert.equal(loaded.stats.triangles,integrity.model.triangles)
    for(const name of ['Papaya','Anthracite','Navy','Teal']){
      const paint=loaded.stats.paint.find(m=>m.name==='MCL40 • '+name)
      assert.ok(paint?.normalMap && paint.roughnessMap && paint.coat>0 && paint.specular>0,name)
    }
    console.log('Offline 3D',summary.loadMS+'ms',loaded.stats)
    const checkFrame=({camera},name)=>{
      assert.ok(camera.bounds.every(v=>v>0 && v<.96),name+': '+camera.bounds)
    }
    checkFrame(await inspect(),'Hero')
    if(!quick){
      const stage=await page.locator('#stage').boundingBox()
      const x=stage.x+stage.width/2,y=stage.y+stage.height/2
      const initial=(await inspect()).camera
      if(small){
        const cdp=await page.context().newCDPSession(page)
        const touch=(type,points)=>cdp.send('Input.dispatchTouchEvent',{type,
          touchPoints:points.map(([x,y],id)=>({x,y,id}))})
        await touch('touchStart',[[x,y]])
        for(let i=1;i<=6;i++)await touch('touchMove',[[x+12*i,y+4*i]])
        await touch('touchEnd',[])
        await cdp.detach()
      }else{
        await page.mouse.move(x,y)
        await page.mouse.down()
        await page.mouse.move(x+124,y+56,{steps:6})
        await page.mouse.up()
        await page.mouse.wheel(0,-172)
      }
      await present()
      const moved=(await inspect()).camera
      const distance=Math.hypot(...initial.eye.map((v,i)=>v-moved.eye[i]))
      assert.ok(distance>.05)
      await act('#reset')
      await present()
      const center=(await inspect()).camera
      initial.eye.forEach((v,i)=>near(v,center.eye[i]))
      summary.orbit={input:small?'touch':'mouse',distance,restored:true}
      await page.keyboard.press('=')
      const zoomed=(await inspect()).camera
      assert.ok(Math.hypot(...center.eye.map((v,i)=>v-zoomed.eye[i]))>.05)
      await page.keyboard.press('r')
      await present()
      await act('#all')
      await act('#groups button:last-child')
      const machinery=models.filter(p=>p.section==='机械')
      assert.deepEqual(await page.locator('#grid button:visible').evaluateAll(btn=>btn.map(b=>b.dataset.view)),machinery.map(p=>p.id))
      await page.keyboard.press('Escape')
      await choose('Airbox')
      await page.keyboard.press('v')
      assert.equal((await report()).shot,'Side')
      assert.equal(await page.locator('#rail button').count(),7)
      await page.keyboard.press('7')
      assert.equal((await report()).shot,'WheelBack')
      await page.keyboard.press('v')
      await present()
      assert.equal((await report()).shot,'Airbox')
      await choose('RearWing')
      await page.keyboard.press('v')
      assert.equal((await report()).shot,'WheelBack')
      await page.keyboard.press('v')
      await present()
      assert.equal((await report()).shot,'RearWing')
      const enterHash=async(id,shot,live)=>{
        await page.evaluate(id=>{location.hash=id},id)
        await page.waitForFunction(({shot,live})=>{
          const state=window.inspection.report()
          return state.shot===shot && state.live===live && !state.loading
        },{shot,live})
        if(live)await present()
        else await page.locator('#photo').evaluate(img=>img.decode())
      }
      await enterHash('FrontWing','Side',false)
      await enterHash('3d/FrontWing','FrontWing',true)
      await enterHash('WheelBack','WheelBack',false)
      await enterHash('3d/RearWing','RearWing',true)
      summary.detailLinks=[]
      for(const id of ['ClubProof','HaloProof','Shield','Rotor','RearBrake']){
        await enterHash('3d/'+id,id,true)
        assert.ok(page.url().endsWith('#3d/'+id))
        summary.detailLinks.push(id)
      }
      summary.directLinks=true
      summary.savedSelection={photos:['Side','WheelBack'],views:['Airbox','RearWing']}
      await page.keyboard.press('2')
      await page.keyboard.press('ArrowRight')
      assert.equal((await report()).shot,models[models.findIndex(m=>m.id==='Driver')+1].id)
      await page.keyboard.press('ArrowLeft')
      assert.equal((await report()).shot,'Driver')
      await page.keyboard.press('1')
      await present()
      assert.equal((await report()).shot,'Hero')
      assert.equal(loads.filter(s=>s.startsWith('model.js')).length,1)
      summary.rapid=await page.evaluate(async()=>{
        const api=window.inspection,start=performance.now(),before=api.report().stats.frames
        let changes=0
        for(let i=0;i<2;i++)for(const key of ['2','3','4','5','6','7','8','1']){
          const prev=api.report().shot
          document.body.dispatchEvent(new KeyboardEvent('keydown',{bubbles:true,key}))
          if(api.report().shot!==prev)changes++
        }
        await api.present()
        const final=api.report()
        return {changes,ms:Math.round(performance.now()-start),frames:final.stats.frames-before,
          shot:final.shot,service:final.state.service,error:api.inspect().glError}
      })
      assert.equal(summary.rapid.shot,'Hero')
      near(summary.rapid.service,0)
      assert.equal(summary.rapid.error,0)
    }
    const shotSet=quick?['ClubProof','HaloProof','Brake','Shield','Rotor','RearBrake','WheelFront','WheelBack','WheelFace','Driver','Tcam','Airbox','Pitot','Rake','Underfloor','Service','PowerUnit','Cooling','UpperCooler','Headers'].filter(available):models.map(p=>p.id)
    summary.shots=[]
    summary.parts={}
    assert.equal(integrity.interactiveViews,55)
    assert.equal(models.length,55)
    const illumination=integrity.powertrain
    summary.prints={}
    summary.brake={}
    summary.rearBrake={}
    const brakeCounts=(key,check,rear=key==='RearBrake')=>{
      const ref=rear?integrity.rearBrake:integrity.brake
      const data=check.brake
      assert.equal(data.station,rear?'RL':'FL')
      assert.deepEqual(data.counts,ref.visible[key],key)
      assert.equal(data.galleries,ref.galleries)
      assert.equal(data.counts.carrier,0)
      if(rear){
        for(const field of ['pinBank','pins'])assert.equal(data[field],ref[field])
        for(const field of ['ventCloth','windows'])assert.equal(data[field],key==='uncovered'?0:ref[field])
      }else if(key==='Shield'){
        for(const field of Object.keys(ref.duct))assert.deepEqual(data.duct[field],ref.duct[field])
        assert.ok(data.duct.base && data.duct.normal && data.duct.roughness)
      }else assert.equal(data.duct,null)
      return data
    }
    const luminance=async key=>{
      const value=await page.evaluate(()=>window.inspection.luminance())
      assert.equal(value.glError,0)
      assert.ok(value.pixels>1000 && value.p90>15 && value.p90-value.p10>6,
        key+' 中央亮度及反差 '+JSON.stringify(value))
      return value
    }
    assert.deepEqual(illumination.service,build.service_vertices)
    for(const key of shotSet){
      await choose(key)
      const state=await inspect()
      assert.equal(state.glError,0)
      assert.ok(state.visible.length>0)
      if(['Hero','Airbox','PowerUnit','Cooling','UpperCooler','Headers'].includes(key)){
        const present=state.visible.some(n=>/^Cell[ _]•[ _]lower[ _]airbox[ _]stay/.test(n))
        assert.equal(present,key==='Hero'||key==='Airbox','进气口下侧支撑片 '+key)
        summary.inletSupport ??= {}
        summary.inletSupport[key]=present
      }
      assert.equal((await report()).shot,key)
      if(['ClubProof','HaloProof'].includes(key)){
        const ink=integrity.prints[key]
        const actual=await page.evaluate(mark=>window.inspection.boundary('',mark),ink)
        assert.equal(actual.material,ink.material)
        assert.equal(actual.count,ink.projection.desktop.count)
        assert.equal(actual.clipped,0)
        assert.ok(actual.min[0]>-.94 && actual.max[0]<.94 && actual.min[1]>-.84 && actual.max[1]<.84)
        assert.ok(actual.max[0]-actual.min[0]>.25)
        summary.prints[key]={...actual,luminance:await luminance(key)}
      }
      if(['Brake','Shield','Rotor','RearBrake'].includes(key)){
        const rear=key==='RearBrake',assembly=key==='Shield' || rear
        const record=brakeCounts(key,state)
        const data=rear?summary.rearBrake:summary.brake
        data[key]={...record,luminance:await luminance(key)}
        assert.equal(await page.locator('#discTools').isVisible(),key!=='Brake')
        assert.equal(await page.locator('#discCover').isVisible(),assembly)
        assert.equal(await page.locator('#discAxle').isVisible(),assembly)
        assert.equal(await page.locator('#discSwitch').isVisible(),key==='Shield' || key==='Rotor')
      }
      if(key==='Shield' || key==='RearBrake'){
        const rear=key==='RearBrake'
        const data=rear?summary.rearBrake:summary.brake
        const expected=rear?integrity.rearBrake:integrity.brake
        assert.equal(state.camera.lift,rear?4:3)
        state.camera.eye.forEach((v,i)=>near(v,cameras[key].eye[i]))
        await checkBoundary(key)
        summary.geometry.push(await measure())
        const anchor=state.brake.anchors
        await adjust({roll:73})
        const rolled=brakeCounts(key,await inspect()).anchors
        const distances={}
        for(const name of Object.keys(expected.travel73deg)){
          distances[name]=Math.hypot(...rolled[name].map((v,i)=>v-anchor[name][i]))
          near(distances[name],expected.travel73deg[name])
        }
        data.travel73deg=distances
        await act('#discCover')
        await present()
        data.uncovered=brakeCounts('uncovered',await inspect(),rear)
        assert.equal(data.uncovered.anchors.shield,undefined)
        await act('#discCover')
        await present()
        brakeCounts(key,await inspect())
        await act('#demo')
        await page.waitForFunction(()=>Math.abs(window.inspection.report().state.roll-73)>2)
        await act('#demo')
        await present()
        const slow=brakeCounts(key,await inspect())
        assert.ok(!((await report()).playing))
        assert.deepEqual(slow.anchors.shield,rolled.shield)
        assert.deepEqual(slow.anchors.caliper,rolled.caliper)
        const fixed=rear?'pins':'duct'
        assert.deepEqual(slow.anchors[fixed],rolled[fixed])
        assert.notDeepEqual(slow.anchors.rotor,rolled.rotor)
        data.slowRoll=(await report()).state.roll
        await adjust({roll:0})
        const button=rear?'#discAxle':'#discSwitch'
        const next=rear?'Shield':'Rotor'
        await act(button)
        await present()
        assert.equal((await report()).shot,next)
        brakeCounts(next,await inspect())
        await act(button)
        await present()
        assert.equal((await report()).shot,key)
        brakeCounts(key,await inspect())
      }
      if(['WheelFront','WheelBack','WheelFace'].includes(key)){
        assert.ok(state.visible.length<loaded.stats.meshes)
        assert.equal(state.nodes.LCD.parent,'Rack')
        checkFrame(state,key)
      }
      if(['PowerUnit','Cooling','UpperCooler','Headers'].includes(key)){
        assert.ok(await page.locator('#parts').isVisible())
        const {power,left,right,monocoque,airbox,other}=state.parts
        assert.ok(power>0 && monocoque>0 && airbox===0 && other===0,JSON.stringify(state.parts))
        if(key==='Headers')assert.equal(left+right,0)
        else assert.ok(left>0 && right>0)
        const profile=key==='Headers'?2:1
        const target=profile===2?'_MCLHEADERS':'_MCLBENCH'
        const {count,total,wrong}=state.parts.light
        assert.equal(state.parts.light.profile,profile)
        assert.equal(count,illumination.service[target])
        assert.equal(total,profile===2?illumination.profiles.headers:illumination.profiles.bench)
        assert.equal(wrong,0)
        const targetGroup={PowerUnit:'Powertrain',Cooling:'CoolerL',UpperCooler:'CoolerCentre',Headers:'ManifoldL'}[key]
        const framing=await page.evaluate(group=>window.inspection.boundary(group),targetGroup)
        assert.ok(framing.count>0 && framing.clipped===0,JSON.stringify(framing))
        summary.parts[key]={...state.parts,framing}
      }else assert.ok(!await page.locator('#parts').isVisible())
      if(key==='Underfloor'){
        assert.ok(state.camera.orthographic && !state.camera.floor && state.camera.lift===1)
        near(state.camera.direction[1],1)
        near(state.camera.up[0],-1)
        assert.ok(state.nodes.KingFL.screen[0]<state.nodes.KingRL.screen[0])
      }else if(models.find(m=>m.id===key).disc){
        // 后轮独立使用第 4 组灯光，和上方的轮端专项检查保持一致。
        assert.equal(state.camera.lift,key==='RearBrake'?4:3)
        near(state.camera.floorY,0)
      }else if(models.find(m=>m.id===key).power){
        assert.equal(state.camera.lift,2)
        near(state.camera.floorY,.137)
      }else{
        assert.equal(state.camera.lift,0)
        near(state.camera.floorY,0)
      }
      if(key==='Service'){
        near((await report()).state.service,.78)
        for(const tag of ['FL','FR','RL','RR'])near(Math.abs(state.nodes['Carrier'+tag].position[0]),axes.service*.78)
      }
      if(key==='Driver'){
        assert.ok(state.mirrors.length===2 && (small || state.mirrors.every(m=>m.active)))
        assert.ok(state.nodes.LCD.screen.slice(0,2).every(x=>Math.abs(x)<1))
        state.camera.eye.forEach((v,i)=>near(v,axes.eye[i]))
        await checkBoundary('Driver','Rack')
        if(!small){
          await checkBoundary('Driver','MirrorL')
          await checkBoundary('Driver','MirrorR')
        }
      }
      if(['Hero','Front','Rear','Side','Right','Top','Tail','WheelFront','WheelBack','WheelFace','Underfloor','Service'].includes(key))await checkBoundary(key)
      if(key==='Pedals'){
        await checkBoundary(key,'PedalL')
        await checkBoundary(key,'PedalR')
      }
      summary.shots.push({id:key,visible:state.visible.length,camera:state.camera})
    }
    await choose('Hero')
    near((await report()).state.service,0)
    if(available('PowerUnit')){
      const {light}= (await inspect()).parts
      assert.equal(light.wrong,0)
      assert.equal(light.profile,0)
      assert.equal(light.total,illumination.profiles.normal)
      summary.parts.restored=light
    }
    summary.memory.allViews=await sampleHeap()
    await choose('Driver')
    summary.mirrors=[]
    for(const [kbd,side] of [['q','L'],['e','R']]){
      if(small)await act('#look'+side)
      else await page.keyboard.press(kbd)
      await present()
      const detail=await page.evaluate(()=>window.inspection.mirror())
      assert.equal(detail.side,side)
      assert.ok(detail.leftPatchPx>5 && detail.rightPatchPx>5 && detail.leftX<detail.rightX,JSON.stringify(detail))
      assert.ok(detail.baselineBrightness>2)
      assert.ok(detail.wheelPixels>30,'镜中后轮未跟随外移 '+side)
      summary.mirrors.push(detail)
      console.log('Mirror',side,'physical L/R centroids',detail.leftX.toFixed(1),detail.rightX.toFixed(1))
    }
    await page.locator('#ahead').click()
    await choose('WheelFront')
    await act('#tune')
    await act('#display')
    summary.geometry.push(await measure())
    if(small && !quick){
      for(const size of [{width:844,height:390},{width:320,height:680}]){
        await page.setViewportSize(size)
        await present()
        summary.geometry.push(await measure())
      }
      await page.setViewportSize(viewport)
      await present()
    }
    await page.locator('#zero').click()
    await present()
    const idle=await inspect()
    assert.equal(idle.dash.count,0)
    assert.equal(idle.dash.illuminated,0)
    assert.equal(idle.dash.flagLights,0)
    assert.equal(idle.dash.gear,0)
    const readLCD=()=>page.evaluate(()=>window.inspection.lcd())
    const lcdIdle=await readLCD()
    await adjust({speed:350,energy:41,power:310,aero:100})
    const active=await inspect()
    assert.equal(active.dash.gear,8)
    assert.equal(active.dash.mode,'STR')
    assert.equal(active.dash.count,15)
    assert.equal(active.dash.illuminated,15)
    assert.equal(active.dash.power,310)
    assert.equal(active.dash.charge,41)
    const lcdLive=await readLCD()
    assert.notEqual(lcdIdle,lcdLive)
    if(!quick){
      await act('#flags')
      await present()
      assert.equal((await inspect()).dash.flagLights,6)
      await act('#flags')
      assert.equal((await inspect()).dash.flagLights,0)
      summary.checkedLED=[]
      for(let n=0;n<=15;n++){
        const rpm=9100+200*n
        await adjust({rpm})
        const {dash}=await inspect()
        assert.equal(dash.illuminated,n)
        assert.equal(dash.rpm,rpm)
        summary.checkedLED.push([rpm,dash.illuminated])
      }
    }
    await adjust({speed:165,energy:82,power:-270,aero:0})
    const regen=await inspect()
    assert.equal(regen.dash.power,-270)
    assert.equal(regen.dash.charge,82)
    const lcdRegen=await readLCD()
    assert.notEqual(lcdLive,lcdRegen)
    summary.lcdSamples=[lcdIdle,lcdLive,lcdRegen]
    summary.telemetry={idle:idle.dash,deploy:active.dash,regen:regen.dash}
    await page.locator('#mechanics').click()
    await page.locator('#zero').click()
    await choose('Hero')
    summary.geometry.push(await measure())
    const rest=(await inspect()).nodes
    summary.controls=[]
    for(const sign of [-1,1]){
      const steer=18*sign
      await adjust({steer,roll:127*sign,aero:sign>0?100:0})
      const check=await inspect(),a=steer*Math.PI/180
      near(check.nodes.Rack.rotation[2],-1.4*Math.atan(6.57*a))
      for(const tag of ['FL','FR','RL','RR']){
        const node=check.nodes['King'+tag]
        const turn=tag.startsWith('F')?Math.atan(Math.tan(a)/(1-rest['King'+tag].position[0]*Math.tan(a)/axes.wheelbase)):0
        near(node.rotation[1],-turn)
        near(check.nodes['Spin'+tag].rotation[0],-127*sign*Math.PI/180)
        near(check.nodes['Carrier'+tag].position[0],0)
      }
      for(const [key,hinge] of Object.entries(axes.hinges)){
        const angle=sign>0?hinge.degrees*Math.PI/180:0,q=check.nodes[key].quaternion
        near(q[3],Math.cos(angle/2))
        hinge.axis.forEach((v,i)=>near(v*Math.sin(angle/2),q[i]))
      }
      for(const {dot} of check.links)near(dot,1)
      if(sign<0)for(const {angle} of check.links)near(angle,0,.001)
      for(const {error} of check.rods)near(error,0,.0001)
      checkFrame(check,'Full '+steer)
      summary.controls.push({steer,roll:127*sign,aero:sign>0?1:0,rackZ:check.nodes.Rack.rotation[2],links:check.links,rods:check.rods})
      await checkBoundary('Hero '+steer)
      for(const name of (quick?['WheelFront']:['WheelFront','WheelBack','Driver'])){
        await choose(name)
        const data=await inspect()
        if(name==='Driver'){
          assert.ok(data.nodes.LCD.screen.slice(0,2).every(x=>Math.abs(x)<1))
        }else checkFrame(data,name+' '+steer)
        await checkBoundary(name+' '+steer,'Rack')
      }
      await choose('Hero')
    }
    if(!quick){
      summary.sweep=[]
      for(let i=0;i<=10;i++){
        const steer=Math.round(-18+3.6*i),aero=10*i
        await adjust({steer,aero})
        const check=await inspect()
        for(const [key,hinge] of Object.entries(axes.hinges)){
          const q=check.nodes[key].quaternion,angle=hinge.degrees*Math.PI/180*i/10
          near(q[3],Math.cos(angle/2))
          hinge.axis.forEach((v,j)=>near(v*Math.sin(angle/2),q[j]))
        }
        for(const {dot} of check.links)near(dot,1)
        for(const {error} of check.rods)near(error,0,.0001)
        summary.sweep.push({steer,aero,links:check.links,rods:check.rods})
      }
    }
    await adjust({steer:0,roll:0,aero:0,service:100})
    const exploded=(await inspect()).nodes
    for(const tag of ['FL','FR','RL','RR']){
      near(exploded['Carrier'+tag].position[0],(tag[1]==='L'?-1:1)*axes.service)
      for(let i=0;i<3;i++)near(exploded['Spin'+tag].world[i],rest['Spin'+tag].world[i])
    }
    checkFrame(await inspect(),'Service-Full')
    await checkBoundary('Service-Full')
    if(!quick){
      for(const view of ['Front','Side','Rear','Top','Tail']){
        await choose(view)
        checkFrame(await inspect(),'Service '+view)
        await checkBoundary('Service '+view)
      }
      await choose('Hero')
      await act('#tyre')
      await page.waitForFunction(()=>window.inspection.report().state.service===0)
      await page.keyboard.press('g')
      await page.waitForFunction(()=>window.inspection.report().state.aero===1)
      near((await inspect()).nodes.RearFlap.rotation[0],axes.hinges.RearFlap.degrees*Math.PI/180)
      for(const id of ['FrontWing','RearWing','FrontActuator','RearActuator']){
        if(!available(id))continue
        await choose(id)
      }
      await choose('Hero')
      await act('#wing')
      await page.waitForFunction(()=>window.inspection.report().state.aero===0)
      summary.wings={}
      // 按演示使用的同一个时钟取样，实际最后一帧可晚于行程结束，避免把渲染间隔当成动作时长。
      for(const [name,id,goal,ms] of [['normal','wing',1,190],['slow','wingSlow',0,1900]]){
        const sample=await page.evaluate(async({id,goal})=>{
          const api=window.inspection
          const start=performance.now(),first=api.report().state.aero
          document.getElementById(id).click()
          const settings=api.wing()
          let frames=0,monotone=true,value=first
          while(value!==goal && performance.now()-start<15000){
            await new Promise(resolve=>requestAnimationFrame(resolve))
            const next=api.report().state.aero
            if((next-value)*(goal-first)<0 || next<0 || next>1)monotone=false
            value=next
            frames++
          }
          return {settings,first,value,frames,monotone,elapsedMS:Math.round(performance.now()-start)}
        },{id,goal})
        summary.wings[name]=sample
        assert.equal(sample.first,1-goal)
        assert.equal(sample.value,goal)
        assert.equal(sample.settings.wingMS,integrity.motion.wingMS)
        assert.equal(sample.settings.slowWingMS,integrity.motion.slowWingMS)
        assert.equal(sample.settings.active,ms)
        assert.equal(sample.settings.reduced,false)
        assert.ok(sample.monotone && sample.frames>0)
      }
      await page.emulateMedia({reducedMotion:'reduce'})
      await page.waitForFunction(()=>window.inspection.wing().reduced)
      await act('#wingSlow')
      assert.equal((await report()).state.aero,1)
      await page.keyboard.press('Shift+g')
      assert.equal((await report()).state.aero,0)
      summary.wings.reduced=await page.evaluate(()=>window.inspection.wing())
      assert.equal(summary.wings.reduced.active,0)
      await page.emulateMedia({reducedMotion:'no-preference'})
      await page.waitForFunction(()=>!window.inspection.wing().reduced)
      if(await page.locator('#shroud').isVisible()){
        const before=(await inspect()).visible.length
        await act('#shroud')
        const after=(await inspect()).visible.length
        assert.ok(after<before)
        summary.removableCovers=before-after
        await act('#shroud')
        assert.equal((await inspect()).visible.length,before)
      }
      if(available('Pedals')){
        await choose('Pedals')
        assert.ok(await page.locator('#brake').isVisible())
        await adjust({brake:100,throttle:100})
        const pedal=await inspect()
        near(pedal.nodes.PedalL.rotation[0],-.089)
        near(pedal.nodes.PedalR.rotation[0],-.079)
        await checkBoundary('Pedals-Pressed','PedalL')
        await checkBoundary('Pedals-Pressed','PedalR')
        summary.pedals=[pedal.nodes.PedalL.rotation[0],pedal.nodes.PedalR.rotation[0]]
      }
      await choose('Rear')
      await adjust({rain:0})
      const dim=(await inspect()).rain
      await adjust({rain:100})
      const {rain:bright,redEmitters}=await inspect()
      if(!draft)assert.ok(dim.length && bright.length)
      if(bright.length)assert.deepEqual(redEmitters.sort((a,b)=>a-b),[13,15,15])
      dim.forEach(v=>near(v,.115))
      bright.forEach(v=>near(v,5.465))
      summary.rain={dim,bright,redEmitters}
    }
    await page.locator('#zero').click()
    await choose('WheelBack')
    await adjust({clutch:100})
    const released=(await inspect()).nodes
    near(released.ClutchL.rotation[1],.14)
    near(released.ClutchR.rotation[1],-.14)
    summary.controls.push({clutchL:released.ClutchL.rotation[1],clutchR:released.ClutchR.rotation[1]})
    await page.locator('#zero').click()
    await page.locator('#dismiss').click()
    if(!quick){
      await choose('Driver')
      await page.keyboard.down('w')
      await page.keyboard.down('d')
      await page.waitForTimeout(240)
      const accelerate=await report()
      assert.ok(accelerate.state.speed>0 && accelerate.state.steer>0 && accelerate.state.power>0)
      await page.keyboard.up('w')
      await page.keyboard.up('d')
      await page.keyboard.down('s')
      await page.keyboard.down('a')
      await page.waitForTimeout(185)
      const slow=await report()
      assert.ok(slow.state.speed<accelerate.state.speed && slow.state.steer<accelerate.state.steer)
      await page.keyboard.up('s')
      await page.keyboard.up('a')
      near((await report()).state.power,0)
      summary.keyboard={accelerate:accelerate.state,slow:slow.state}
      await page.evaluate(()=>document.getElementById('zero').click())
      await choose('WheelBack')
      for(const [key,tag,sign] of [['x','R',-1],['z','L',1]]){
        const extreme=await page.evaluate(async({key,tag,sign})=>{
          const api=window.inspection
          document.body.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true}))
          let max=0
          const t=performance.now()
          const channel=tag==='R'?'up':'down'
          while(performance.now()-t<5000){
            await new Promise(resolve=>requestAnimationFrame(resolve))
            const progress=api.report().state[channel]
            if(max>0 && progress===0)break
            if(progress*.04>max){
              const actual=sign*api.inspect().nodes['Paddle'+tag].rotation[1]
              if(Math.abs(actual-progress*.04)>.00001)throw Error('拨片节点行程不符 '+tag)
              max=Math.max(max,actual)
            }
          }
          document.body.dispatchEvent(new KeyboardEvent('keyup',{key,bubbles:true}))
          return max
        },{key,tag,sign})
        assert.ok(extreme>.019,'拨片未达到半程 '+tag)
        near((await inspect()).nodes['Paddle'+tag].rotation[1],0)
        summary.controls.push({paddle:tag,extreme})
      }
      summary.motion=[]
      for(const id of ['Hero','Driver','WheelFront']){
        await choose(id)
        await page.locator('#demo').click()
        await page.waitForTimeout(700)
        const sample=await page.evaluate(async()=>{
          const api=window.inspection
          const t=performance.now(),begin=api.report()
          const draws=[],counts=new Set(),gears=new Set()
          let prev=begin.stats.frames
          while(performance.now()-t<3200){
            await new Promise(resolve=>requestAnimationFrame(resolve))
            const now=performance.now(),s=api.report()
            if(s.stats.frames!==prev)draws.push(now)
            prev=s.stats.frames
            counts.add(s.state.rpm)
            gears.add(s.state.gear)
          }
          const end=api.report(),duration=performance.now()-t
          const times=draws.slice(1).map((value,i)=>value-draws[i]).sort((a,b)=>a-b)
          return {elapsedMS:Math.round(duration),frames:end.stats.frames-begin.stats.frames,
            fps:Math.round((end.stats.frames-begin.stats.frames)*10000/duration)/10,
            p95ms:Math.round(times[Math.floor(times.length*.95)]*10)/10,
            rpmSamples:counts.size,gears:[...gears],contextLost:end.stats.contextLost}
        })
        await page.locator('#demo').click()
        assert.ok(sample.frames>1 && sample.rpmSamples>1 && !sample.contextLost)
        summary.motion.push({id,...sample})
        console.log('Animated',id,sample.fps,'fps')
      }
      await page.keyboard.press('v')
      await page.waitForFunction(()=>!window.inspection.report().live)
      const second=performance.now()
      await page.keyboard.press('v')
      await page.waitForFunction(()=>window.inspection.report().live)
      await present()
      summary.reenterMS=elapsed(second)
      assert.equal(loads.filter(s=>s.startsWith('model.js')).length,1)
    }
    summary.memory.completed=await sampleHeap()
    summary.memory.bitmaps=(await report()).stats.bitmaps
    if(!small && !quick)summary.memory.browser=await processMemory(browser)
    await cdp.detach()
    summary.fileRequests=loads.length
    summary.pngFiles=[...new Set(loads.filter(s=>/\.(png|webp|jpe?g)(?:\?|$)/i.test(s)))].sort()
    assert.deepEqual(summary.pngFiles,photos.map(p=>p.img.split('/').at(-1)).sort())
    summary.final=await measure()
    if(!quick && !small){
      // 在测试页主动模拟设备丢失，验证图集回退和无三维能力时的本地帮助。
      const interrupted=await page.evaluate(()=>{
        const gl=document.getElementById('stage').getContext('webgl2')
        const extension=gl.getExtension('WEBGL_lose_context')
        extension?.loseContext()
        return !!extension
      })
      if(interrupted){
        await page.waitForFunction(()=>!window.inspection.report().live)
        await page.locator('#photo').evaluate(img=>img.decode())
        summary.contextFallback=await page.locator('#photo').isVisible()
        assert.ok(summary.contextFallback)
      }
      const fallback=await browser.newPage({viewport,offline:true})
      await fallback.addInitScript(()=>Object.defineProperty(window,'DecompressionStream',{value:undefined}))
      await fallback.goto(file+'#3d/Driver',{waitUntil:'load'})
      await fallback.waitForFunction(()=>!window.inspection.report().loading)
      await fallback.locator('#photo').evaluate(img=>img.decode())
      const view=await fallback.evaluate(()=>window.inspection.report())
      summary.unsupportedFallback=!view.live && view.shot==='Driver' && await fallback.locator('#status').isVisible()
      assert.ok(summary.unsupportedFallback)
      await fallback.close()
    }
    assert.deepEqual(errors,[])
    summary.pass=true
  }finally{
    await browser.close()
  }
}

verify().then(()=>console.log('Passed',path.join(out,'report.json'))).catch(e=>{
  summary.pass=false
  summary.failure=String(e.stack||e)
  console.error(summary.failure)
  process.exitCode=1
}).finally(()=>fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(summary,null,2)+'\n'))

