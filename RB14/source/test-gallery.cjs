const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const {chromium}=require('../../Hall/src/node_modules/playwright'),{pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'..'),draft=!!process.env.DRAFT,base=draft?root+'/work/viewtest/RB14':root,out=draft?root+'/work/viewtest':root+'/checks/browser'
fs.mkdirSync(out,{recursive:true})
if(draft){
 fs.mkdirSync(base,{recursive:true})
 for(const f of ['studio.js','index.html','exhibit.css'])fs.copyFileSync(root+'/'+f,base+'/'+f)
 fs.mkdirSync(out+'/Garage',{recursive:true})
 if(!fs.existsSync(out+'/Garage/data'))fs.symlinkSync(root+'/work/game/probe',out+'/Garage/data')
}
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--ignore-gpu-blocklist','--use-angle=metal']})
 const page=await browser.newPage({viewport:{width:1520,height:1030},offline:true})
 const errors=[],shots=[]
 page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('ERR_FILE_NOT_FOUND'))errors.push(m.text().slice(0,900))})
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
 async function snap(name){
    await page.waitForTimeout(340)
    await page.screenshot({path:out+'/'+name+'.jpg',quality:95})
    shots.push(name)
 }
 try{
 await page.goto(pathToFileURL(base+'/index.html').href)
 if(!draft){
   for(const car of ['RB14','RB14D']){
    await page.click('[data-car="'+car+'"]')
    await page.waitForFunction(c=>document.querySelector('#glb').getAttribute('href')===c+'.glb',car)
    for(let j=0;j<16;j++){
      await page.locator('#strip button').nth(j).click()
      await page.locator('#frame').evaluate(img=>img.decode())
    }
    await page.locator('#strip button').first().click()
    await page.evaluate(()=>window.scrollTo(0,0));await snap(car+'-gallery')
   }
 }
 await page.click('#orbit')
 for(const key of ['rb14d','rb14']){
   await page.click('[data-car="'+key.toUpperCase()+'"]')
   await page.waitForSelector('canvas[data-car="'+key+'"]',{timeout:40000})
   await page.click('[data-pose="hero"]');await snap(key+'-studio')
   await page.click('#service');await snap(key+'-brake');await page.click('#service')
   await page.click('#drs');await page.waitForSelector('canvas[data-drs="1"]');await snap(key+'-drs')
   await page.click('#drs');await page.waitForSelector('canvas[data-drs="0"]')
   await page.click('[data-pose="driver"]');await snap(key+'-driver')
 }
 await page.keyboard.press('Escape')
 if(!draft){
   await page.setViewportSize({width:390,height:844})
   await snap('mobile')
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   await page.goto(pathToFileURL(base+'/compare.html').href)
   for(const name of ['Port','Starboard','Silverstone','Wake','Garage','Crown','Launch','Spielberg']){
    await page.click('[data-cam="'+name+'"]')
    await page.waitForFunction(id=>location.hash==='#'+id&&document.querySelector('#render').src.endsWith('/'+id+'-car.jpg')&&[...document.images].every(i=>i.complete&&i.naturalWidth>0),name)
    console.log('Decoded',name)
    await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
   }
   await snap('compare-mobile')
   await page.click('#slide')
   await page.locator('#range').fill('40')
   await snap('swipe-mobile')
   await page.setViewportSize({width:1440,height:930})
   await page.click('[data-cam="Port"]')
   await page.waitForFunction(()=>document.querySelector('#render').src.endsWith('/Port-car.jpg'))
   await snap('swipe')
   await page.click('#split');await snap('compare')
   await page.goto(pathToFileURL(base+'/study.html').href)
   for(const key of ['Hero','HeadOn','Front','Rim','Service','Inlet','Halo','Driver','Tail','Rear']){
     await page.click('[data-id="'+key+'"]')
     await page.waitForFunction(k=>document.images.length===3&&[...document.images].every(i=>i.src.endsWith('/'+k+'.png')&&i.complete&&i.naturalWidth>0),key)
   }
   await snap('rb22-study')
   await page.setViewportSize({width:390,height:844})
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
   await page.goto(pathToFileURL(path.resolve(base,'../Garage/index.html')).href)
   for(const key of ['rb14','rb14d']){
     await page.locator('[data-car="'+key+'"]').scrollIntoViewIfNeeded()
     assert((await page.locator('[data-car="'+key+'"]').getAttribute('href')).endsWith('#'+key))
   }
   await snap('garage')
 }
 }finally{await browser.close();console.log({errors,shots});fs.writeFileSync(out+'/gallery.json',JSON.stringify({errors,shots},null,2))}
 assert.equal(errors.length,0)
})().catch(e=>{console.error(e);process.exit(1)})
