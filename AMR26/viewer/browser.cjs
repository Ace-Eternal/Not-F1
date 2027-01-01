// 2026-12-26 Codex · 由 R26/source/browser.cjs 与 W17/game/check.cjs 的断网测试适配。
const {chromium}=require(require.resolve('playwright',{paths:[__dirname,__dirname+'/../../Hall/src']}))
const fs=require('node:fs')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const root=path.resolve(__dirname,'..')
const out=path.resolve(__dirname,'checks')
fs.mkdirSync(out,{recursive:true})
const draft=process.argv.includes('--draft')
const lite=process.argv.includes('--lite')
const all=process.argv.includes('--all')
const chrome=process.env.CHROMIUM||'C:/Program Files/Google/Chrome/Application/chrome.exe'
const args=['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-networking']
if(process.argv.includes('--cpu'))args.push('--use-angle=swiftshader')
const log=[]
function emit(key,value){
  log.push(JSON.stringify({[key]:value}))
  console.log(log[log.length-1])
}
;(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:chrome,args})
  try{
    const p=await browser.newPage({offline:true,viewport:{width:1440,height:900},deviceScaleFactor:1})
    p.setDefaultTimeout(100000)
    const errors=[]
    p.on('pageerror',e=>{errors.push(e.message);emit('pageError',e.message)})
    p.on('console',m=>{
      if(['error','warning'].includes(m.type()))emit(m.type(),m.text().slice(0,550))
      if(m.type()==='error'||/INVALID_|CONTEXT_LOST/.test(m.text()))errors.push(m.text())
    })
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
    const snap=async name=>{
      await p.waitForTimeout(180)
      await p.screenshot({path:path.join(out,name+'.jpg'),quality:94})
      emit('screenshot',name)
    }
    const state=async probe=>p.evaluate(x=>window.checkAMR26(x),probe)
    const set=async(num,save=true)=>{
      await p.locator('#views button').nth(num).click()
      if(save)await snap('view'+num)
    }
    emit('browser',browser.version())
    await p.goto(pathToFileURL(path.join(root,'index.html')).href)
    await p.waitForFunction(()=>!!window.checkAMR26||document.querySelector('#splash progress').hidden)
    assert.equal(await p.locator('#splash').isVisible(),false)
    const digest=createHash('sha256').update(fs.readFileSync(path.join(root,'AMR26.glb'))).digest('hex')
    assert.equal(digest,await p.locator('meta[name="model-sha256"]').getAttribute('content'))
    emit('sha256',digest)
    const start=await state(true)
    emit('initial',start)
    await snap('view0')
    const shifts=await p.evaluate(()=>{
      const range=document.querySelector('#speed')
      const samples=[]
      for(const value of [0,1,99,100,134,135,171,172,205,206,240,241,272,273,299,300,340,0]){
        range.value=value
        range.dispatchEvent(new Event('input'))
        const {speed,gear,rpm,lit}=window.checkAMR26().instruments
        samples.push([speed,gear,rpm,lit])
      }
      return samples
    })
    emit('shiftThresholds',shifts)
    assert.deepEqual(shifts.map(x=>x[1]),[0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,0])
    assert(shifts.every(([,gear,rpm,lit])=>gear<=8&&rpm<=12500&&lit>=0&&lit<=15))
    if(!draft){
      assert.equal(start.instruments.panelCount,1)
      assert.equal(start.instruments.diodes,15)
      assert.equal(start.instruments.flags,6)
      assert.equal(start.mirrors.length,2)
      assert.notEqual(start.mirrors[0].hash,start.mirrors[1].hash)
      for(const m of start.mirrors){
        assert(m.colors>20)
        assert(m.ray[2]<-.45)
        assert(m.name==='mirror_L'?m.center[0]>0:m.center[0]<0)
      }
    }
    const press=k=>p.keyboard.press(k)
    const fill=(k,v)=>p.locator('#'+k).fill(String(v))
    if(!lite){
      await press('l');await snap('sun')
      await press('l');await snap('dark')
      await press('l');await snap('outdoor')
      await set(12,false);await snap('runway')
      const outside=await state(true)
      emit('outdoor',outside.mirrors)
      assert.equal(outside.lighting,3)
      assert(outside.mirrors.every((m,i)=>m.colors>100&&m.hash!==start.mirrors[i].hash))
      await set(8,false);await snap('runwayMirror')
      await set(0,false)
      await press('l')
      assert.equal((await state(false)).lighting,0)
      for(const k of all?[1,2,3,4,9,10,11,12,13,14,15,16,17,18,5]:[1,2,4,5]){
        await set(k)
        if(k===17||k===18){
          await press('g')
          await snap('aero'+k)
          assert.equal((await state(false)).links.filter(x=>x.Travel===1).length,2)
          await press('r')
        }
        if(k===9&&start.rainCount){
          await press('y')
          await snap('rainOff')
          assert.equal((await state(false)).rain,false)
          await press('y')
        }
        if(k===14){
          await press('b')
          await snap('service')
          for(const corner of ['fl','fr','rl','rr']){
            await p.locator('[data-corner="'+corner+'"]').click()
            if(corner!=='fl')await snap('service-'+corner)
            const exposed=await state(false)
            emit('removed',{corner,parts:exposed.removed,hubs:exposed.hubs})
            assert(exposed.service&&exposed.corner===corner&&exposed.removed.length>=3)
            assert(!exposed.removed.some(name=>/discs|BrakeBell|Spindle|RotorVanes/.test(name)))
            for(const [id,[total,visible,hub]] of Object.entries(exposed.hubs)){
              assert.equal(visible,id===corner?0:total)
              assert.equal(hub,start.hubs[id][2])
              assert(hub>=3)
            }
          }
          await press('b')
          const fitted=await state(false)
          assert.deepEqual(start.hubs,fitted.hubs)
          await p.locator('[data-corner="fl"]').click()
        }
      }
      await press('g');await snap('wing')
      await press('r')
    }
    await set(6)
    if(all){
      const projection=[]
      for(const i of [6,7,15]){
        await set(i,false)
        for(const a of [-124,-90,-45,0,45,90,124]){
          await fill('steer',a)
          await p.evaluate(()=>new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(f))))
          const s=await state(false)
          const edges=s.wheelNDC.flatMap(p=>p.slice(0,2)).map(x=>+x.toFixed(4))
          projection.push([i,a,...edges])
          if(i===6&&a===124)await snap('pilotLock')
        }
      }
      emit('projection',projection)
      assert(projection.every(row=>row.slice(2).every(n=>Math.abs(n)<1)))
      await fill('steer',0)
    }
    await set(7)
    await fill('speed',340)
    await fill('aero',100)
    await fill('roll',90)
    await snap('rev')
    let rev=await state(true)
    emit('active',rev)
    assert.equal(rev.instruments.gear,8)
    assert.equal(rev.instruments.lit,15)
    assert.equal(rev.pivots.front_flap,-.15)
    assert.equal(rev.pivots.drs_flap,-.25)
    assert.equal(rev.links.filter(x=>x.Travel===1).length,2)
    for(const k of ['fl','fr','rl','rr'])assert.equal(rev.pivots['wheel_'+k],Math.PI/2)
    for(const direction of [-1,1]){
      await fill('steer',direction*124)
      await snap(direction>0?'right':'left')
      const s=await state(false)
      assert.equal(s.pivots.steering_wheel,direction*2.16)
      assert(s.links.some(x=>direction>0?x.Right===1:x.Left===1))
      const angle=-direction*17
      assert(Math.abs(s.pivots.steer_fl-Math.PI/180*angle*(1+.0034*angle))<1e-6)
      assert(Math.abs(s.pivots.steer_fr-Math.PI/180*angle*(1-.0034*angle))<1e-6)
    }
    await set(8)
    if(!draft){
      const updated=await state(true)
      emit('mirrorMove',updated.mirrors)
      for(const [i,m] of updated.mirrors.entries()){
        assert.notEqual(m.hash,start.mirrors[i].hash)
        assert(m.colors>20)
      }
    }
    await press('r')
    await set(0,false)
    await p.locator('#play').click()
    await p.waitForTimeout(4150)
    await p.locator('#play').click()
    const animated=await state(false)
    emit('demo',animated)
    assert(!animated.playing&&animated.draws>start.draws+10)
    assert(!!animated.history.length)
    emit('meanFps',+(animated.history.reduce((a,b)=>a+b)/animated.history.length).toFixed(1))
    await press('r')
    if(all){
      await set(12,false)
      const before=await state(false)
      await p.locator('#play').click()
      await p.waitForTimeout(3210)
      await p.locator('#play').click()
      const after=await state(false)
      const sample=after.history.slice(before.history.length)
      emit('onboard',{resolution:after.resolution,sample,meanFps:+(sample.reduce((a,b)=>a+b,0)/sample.length).toFixed(1),mirrorPasses:after.mirrors[0].passes-before.mirrors[0].passes})
      assert(sample.length>0&&after.mirrors[0].passes>before.mirrors[0].passes)
      await press('r')
      await set(0,false)
    }
    await press('h')
    assert.equal(await p.locator('header').isVisible(),false)
    await press('Escape')
    assert.equal(await p.locator('header').isVisible(),true)
    await p.locator('#help').click()
    await p.locator('#close').click()
    await p.setViewportSize({width:390,height:844})
    await snap('mobile')
    assert(await p.evaluate(()=>document.documentElement.scrollWidth===innerWidth))
    await set(7,false)
    await snap('mobileWheel')
    if(all){
      await set(14,false)
      await p.locator('[data-corner="rl"]').click()
      await p.locator('#service').click()
      await snap('mobileAxle')
      const group=await p.locator('#axles').boundingBox()
      assert(group.x>=0&&group.x+group.width<=390)
      await press('r')
      assert.deepEqual(start.hubs,(await state(false)).hubs)
    }
    assert.deepEqual(errors,[])
    emit('status','PASS')
    fs.writeFileSync(path.join(out,draft?'draft.log':'offline.log'),log.join('\n')+'\n')
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

