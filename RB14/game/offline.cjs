/* Black-box verification of a detached HTML or an unpacked ZIP. No
 * instrumentation is inserted into the delivered game. Measure the whole
 * browser process tree, including the renderer and GPU subprocess.
 */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{execFileSync}=require('node:child_process');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'../..'),src=path.resolve(process.env.VD_ROOT||root);
const archive=process.env.VD_ARCHIVE==='1',variant=archive?'archive':'single';
const out=path.resolve(process.env.VD_SHOTS||path.join(root,'RB14/previews/game'));
const file=process.env.VD_REPORT||path.join(root,'RB14/checks/game/'+variant+'-browser.json');
const records=[];
function rss(pid){
 if(process.platform!=='darwin'&&process.platform!=='linux')return null;
 const rows=execFileSync('ps',['-axo','pid=,ppid=,rss='],{encoding:'utf8'}).trim().split('\n')
   .map(r=>r.trim().split(/\s+/g).map(Number));
 const seen=new Set([pid]);
 for(let i=0;i<6;i++)for(const [id,parent] of rows)if(seen.has(parent))seen.add(id);
 return Math.round(rows.reduce((sum,[id,,mem])=>sum+(seen.has(id)?mem:0),0)/1024)
}
async function run(model,alias){
 const key=model.toLowerCase(),other=key==='rb14d'?'rb14':'rb14d';
 const normal=key==='rb14',launcher=archive&&alias?(alias==='race'?'RB14-Race':'RB14-TV'):model;
 const entry=path.join(src,'Play',launcher+'.html');
 const temp=fs.mkdtempSync(path.join(root,'RB14/work/game/isolate-'));
 const html=archive?entry:path.join(temp,'one.html');
 if(!archive){
   try{fs.linkSync(entry,html)}catch{fs.copyFileSync(entry,html)}
   assert.deepEqual(fs.readdirSync(temp),['one.html'])
 }
 const server=await chromium.launchServer({executablePath:process.env.VD_CHROMIUM,
   args:['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]});
 const errors=[],files=[],record={model,alias,variant,errors},memory=[];
 if(archive)record.launcher=launcher+'.html';
 const pid=server.process().pid;
 let interval;
 try{
   const b=await chromium.connect(server.wsEndpoint());
   const c=await b.newContext({offline:true,viewport:{width:1366,height:768}});
   const p=await c.newPage();
   p.setDefaultTimeout(90000);
   p.on('pageerror',e=>{errors.push(e.message.slice(0,560));console.error(errors.at(-1))});
   p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,560));console.error(errors.at(-1))}});
   p.on('request',r=>{
     if(!/^(file|blob|data|about):/.test(r.url()))errors.push('Network '+r.url().slice(0,150));
     if(r.url().startsWith('file:'))files.push(r.url().split('#')[0])
   });
   const sample=()=>memory.push(rss(pid));
   const wait=(fn,arg,timeout=90000)=>p.waitForFunction(fn,arg,{timeout});
   const photo=name=>p.screenshot({path:path.join(out,key+'-'+variant+'-'+name+'.jpg'),quality:95});
   const start=Date.now();
   interval=setInterval(sample,430);
   await p.goto(pathToFileURL(html).href+(!archive&&alias?'#'+alias:''),{timeout:150000});
   record.loadMs=Date.now()-start;
   await wait(()=>!!document.querySelector('#vd97')&&!document.querySelector('#vd-loading'),null,150000);
   record.readyMs=Date.now()-start;
   record.url=new URL(p.url()).hash;
   record.car=(await p.locator('#vd97 .model').first().textContent()).trim();
   assert(record.car.includes(normal?'RB14 · 33':'DISRUPTOBULL · 3'),record.car);
   record.memoryAtGridMiB=rss(pid);record.startupPeakMiB=Math.max(...memory,record.memoryAtGridMiB);
   console.log(variant,key,alias||'studio',record.readyMs,record.memoryAtGridMiB,record.car);
   if(!alias){
     assert.equal(record.url,'#'+key+'-studio');
     await p.waitForTimeout(850);
     await photo('studio');
     await p.keyboard.press('p');await p.keyboard.press('c');
     await wait(()=>document.querySelector('#vd97 .inspectBar').hidden);
     if(archive){
       assert.equal(await p.locator('#vd97 .hallDoor').count(),1);
       assert.equal(await p.locator('#vd97 .broadcast .krEntry').count(),1)
     }else{
       assert.equal(await p.locator('#vd97 .hallDoor').count(),0);
       assert.equal(await p.locator('#vd97 .broadcast .krEntry').count(),0)
     }
     await p.keyboard.down('w');await p.keyboard.down('Shift');await p.keyboard.down('x');
     await wait(()=>document.querySelector('#vd97 .flap')?.textContent.includes('DRS OPEN'),null,35000);
     record.drs=true;
     await photo('drive');
     await p.keyboard.up('w');await p.keyboard.down('s');
     await wait(()=>!document.querySelector('#vd97 .flap').textContent.includes('OPEN'),null,10000);
     await p.keyboard.up('Shift');await p.keyboard.up('s');await p.keyboard.up('x');
     await p.keyboard.press('Escape');
     await p.locator('#vd97 .paused').waitFor({state:'visible'});
     if(!archive){
       const created=c.waitForEvent('page',{timeout:22000});
       await p.locator('#vd97 .legal').click();
       const page=await created;
       const txt=await page.locator('body').textContent();
       assert(txt.includes('Dave Love SketchFab')&&txt.includes('CC BY-NC-SA'));
       record.offlineCredits=true;
       await page.close()
     }
   }else{
     assert.equal(record.url,'#'+key+'-'+alias);
     const count=await p.locator('#gpCount').inputValue(),laps=await p.locator('#gpLaps').inputValue();
     const models=await p.locator('.gpModel').evaluateAll(rows=>rows.map(r=>r.value));
     const drivers=await p.locator('[data-key=driver]').evaluateAll(rows=>rows.map(r=>r.value));
     assert.equal(count,'2');assert.equal(laps,'1');assert.deepEqual(models,[key,other]);
     assert.deepEqual(drivers,normal?['1','14']:['14','1']);
     record.models=models;record.drivers=drivers;
     await photo(alias+'-setup');
     await p.locator('.gpStart').click();
     await p.locator('#gpPanel').waitFor({state:'hidden',timeout:120000});
     await p.waitForTimeout(400);
     if(alias==='spectate'){
       await p.keyboard.press('2');await wait(()=>document.querySelector('#vd97 .model')?.textContent.includes('33'));
       await p.keyboard.press('1');await wait(()=>document.querySelector('#vd97 .model')?.textContent.includes('DISRUPTOBULL'));
       record.cut=true
     }else{
       await p.keyboard.down('w');await p.waitForTimeout(1350);await p.keyboard.up('w')
     }
     await photo(alias)
   }
   sample();record.peakMiB=Math.max(...memory);record.localFiles=files.length;
   if(!archive)assert.deepEqual(files,[pathToFileURL(html).href]);
   assert.deepEqual(errors,[]);
   await b.close();
   records.push(record)
 }finally{
   clearInterval(interval);await server.close();fs.rmSync(temp,{recursive:true,force:true})
 }
}
(async()=>{
 for(const [model,alias] of [['RB14D',''],['RB14',''],[archive?'RB14D':'RB14','race'],['RB14D','spectate']]){
  await run(model,alias)
 }
 fs.writeFileSync(file,JSON.stringify(records,null,2)+'\n')
})().catch(e=>{console.error(e);process.exitCode=1})
