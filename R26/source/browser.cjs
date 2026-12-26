const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('assert/strict')
const base=path.join(__dirname,'..')
const preview=process.argv.includes('--preview')
const dir=base+'/work/viewer/'
const file=pathToFileURL(path.join(base,preview?'work/Showroom.html':'Showroom.html')).href
const opts={headless:true,args:['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage']}
if(process.env.CHROMIUM)opts.executablePath=process.env.CHROMIUM
;(async()=>{
 const b=await chromium.launch(opts)
 try{
 let p=await b.newPage({viewport:{width:1424,height:862},deviceScaleFactor:1,offline:true})
 let errors=[]
 p.on('pageerror',e=>{console.log('PageError',e);errors.push(String(e))})
 p.on('console',e=>{if(e.type()==='error'||e.type()==='warning')console.log(e.type(),e.text().slice(0,530));if(e.type()==='error'||/GL_INVALID|INVALID_VALUE|INVALID_OPERATION|CONTEXT_LOST/.test(e.text()))errors.push(e.text())})
 p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 p.setDefaultTimeout(90000)
 let t=Date.now()
 const mark=x=>console.log(x,((Date.now()-t)/1000).toFixed(2)+'s')
 await p.goto(file,{waitUntil:'load',timeout:120000})
 const shot=async name=>{await p.waitForTimeout(260);await p.screenshot({path:dir+name+'.jpg',quality:95,timeout:120000});mark(name)}
 await p.waitForFunction(()=>document.querySelector('#photo').naturalWidth>1200)
 assert.equal(await p.locator('nav button').count(),16)
 await shot('start')
 const measure=async()=>{let dims=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,document.querySelector('main').clientWidth]);assert.equal(dims[0],dims[1]);assert.equal(dims[0],dims[2])}
 await measure()
 await p.locator('#photo').click()
 await shot('zoom')
 await p.locator('#home').click()
 await p.locator('#mode').click()
 const loaded=async()=>{await p.waitForSelector('#wait',{state:'hidden'});assert.equal(await p.locator('#stage').isVisible(),true)}
 await loaded()
 await shot('model')
 await p.locator('#tune').click()
 await p.locator('#steer').fill('12')
 await p.locator('#roll').fill('57')
 await p.locator('#aero').fill('75')
 await shot('action')
 await p.locator('#zero').click();await p.locator('#tune').click()
 await p.locator('#race').click();await loaded()
 await shot('model27')
 await p.locator('#views button',{hasText:'方向盘'}).click();await shot('panel27')
 await p.locator('#views button',{hasText:'俯视'}).click();await shot('plan')
 await p.locator('#launch').click();await loaded();await p.locator('#views button',{hasText:'全景'}).click()
 await shot('back')
 await p.keyboard.press('v')
 await p.locator('#home').click()
 if(!preview){
  let results=await p.evaluate(async()=>{
    let issues=[]
    for(let id of ['launch','race']){
     document.getElementById(id).click()
     for(let b of document.querySelectorAll('nav button')){
       b.click();let img=document.getElementById('photo');await img.decode()
       if(img.naturalWidth<1600)issues.push([id,b.textContent])
     }
    }
    return [issues,document.querySelectorAll('script[id^="img"]').length]
  })
  assert.deepEqual(results,[[],32]);mark('All 32 embedded renders')
 }
 await p.locator('#launch').click();await p.locator('nav button').first().click()
 await p.setViewportSize({width:393,height:852})
 await shot('mobile');await measure()
 await p.locator('#info').click();await p.locator('#close').click()
 await p.keyboard.press('h');assert.equal(await p.locator('header').isVisible(),false)
 await p.keyboard.press('Escape');assert.equal(await p.locator('header').isVisible(),true)
 assert.deepEqual(errors,[])
 mark('Offline check passed')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
