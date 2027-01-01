'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url');
const root=path.resolve(process.env.VD_ROOT||path.join(__dirname,'../..'));
const target=path.join(root,'Play/Karussell.html');
const shots=path.resolve(process.env.VD_SHOTS||path.join(root,'RB14/previews/game'));
const checks=path.resolve(process.env.VD_REPORT||path.join(root,'RB14/checks/game/karussell.json'));
fs.mkdirSync(shots,{recursive:true});fs.mkdirSync(path.dirname(checks),{recursive:true});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]});
 const records=[];
 try{
  for(const id of ['rb14d','rb14','rb22']){
   const p=await browser.newPage({offline:true,viewport:{width:1366,height:768}}),errors=[];
   p.on('pageerror',e=>{errors.push(e.message);console.error(e.message.slice(0,500))});
   p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,540));errors.push(m.text().slice(0,240))}});
   p.on('request',r=>{if(!/^(file|blob|data|about):/.test(r.url()))errors.push(r.url().slice(0,120))});
   await p.goto(pathToFileURL(target).href+'#'+id+'-chase',{timeout:60000});
   await p.waitForFunction(()=>!document.querySelector('#vd-loading')||!document.querySelector('#loadFail')?.hidden,undefined,{timeout:75000});
   assert.deepEqual(errors,[]);
   if(await p.locator('#loadFail').isVisible())throw Error(await p.locator('#loadInfo').innerText());
   const name=await p.locator('#carName').innerText();
   assert(name.includes(id==='rb14d'?'Disruptobull':id==='rb14'?'RB14':'RB22'));
   await p.keyboard.down('w');await p.waitForFunction(()=>+document.querySelector('#speed').innerText>18);
   await p.keyboard.up('w');await p.keyboard.press('c');
   await p.waitForFunction(()=>document.querySelector('#camName').innerText==='驾驶舱');
   await p.waitForTimeout(240);
   if(id!=='rb22')await p.screenshot({path:path.join(shots,id+'-karussell.jpg'),quality:93});
   const speed=Number(await p.locator('#speed').innerText());
   await p.keyboard.press('Escape');await p.waitForSelector('#sheet:visible');
   const back=await p.locator('a[href*="index.html#'+id+'"]').count();
   await p.locator('button[data-do=cars]').click();
   const flags=await p.locator('[data-do^="car:"]').evaluateAll(nodes=>nodes.map(n=>n.dataset.do));
   assert(back>=1&&flags.includes('car:rb14d')&&flags.includes('car:rb14'));
   assert.deepEqual(errors,[]);
   records.push({id,name,speed,cars:flags.length,back,errors});console.log(records.at(-1));
   await p.close()
  }
  fs.writeFileSync(checks,JSON.stringify(records,null,2)+'\n')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
