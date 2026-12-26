const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const top=path.resolve(__dirname,'../..'),folder=path.join(top,'RB22/previews')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']})
 try{
 const e=[],p=await b.newPage({viewport:{width:1800,height:1012},offline:true})
 p.setDefaultTimeout(70000)
 p.on('pageerror',x=>e.push(x.message));p.on('console',m=>{if(m.type()==='error')e.push(m.text().slice(-430))})
 p.on('request',r=>{if(r.url().startsWith('http'))e.push(r.url())})
 const pause=ms=>p.waitForTimeout(ms),shot=async k=>{await pause(1200);await p.screenshot({path:path.join(folder,'Game'+k+'.jpg'),quality:96});console.log(k,p.url(),(await p.locator('body').innerText()).slice(-120))},press=k=>p.keyboard.press(k)
 await p.goto(pathToFileURL(path.join(top,'Play/RB22.html')).href)
 await p.waitForURL(/index.html#rb22-studio$/);
 await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.body.innerText.includes('RB22'))
 await shot('Studio')
 assert.match(await p.locator('body').innerText(),/TRACK LIGHT/)
 await press('l');await shot('Grid')
 await press('p');await press('c');await shot('Cockpit')
 await press('b');await shot('Box')
 assert.deepEqual(e,[])
 console.log('ENTRY OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
