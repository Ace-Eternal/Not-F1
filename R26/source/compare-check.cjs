const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM||undefined})
 try{
 const p=await b.newPage({viewport:{width:1424,height:913}})
 p.on('requestfailed',r=>console.log('failed',r.url(),r.failure()))
 const url=pathToFileURL(path.join(__dirname,'../compare.html')).href
 await p.goto(url)
 for(const n of [39,35,34]){
   await p.locator('[data-key="'+n+'"]').click()
   await p.waitForFunction(()=>document.querySelector('#ref').complete&&document.querySelector('#render').complete)
   let m=await p.evaluate(()=>[...document.querySelectorAll('img')].map(i=>[i.naturalWidth,i.naturalHeight,i.width,i.height]))
   console.log(n,m)
   assert.equal(m[0][0],2304)
   assert.equal(m[1][0],3200)
   assert.equal(m[0][2],m[1][2]);assert.equal(m[0][3],m[1][3])
 }
 await p.locator('#ratio').fill('43')
 await p.screenshot({path:'work/compare.jpg'})
 await p.selectOption('#layout','pair')
 await p.screenshot({path:'work/pair.jpg'})
 const offline=await b.newPage({offline:true})
 await offline.route("https://**",r=>r.abort("internetdisconnected"))
 await offline.goto(url)
 await offline.waitForSelector('#stage.solo',{timeout:5000})
 assert.equal(await offline.locator('#network').isVisible(),true)
 console.log('Online comparison + offline fallback verified')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
