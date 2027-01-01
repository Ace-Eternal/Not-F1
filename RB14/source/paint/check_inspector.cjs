const path = require('node:path')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const { pathToFileURL } = require('node:url')
const { chromium } = require('../../../Hall/src/node_modules/playwright')
const dir = path.resolve(__dirname, '../../livery')
const url = pathToFileURL(path.join(dir, 'index.html')).href
const results = []
async function verify(browser, viewport) {
  const context = await browser.newContext({viewport,offline:true})
  const page = await context.newPage()
  const problems=[]
  page.on('pageerror',e=>problems.push(e.message))
  page.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))problems.push(r.url())})
  page.on('request',r=>{if(!/^(file|data):/.test(r.url()))problems.push('network '+r.url())})
  await page.goto(url)
  const checks=[]
  const ready=()=>page.evaluate(()=>Promise.all(Array.from(document.images,i=>i.decode())))
  await ready()
  await page.screenshot({path:path.join(dir,'work','inspector-'+viewport.width+'.png'),fullPage:true})
  for(let i=0;i<15;i++){
    await ready()
    const state=await page.evaluate(()=>({
      n:document.querySelector('#count').textContent,
      value:document.querySelector('#iou').textContent,
      w:document.documentElement.scrollWidth,
      shapes:Array.from(document.querySelectorAll('.crop')).map(v=>[v.offsetWidth,v.offsetHeight]),
      good:Array.from(document.images).every(v=>v.naturalWidth&&v.naturalHeight),
      controls:document.querySelectorAll('button[aria-pressed=true]').length,
      photo:document.querySelector('#ref').naturalWidth,
      src:document.querySelector('#sourceView').value
    }))
    assert.equal(parseInt(state.n),i+1)
    assert.ok(Number(state.value)>0 && Number(state.value)<=1)
    assert.equal(state.controls,2)
    assert.ok(state.good)
    assert.ok(state.photo>1600)
    assert.ok(state.w<=viewport.width+1,JSON.stringify(state))
    assert.ok(state.shapes.every(([w,h])=>w>48&&h>44),JSON.stringify(state))
    checks.push(state.value)
    if(viewport.width>800&&i===9)await page.screenshot({path:path.join(dir,'work','inspector-nose.png')})
    await page.locator('#nextMark').click()
  }
  await page.locator('#model').evaluate(el=>el.closest('.crop').click())
  assert.equal(await page.locator('#factor').textContent(),'2×')
  await page.locator('#zero').click()
  assert.equal(await page.locator('#factor').textContent(),'1×')
  await page.locator('#views button').last().click()
  await page.locator('#regions button').last().click()
  assert.equal(await page.locator('#count').textContent(),'15 / 15')
  await page.keyboard.press('ArrowRight')
  assert.equal(await page.locator('#count').textContent(),'01 / 15')
  await page.locator('#sourceView').selectOption('wing')
  assert.ok(await page.locator('#pattern').evaluate(el=>el.offsetWidth/el.offsetHeight>2))
  await page.goto(url+'#A-3')
  assert.equal(await page.locator('#count').textContent(),'13 / 15')
  assert.deepEqual(problems,[])
  results.push({viewport,measurements:checks,failures:problems,zoom:true,wrapping:true,deep_link:true,offline:true})
  await context.close()
}
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM||undefined})
 try{
  for(const [width,height] of [[1500,940],[820,1024],[390,850],[320,650]])await verify(browser,{width,height})
  fs.writeFileSync(path.join(dir,'inspector-test.json'),JSON.stringify(results,null,2))
  console.log('Offline livery inspector passed all viewport and area checks.')
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
