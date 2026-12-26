// Codex · 2026-12-26。使用旧通用加载器复拍，保留改动前已拍摄的原版证据。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict')
const base=path.resolve(__dirname,'..'),top=path.dirname(base),entry=path.resolve(process.argv[2]||path.join(top,'index.html'))
const target=path.join(base,'work/baseline-replay')
const shots=['Hero','Left','ThreeQuarter','Front','Wheel','Intake','Helmet','Cockpit','Tail','Side','Above','Wing','Diffuser','Right']
;(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader']})
 try{
  const p=await browser.newPage({viewport:{width:1600,height:900},offline:true}),errors=[],loaded=[]
  p.setDefaultTimeout(85000)
  p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)})
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,320))})
  p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url());else if(r.url().includes('mercedes_w14'))loaded.push(r.url())})
  await p.goto(pathToFileURL(entry).href+(process.argv.includes('--before')?'#w14-inspect':'#w14-original'))
  await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&!document.body.innerText.includes('LOADING')&&document.body.innerText.includes('W14'))
  assert.ok(loaded.some(u=>u.endsWith('/mercedes_w14.js')),JSON.stringify(loaded))
  await p.keyboard.press('h')
  fs.mkdirSync(target,{recursive:true})
  for(const [i,name] of shots.entries()){
   if(i)await p.keyboard.press('c')
   await p.waitForTimeout(1350)
   await p.screenshot({path:path.join(target,'Original'+name+'.jpg'),quality:96})
   console.log(i,name)
  }
  console.log(loaded,errors)
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
