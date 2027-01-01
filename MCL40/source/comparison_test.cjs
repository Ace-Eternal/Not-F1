/* 2026-12-27 · Codex。沿用展厅 Playwright 依赖，仅验证本地文件、交互、标点和排版。 */
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const root = path.resolve(__dirname, '..')
const tmp = path.join(root, 'work', 'comparison-temp')
fs.mkdirSync(tmp, {recursive: true})
process.env.TEMP = process.env.TMP = process.env.TMPDIR = tmp
const {chromium} = require('../preview/node_modules/playwright')
const url = pathToFileURL(path.join(root,'comparison.html')).href
const engines = ['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe']
const quick = process.argv.includes('--wheel')
const studies = ['Skin','Club','Cat','Shield','RearBrake']
const wings = ['AeroFront','AeroFrontLink','AeroRear','AeroRearLink']
const views = quick ? ['Face','Back'] : ['Q','FP1','Rear','Driver','Face','Back',...studies,'Rotor',...wings]
const result = {author:'Codex',date:'2026-12-27',partial:quick,tests:[]}
const realtime = new Set(JSON.parse(fs.readFileSync(path.join(root,'preview/build.json'),'utf8')).views.map(v=>v.id))

async function run(device) {
  const small = device === 1
  const viewport = small ? {width:390,height:844} : {width:1440,height:900}
  const browser = await chromium.launch({executablePath:engines[device],headless:true,
    args:['--disable-background-networking','--disable-component-update','--disable-gpu']})
  const record = {client:small?'Edge touch':'Chrome',version:browser.version(),viewport,views:{},errors:[],external:[]}
  result.tests.push(record)
  try {
    const context = await browser.newContext({viewport,offline:true,hasTouch:small,isMobile:small,locale:'zh-CN'})
    const page = await context.newPage()
    page.on('pageerror',error=>record.errors.push(String(error)))
    page.on('console',entry=>{if(['error','warning'].includes(entry.type()))record.errors.push(entry.text())})
    page.on('request',request=>{if(/^https?:/.test(request.url()))record.external.push(request.url())})
    await page.goto(url+'#'+views[0])
    const stage = page.locator('#stage')
    for (const key of views) {
      if(key!==views[0])await page.locator('nav a[href="#'+key+'"]').click()
      await page.waitForSelector('#stage[data-ready="'+key+'"]',{timeout:20000})
      const actual = await page.evaluate(()=>{
        const old=document.querySelector('#oldImage img'),current=document.querySelector('#newImage img')
        const canvas=document.querySelector('#stage').getBoundingClientRect()
        return {title:document.title,old:[old.naturalWidth,old.naturalHeight],current:[current.naturalWidth,current.naturalHeight],
          horizontal_scroll:document.documentElement.scrollWidth-innerWidth,rect:[canvas.width,canvas.height],
          indicators:document.querySelectorAll('nav a[aria-current]').length,
          buttons:document.querySelectorAll('#details button').length,
          cut:document.querySelector('#stage').getAttribute('aria-valuenow'),
          ready:document.querySelector('#stage').dataset.ready}
      })
      record.views[key]=actual
      assert.equal(actual.ready,key)
      assert.equal(actual.indicators,1)
      assert.equal(actual.cut,'50')
      assert.equal(actual.buttons,4)
      assert.equal(actual.horizontal_scroll,0)
      const minWidth=small?315:740
      assert(actual.rect[0]>minWidth&&actual.rect[1]>minWidth*actual.current[1]/actual.current[0])
      if(studies.includes(key)){
        assert.equal(await page.locator('#left').textContent(),'修正前')
        assert.equal(await page.locator('#right').textContent(),'修正后')
        assert.deepEqual(actual.old,actual.current)
      }
      if(wings.includes(key)){
        assert.equal(await page.locator('#left').textContent(),'弯道')
        assert.equal(await page.locator('#right').textContent(),'直道')
        assert.deepEqual(actual.old,actual.current)
        assert.deepEqual(actual.current,[3840,2160])
        const urls=await page.locator('#oldImage img,#newImage img').evaluateAll(imgs=>imgs.map(el=>el.src.split('/').pop()).sort())
        assert.deepEqual(urls,[key+'Corner.png',key+'Straight.png'])
      }
      if(key==='Rotor'){
        assert.equal(await page.locator('#left').textContent(),'整车版')
        assert.equal(await page.locator('#right').textContent(),'微距版')
        assert.deepEqual(actual.old,actual.current)
        assert.deepEqual(actual.current,[3840,2233])
      }
      assert(Math.abs(actual.old[0]/actual.old[1]-actual.current[0]/actual.current[1])<.002)
      assert(Math.abs(actual.rect[0]/actual.rect[1]-actual.current[0]/actual.current[1])<.002)
      await stage.focus()
      await page.keyboard.press('ArrowRight')
      await page.keyboard.press('Shift+ArrowRight')
      assert.equal(await stage.getAttribute('aria-valuenow'),'61')
      await page.keyboard.press('Home')
      assert.equal(await stage.getAttribute('aria-valuenow'),'0')
      await page.keyboard.press('End')
      assert.equal(await stage.getAttribute('aria-valuenow'),'100')
      await stage.scrollIntoViewIfNeeded()
      const box = await stage.boundingBox()
      if(small){
        await page.touchscreen.tap(box.x+box.width*.3,box.y+box.height*.55)
      }else{
        await page.mouse.move(box.x+box.width*.7,box.y+box.height*.4)
        await page.mouse.down()
        await page.mouse.move(box.x+box.width*.3,box.y+box.height*.6,{steps:5})
        await page.mouse.up()
      }
      actual.input=Number(await stage.getAttribute('aria-valuenow'))
      assert(Math.abs(actual.input-30)<=1)
      if(wings.includes(key)){
        // 快速跨图轻触后浏览器仍可能沿用上一次点击计数。本图第二次按下才允许双击复位。
        await stage.dispatchEvent('dblclick',{detail:2})
        actual.first_tap=Number(await stage.getAttribute('aria-valuenow'))
        assert.equal(actual.first_tap,actual.input)
        if(small)await page.touchscreen.tap(box.x+box.width*.71,box.y+box.height*.55)
        else await page.mouse.click(box.x+box.width*.71,box.y+box.height*.55)
        await stage.dispatchEvent('dblclick',{detail:2})
        actual.reset=Number(await stage.getAttribute('aria-valuenow'))
        assert.equal(actual.reset,50)
      }
      for(const pos of [0,100,50]){
        await page.locator('[data-cut="'+pos+'"]').click()
        assert.equal(Number(await stage.getAttribute('aria-valuenow')),pos)
      }
      const photo = key==='Q'||key==='FP1'
      const link=key.endsWith('Link')
      assert.equal(await page.locator('#markers').isVisible(),photo||link)
      let track
      if(link){
        const paths=JSON.parse(fs.readFileSync(path.join(root,'checks/cinema/delivery-wing-paths.json'),'utf8'))
        track=paths.tracks[key]
        const sockets=JSON.parse(fs.readFileSync(path.join(root,'checks/cinema/delivery-socket-projection.json'),'utf8'))
        assert.equal(sockets.source,paths.source)
        const poses=Object.values(sockets.cameras[key])
        track.faces=[poses[0].fixed.socket,poses[0].tip.socket,poses.at(-1).tip.socket]
        assert.equal(track.tip.length,191)
        assert.equal(track.length_mm.length,191)
        assert.deepEqual(await page.evaluate(name=>({...rods[name],faces:socketFaces[name]}),key),track)
        assert.equal(await page.locator('#markLabel').textContent(),'销轴轨迹')
        assert(!await page.locator('#points').isVisible())
        await page.locator('#markers').click()
        assert(await page.locator('#points').isVisible())
        assert(await page.locator('#armLegend').isVisible())
        assert(!await page.locator('#photoLegend').isVisible())
        assert.equal(await page.locator('#armBend').textContent(),'○ 弯道 '+track.length_mm[0].toFixed(2)+' mm')
        assert.equal(await page.locator('#armOpen').textContent(),'○ 直道 '+track.length_mm.at(-1).toFixed(2)+' mm')
        actual.pin_errors_px=[]
      }
      if(photo) {
        await page.locator('#markers').click()
        assert(await page.locator('#points').isVisible())
        assert(await page.locator('#legend').isVisible())
        actual.pairs=await page.locator('#points circle').count()
        assert.equal(actual.pairs,22)
        assert.equal(await page.locator('#points path').count(),22)
        const data=JSON.parse(fs.readFileSync(path.join(root,'checks/projection.json'),'utf8'))
        assert.deepEqual(await page.evaluate(()=>current.marks),data['Photo'+key])
      }
      actual.checked_regions=0
      actual.cameras=[]
      for(const i of [1,2,3,0]) {
        await page.locator('#details button').nth(i).click()
        const ok=await page.evaluate(index=>{
          const older=document.querySelector('#oldImage img').getBoundingClientRect()
          const newer=document.querySelector('#newImage img').getBoundingClientRect()
          const frame=document.querySelector('#stage').getBoundingClientRect()
          const label=document.querySelector('#detail').textContent
          const identity=Math.max(...['x','y','width','height'].map(k=>Math.abs(older[k]-newer[k])))
          return region===index && identity<.1 && label.length>15 && older.left<=frame.left+.25 &&
            older.top<=frame.top+.25 && older.right>=frame.right-.25 && older.bottom>=frame.bottom-.25 &&
            Math.abs(older.width/frame.width-current.items[index][1])<.001
        },i)
        assert(ok,key+' region '+i)
        if(link){
          // 同时验证相机记录、覆盖在两张图上的 SVG 轨迹，以及放大后的浏览器实际像素坐标。
          const err=await page.evaluate(data=>{
            const svg=document.querySelector('#points')
            const img=document.querySelector('#newImage img').getBoundingClientRect()
            const matrix=svg.getScreenCTM()
            const circles=['fixed','start','end'].map(kind=>{
              const c=svg.querySelector('circle.'+kind)
              return [c.cx.baseVal.value,c.cy.baseVal.value]
            })
            const curve=svg.querySelector('.locus').getAttribute('d').slice(1).split(' L').map(pair=>pair.split(',').map(Number))
            if(curve.length!==191)return Infinity
            const normalized=[data.fixed,data.tip[0],data.tip.at(-1),...data.tip]
            // 圆圈定位机构内部铰点。放大后，十字另行检查外侧六角孔的真实投影。
            const plus=[...svg.querySelectorAll('path.socket')]
            if(plus.length!==(region>0?3:0))return Infinity
            const visible=plus.map(p=>{
              const v=p.transform.baseVal.getItem(0).matrix
              return [v.e,v.f]
            })
            normalized.push(...data.faces.map(([x,y])=>[x/1920,y/1080]))
            return Math.max(...[...circles,...curve,...visible].map(([x,y],j)=>{
              const c=new DOMPoint(x,y).matrixTransform(matrix)
              const [u,v]=normalized[j]
              return Math.hypot(c.x-img.x-u*img.width,c.y-img.y-v*img.height)
            }))
          },track)
          assert(err<.08,key+' region '+i+' error '+err)
          actual.pin_errors_px[i]=err
          if(i>0){
            for(const edge of [100,0,50]){
              await page.locator('[data-cut="'+edge+'"]').click()
              const correct=await page.locator('#points').evaluate((layer,cut)=>{
                const boundary=layer.viewBox.baseVal.width*cut/100
                return [...layer.querySelectorAll('.socket')].every(p=>{
                  const x=p.transform.baseVal.getItem(0).matrix.e
                  const visible=p.classList.contains('fixed')||p.classList.contains(x<boundary?'start':'end')
                  return visible===(getComputedStyle(p).visibility==='visible')
                })
              },edge)
              assert(correct,key+' socket '+i+' edge '+edge)
            }
          }
        }
        const path3d=await page.locator('#modelView').getAttribute('href')
        assert(path3d.startsWith('index.html#3d/'))
        const camera=path3d.split('/').at(-1)
        assert(realtime.has(camera),camera)
        if(wings.includes(key)){
          const lens=key.startsWith('AeroFront')?'Front':'Rear'
          const link=key.endsWith('Link')?i!==3:key==='AeroRear'&&i===2
          assert.equal(camera,lens+(link?'Actuator':'Wing'))
        }
        if(key==='Club')assert.equal(camera,'ClubProof')
        if(key==='Cat')assert.equal(camera,'HaloProof')
        if(key==='RearBrake')assert.equal(camera,'RearBrake')
        if(key==='Shield')assert.equal(camera,i===3?'Brake':'Shield')
        if(key==='Rotor')assert.equal(camera,i===3?'Shield':'Rotor')
        actual.cameras[i]=camera
        actual.checked_regions++
      }
      if(photo||link) {
        await page.locator('#markers').click()
        assert(!await page.locator('#points').isVisible())
        assert(!await page.locator('#legend').isVisible())
      }
      console.log(record.client,key,actual.old,actual.current,actual.rect,actual.checked_regions)
    }
    if(!quick)await page.locator('#markers').click()
    const widths=small?[320,360,390,575,680,681,700,768,844]:[900,1020,1021,1024,1280,1366,1371,1440,1920,1990,1991,2048,2560]
    for(const width of widths){
      await page.setViewportSize({width,height:small?800:900})
      const scroll=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
      assert.equal(scroll,0,'width '+width)
      if(!quick){
        const pins=await page.evaluate(()=>{
          const body=document.querySelector('#stage').getBoundingClientRect()
          const bar=document.querySelector('figcaption .group').getBoundingClientRect()
          const button=document.querySelector('#markers').getBoundingClientRect()
          const key=document.querySelector('#armLegend').getBoundingClientRect()
          return [bar.right<=button.left,button.right<=innerWidth,key.width>120,key.right<=innerWidth+.5,body.width>260]
        })
        assert(pins.every(Boolean),'pin overlay controls '+width+' '+pins)
      }
      const tabs=await page.locator('nav a').evaluateAll(links=>links.map(link=>{
        const r=link.getBoundingClientRect()
        return [r.left,r.right,r.top,r.bottom,link.scrollWidth-link.clientWidth]
      }))
      assert.equal(tabs.length,16)
      for(const [i,t] of tabs.entries()){
        assert(t[0]>=0 && t[1]<=width+.5 && t[4]<=1,'tab '+i+' width '+width)
        if(i>0 && Math.abs(tabs[i-1][2]-t[2])<.1)assert(t[0]>=tabs[i-1][1]-.1)
      }
    }
    record.layout_widths=widths
    assert.equal(await page.locator('a.back').getAttribute('href'),'index.html')
    assert.deepEqual(record.external,[])
    assert.deepEqual(record.errors,[])
    await context.close()
  } finally {
    await browser.close()
  }
}
;(async()=>{
  for(const d of [0,1])await run(d)
  result.pass=true
  console.log('Offline comparison passed',views.length,'pairs × 2 browsers')
})().catch(error=>{
  result.pass=false
  result.failure=error.stack
  console.error(error)
  process.exitCode=1
}).finally(()=>{
  fs.writeFileSync(path.join(root,'checks',quick?'comparison-wheel.json':'comparison.json'),JSON.stringify(result,null,2))
})
