const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
const {chromium}=require('../../Hall/src/node_modules/playwright')
const base=path.resolve(__dirname,'../..'),out=base+'/RB14/checks/exhibition'
fs.mkdirSync(out,{recursive:true})
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--use-angle=metal','--ignore-gpu-blocklist','--disable-background-timer-throttling']})
 const p=await b.newPage({viewport:{width:1472,height:920},deviceScaleFactor:1,offline:true})
 const errors=[],states=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url())})
 p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
 async function snap(label){
    await p.waitForTimeout(500)
    await p.screenshot({path:out+'/'+label+'.jpg',quality:94,timeout:45000})
    const state=await p.evaluate(()=>({url:location.hash,mode:document.body.className,selected:document.querySelector('#title').textContent,gl:document.querySelector('#world').getContext('webgl2').getError(),hd:document.querySelector('#world').dataset.hd}))
    states.push(state);assert.equal(state.gl,0)
 }
 try{
   await p.goto(pathToFileURL(base+'/Hall/index.html').href)
   await p.waitForSelector('body.walk canvas[data-exhibits="14"][data-hd="x01"]',{timeout:120000});await snap('entrance')
   await p.keyboard.press('g')
   for(const [i,key] of [[13,'rb14d'],[12,'rb14']]){
     await p.click('[data-car-no="'+i+'"]')
     await p.waitForSelector('body.walk canvas[data-hd="'+key+'"]',{timeout:90000});await snap(key+'-walk')
     await p.keyboard.press('e');await p.waitForFunction(k=>location.hash==='#'+k,key);await snap(key+'-inspect')
     await p.keyboard.press('5');await snap(key+'-cockpit')
     await p.keyboard.press('Escape');await p.waitForSelector('body.walk')
     if(i===13)await p.keyboard.press('g')
   }
   assert.equal(errors.length,0)
 }finally{
   console.log(JSON.stringify({states,errors}));fs.writeFileSync(out+'/report.json',JSON.stringify({states,errors},null,2));await b.close()
 }
})().catch(e=>{console.error(e);process.exit(1)})
