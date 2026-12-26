const {chromium}=require('playwright'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']})
 try{
 const pages=process.argv.slice(2),errors=[]
 for(const entry of pages){
   const p=await b.newPage({offline:true,viewport:{width:1100,height:650}})
   p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
   p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)})
   p.on('console',m=>{if(m.type()==='error'){console.log(m.text().slice(0,120));errors.push(m.text().slice(0,120))}})
   const url=pathToFileURL(path.resolve(entry)).href
   await p.goto(url,{waitUntil:'commit'})
   const isGarage=entry.endsWith('Garage/index.html')
   if(isGarage){
     await p.waitForFunction(()=>document.images.length>=8&&Array.from(document.images).every(i=>i.naturalWidth>0))
     await p.locator('a[href="../index.html#r26-27"]').click()
   }
   await p.waitForFunction(()=>document.getElementById('vd97')&&!document.getElementById('vd-loading'),null,{timeout:90000})
   const get=()=>p.locator('.inspectModel').textContent()
   const text=await get()
   assert.match(text,isGarage||entry.includes('R26-27')?/R26 +27/:/R26 BERLIN/)
   await p.keyboard.press('p')
   await p.waitForTimeout(320)
   await p.keyboard.press('y')
   await p.waitForTimeout(320)
   await p.keyboard.press('p')
   await p.keyboard.press('o')
   await p.waitForTimeout(650)
   await p.keyboard.press('o')
   console.log(entry,p.url().split('#').pop(),text,'PASS')
   await p.close()
 }
 assert.deepEqual(errors,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
