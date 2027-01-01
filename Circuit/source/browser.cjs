/* Local-only harness for the circuit exporter, driving film and regression checks.
   Each run instruments an ephemeral copy of the standalone document. */
'use strict';
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'../..'),pageSource=()=>fs.readFileSync(path.join(root,'index.html'),'utf8');
function edit(src,mark,replacement){
  const start=src.indexOf(mark);
  if(start<0||src.indexOf(mark,start+1)>=0)throw new Error('No unique slot for '+mark.slice(0,54));
  return src.slice(0,start)+replacement+src.slice(start+mark.length)
}
async function withGame({width=1440,height=810,modify,hash='#cockpit',init,entry,deviceScaleFactor=1},run){
 const executablePath=process.env.W11_CHROMIUM||process.env.VD_CHROMIUM||undefined;
 const args=['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist'];
 if(process.platform==='darwin')args.push('--use-angle=metal');
 const browser=await chromium.launch({executablePath,args});
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ValeDourado-')),errors=[];
 try{
   const context=await browser.newContext({viewport:{width,height},deviceScaleFactor,offline:true});
   const page=await context.newPage();
   page.on('pageerror',e=>{errors.push(e.message.slice(-700));console.error('Browser',e.message.slice(-700))});
   page.on('console',m=>{
     if(m.type()==='error'){console.error(m.text().slice(-1600));errors.push(m.text().slice(-560))}
   });
   page.on('request',r=>{if(!/^(file|data|blob|about):/.test(r.url()))errors.push('Unexpected network request '+r.url().slice(0,82))});
   if(init)await page.addInitScript(init);
   let file=path.join(root,entry||'index.html');
   if(modify){
     file=path.join(dir,'index.html');
     fs.writeFileSync(file,modify(pageSource()));
     // The current garage resolves its optional models relative to the page.
     // Keep instrumented copies offline without duplicating the model files.
     const data=path.join(root,'Garage/data');
     if(fs.existsSync(data)){
       fs.mkdirSync(path.join(dir,'Garage'));
       fs.symlinkSync(data,path.join(dir,'Garage/data'),'junction')
     }
   }
   await page.goto(pathToFileURL(file).href+hash,{timeout:90000});
   await page.waitForFunction(()=>document.getElementById('vd97')||window.vdTool,undefined,{timeout:60000});
   const result=await run(page);
   if(errors.length)throw Error(errors.join('\n'));
   return result;
 }finally{
   await browser.close();fs.rmSync(dir,{recursive:true,force:true})
 }
}
module.exports={edit,withGame,pageSource,root};
