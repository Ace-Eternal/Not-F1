// Codex · 2026-12-26。完全离线、不注入探针，实际入口与相机冒烟测试。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
const base=path.resolve(__dirname,'..'),top=path.dirname(base),entry=path.resolve(process.argv[2]||path.join(top,'index.html'))
const target=path.join(base,'work/game')
const shots=process.argv.slice(3).length?process.argv.slice(3):['inspect','studio','service','dashboard','cockpit']
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({viewport:{width:1600,height:900},offline:true}),errors=[],loaded=[]
  p.setDefaultTimeout(85000)
  p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)})
  p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,2200));errors.push(m.text().slice(0,320))}})
  p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url());else if(r.url().includes('mercedes_w14'))loaded.push(r.url())})
  fs.mkdirSync(target,{recursive:true})
  for(const name of shots){
   loaded.length=0
   const asset=name==='original'?'mercedes_w14.js':'mercedes_w14_detail.js'
   const uri=pathToFileURL(entry).href+(entry.endsWith('W14.html')?'#'+name:'#w14-'+name)
   console.log('open',uri)
   await p.goto('about:blank')
   await p.goto(uri,{timeout:120000,waitUntil:'domcontentloaded'}).catch(e=>{if(!e.message.includes('interrupted'))throw e})
   await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.querySelector('#vd97')&&!document.body.innerText.includes('LOADING')&&document.body.innerText.includes('W14'))
   assert.ok(loaded.some(u=>u.endsWith('/'+asset)),JSON.stringify(loaded))
   if(name!=='cockpit')await p.keyboard.press('h')
   await p.waitForTimeout(1400)
   const info=await p.evaluate(()=>({title:document.title,hash:location.hash,canvas:!!document.querySelector('canvas'),w14:document.body.innerText.slice(0,145)}))
   console.log('ready',JSON.stringify(info))
   await p.screenshot({path:path.join(target,'Entry-'+name+'.jpg'),quality:96})
   if(errors.length)break
  }
  console.log(loaded,errors)
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
