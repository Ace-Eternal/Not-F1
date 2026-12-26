import {chromium} from 'playwright'
import fs from 'node:fs'
import {strict as assert} from 'node:assert'
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]})
const url=new URL('../index.html',import.meta.url).href
const report={}
try{
 const p=await browser.newPage({viewport:{width:1280,height:800},offline:true})
 let errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 await p.addInitScript(()=>{
   const fn=HTMLCanvasElement.prototype.getContext
   HTMLCanvasElement.prototype.getContext=function(name,...args){if(name==='webgl2')return null;return fn.call(this,name,...args)}
 })
 await p.goto(url);await p.waitForSelector('body.printing #picks button')
 assert.equal(await p.locator('#picks button').count(),12)
 await p.locator('[data-index="9"]').click()
 await p.waitForFunction(()=>location.hash==='#photo-r26-27-portrait')
 await p.locator('#lenses button').last().click();await p.waitForFunction(()=>location.hash==='#photo-r26-27-wing')
 await p.reload();await p.waitForSelector('#lenses button[aria-pressed=true]')
 assert.equal(await p.locator('#title').textContent(),'R2627 号')
 assert.equal(await p.locator('#lenses button[aria-pressed=true]').textContent(),'前翼')
 report.photoFallback='WebGL disabled, gallery, R26 #27 and deep link passed'
 await p.close()
 const touch=await browser.newPage({viewport:{width:844,height:390},isMobile:true,hasTouch:true,deviceScaleFactor:2,offline:true})
 touch.on('pageerror',e=>errors.push(e.message))
 await touch.goto(url)
 await touch.waitForSelector('body.walk #touchStick')
 await touch.locator('#plan').tap();await touch.locator('#scheme').waitFor()
 const cd=await touch.context().newCDPSession(touch)
 const send=(type,x,y)=>cd.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:0}]})
 const box=await touch.locator('#touchStick').boundingBox(),x=box.x+box.width/2,y=box.y+box.height/2
 const pos=()=>touch.locator('#cursor').getAttribute('transform')
 const start=await pos()
 await send('touchStart',x,y)
 await send('touchMove',x,y-32)
 await touch.waitForTimeout(800)
 await send('touchEnd')
 await touch.waitForTimeout(450)
 const moved=await pos()
 assert.notEqual(start,moved)
 await send('touchStart',400,230);await send('touchMove',465,260);await send('touchEnd')
 await touch.waitForTimeout(150)
 const turned=await pos()
 assert.notEqual(moved,turned)
 await touch.locator('#plan').tap()
 await touch.locator('#low').tap()
 assert.equal(await touch.locator('#low').textContent(),'站立')
 await touch.locator('#examine').tap()
 await touch.waitForSelector('body.focus')
 await touch.locator('#mode').tap()
 await touch.waitForSelector('body.printing')
 if(process.env.TEST_OUT)await touch.screenshot({path:process.env.TEST_OUT+'/Touch.jpg'})
 report.touch={start,moved,turned,low:true,focus:true,photo:true}
 await touch.close()
 assert.deepEqual(errors,[])
 console.log(report)
 fs.writeFileSync(new URL('../checks/compatibility.json',import.meta.url),JSON.stringify(report,null,2))
}finally{await browser.close()}
