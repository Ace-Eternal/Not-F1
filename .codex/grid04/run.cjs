const fs=require('fs'),path=require('path'),{chromium}=require('../../Hall/src/node_modules/playwright')
;(async()=>{
const d=__dirname
const html=fs.readFileSync('index.html','utf8').replace('<head>','<head><base href="../../">').replace('tick(0);',()=>fs.readFileSync(d+'/take.js','utf8'))
fs.writeFileSync(d+'/shot.html',html)
const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--allow-file-access-from-files']})
try{
let p=await b.newPage({viewport:{width:768,height:322}})
p.on('pageerror',e=>console.log('ERROR',e.stack?.slice(0,420)));p.on('console',m=>{if(['log','error'].includes(m.type()))console.log(m.text().slice(0,500))})
await p.goto(require('url').pathToFileURL(d+'/shot.html').href,{timeout:180000})
await p.waitForFunction(()=>window.roll||window.err,null,{timeout:180000})
if(await p.evaluate(()=>window.err))return

for(let cycle=0;cycle<30;cycle++){
 const job=d+'/job.txt'
 for(let k=0;k<900&&!fs.existsSync(job);k++)await p.waitForTimeout(500)
 if(!fs.existsSync(job))break
 const spec=fs.readFileSync(job,'utf8').trim();fs.unlinkSync(job)
 if(spec==='end')break
 const run=spec.startsWith('run'),src=fs.readFileSync(d+'/frame.js','utf8')
 const list=run?Array.from({length:Math.round(Number(spec.split(" ")[1])*48)},(_,i)=>i/48):spec.split(' ').map(Number)
 for(let t of list){
 const data=await p.evaluate(([t,run,src])=>window.roll(t,run,src),[t,run,src])
 fs.writeFileSync(d+'/'+(run?'f':'q')+String(Math.round(t*48)).padStart(4,'0')+'.jpg',Buffer.from(data.split(',')[1],'base64'))
 if(t%1===0)console.log(t)
 }
 console.log('done',spec)
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

