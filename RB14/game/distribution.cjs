/* Validate the file:// report or the packaged Garage and Hall, offline.
 * VD_ROOT points at a completely extracted Play/RB14.zip. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('playwright');
const project=path.resolve(__dirname,'../..');
const report=process.argv.includes('--report');
const base=report?project:path.resolve(process.env.VD_ROOT||path.join(project,'RB14/work/game/unpacked'));
const out=path.resolve(process.env.VD_SHOTS||path.join(project,'RB14/work/game/distribution'));
const result=process.env.VD_REPORT||path.join(project,'RB14/checks/game/',report?'report-browser.json':'archive-gallery.json');
const snapshots=[],errors=[];
const log={offline:true,views:snapshots,errors};
fs.mkdirSync(out,{recursive:true});
const url=ref=>pathToFileURL(path.join(base,ref)).href;
function verifyLink(href){
 const route=new URL(href);
 assert.equal(route.protocol,'file:',route.href);
 const file=fileURLToPath(route);
 assert(file.startsWith(base+path.sep)&&fs.statSync(file).isFile(),href)
}
async function screen(p,name){
 await p.screenshot({path:path.join(out,name+'.jpg'),quality:92,timeout:40000});
 snapshots.push(name)
}
async function links(p){
 const values=await p.locator('a[href]').evaluateAll(all=>all.filter(a=>!a.hidden).map(a=>a.href));
 for(const href of values)verifyLink(href)
}
async function verifyReport(p){
 await p.goto(url('RB14/game/report.html'));
 const screenshot=async selector=>p.locator(selector).evaluate(async img=>{await img.decode();return img.naturalWidth});
 const cols=await p.locator('#counts tr').count();assert(cols>=8);
 const opened=new Set();
 for(const car of ['rb14d','rb14']){
   await p.locator('[data-car="'+car+'"]').click();
   await screenshot('#preview');
   if(car==='rb14d')await screen(p,'report-home');
   assert((await p.locator('#goRace').getAttribute('href')).endsWith('#'+car+'-race'));
   await Promise.all(['#open','#closed'].map(screenshot));
   for(let i=0;i<4;i++){
     await p.locator('#tabs button').nth(i).click();
     const n=await p.locator('#shots button').count();
     for(let j=0;j<n;j++){
       await p.locator('#shots button').nth(j).click();
       assert(await screenshot('#preview')>=1280);
       const href=await p.locator('#lightbox').getAttribute('href');
       assert(href.includes(car+'-'));
       opened.add(href)
     }
   }
   await links(p);
   await p.locator('#position').focus();
   for(const [key,expected] of [['Home','0%'],['End','100%']]){
     await p.keyboard.press(key);
     assert.equal(await p.locator('#compare').evaluate(el=>el.style.getPropertyValue('--pos')),expected)
   }
   await p.locator('#position').evaluate(el=>{el.value=48;el.dispatchEvent(new Event('input'))});
 }
 log.vehicleImages=opened.size;
 assert.equal(opened.size,56);
 log.events=await p.locator('#events button').count();
 for(let i=0;i<log.events;i++){
   await p.locator('#events button').nth(i).click();
   assert(await screenshot('#event')>=1280);
   assert.equal(await p.locator('#finish div').count(),2)
 }
 log.traces=[];
 const n=await p.locator('#traces button').count();
 if(!process.argv.includes('--preview'))assert(n>=3);
 for(let i=0;i<n;i++){
   await p.locator('#traces button').nth(i).click();
   await p.locator('#worst').click();
   const low=(await p.locator('#lowest').innerText()).trim();
   assert((await p.locator('#sample').innerText()).includes(low));
   await p.locator('#cursor').focus();await p.keyboard.press('Home');
   const left=await p.locator('#sample').innerText();
   await p.keyboard.press('ArrowRight');
   assert.notEqual(left,await p.locator('#sample').innerText());
   await p.keyboard.press('End');
   await p.locator('#worst').click();
   await links(p);
   log.traces.push({name:await p.locator('#traces button').nth(i).innerText(),low});
 }
 log.layout=[];
 for(const [width,height] of [[1440,900],[1024,768],[844,390],[390,844],[360,768],[320,650]]){
   await p.setViewportSize({width,height});
   await p.waitForTimeout(120);
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow '+width);
   log.layout.push([width,height]);
   if(width===1440||width===390){
     if(n){
       await p.locator('#timing').scrollIntoViewIfNeeded();
       await screen(p,'report-fine-'+width)
     }
     await p.evaluate(()=>scrollTo(0,0));await screen(p,'report-'+width)
   }
 }
}
async function gallery(p){
 const cars=JSON.parse(fs.readFileSync(path.join(project,'Hall/src/collection.json'),'utf8'));
 assert.equal(cars.length,14);
 await p.goto(url('Garage/index.html'));
 const menu=await p.locator('article').evaluateAll(all=>all.map(el=>({
   car:el.querySelector('.drive').dataset.car,name:el.querySelector('h2').innerText,
   img:el.querySelector('img').naturalWidth,links:[...el.querySelectorAll('section a')].map(a=>a.getAttribute('href'))
 })));
 assert(menu.every(item=>item.img>0));
 log.garage=menu.map(item=>item.car);
 for(const key of ['rb14d','rb14']){
    const item=menu.find(s=>s.car===key);
    assert(item.name.includes(key==='rb14d'?'Disruptobull':'33'));
    assert.deepEqual(item.links,['../index.html#'+key+'-studio','../index.html#'+key+'-inspect','../index.html#'+key]);
 }
 assert.equal(await p.locator('a[href="../RB14/sources.html"]').count(),1);
 await links(p);
 await p.locator('article:has([data-car="rb14d"])').scrollIntoViewIfNeeded();
 await screen(p,'archive-garage');
 await p.locator('#kar').click();
 await p.waitForSelector('body.kar');
 await links(p);
 for(const key of ['rb14d','rb14'])assert.equal(await p.locator('[data-car="'+key+'"]').getAttribute('href'),'../Play/Karussell.html#'+key);
 await p.locator('#vale').click();
 await p.waitForSelector('body:not(.kar)');
 await p.locator('a.hallDoor').click();
 const idle=async tag=>p.waitForSelector('body.walk #world[data-exhibits="14"][data-hd="'+tag+'"]',{timeout:120000});
 await idle('x01');
 await p.locator('#catalog').click();
 const cards=p.locator('#panel [data-car]');
 log.hall=await cards.count();
 assert.equal(log.hall,14);
 await cards.evaluateAll(async all=>{for(const b of all)await b.querySelector('img').decode()});
 await screen(p,'archive-catalog');
 log.photo=[];log.hd=[];
 for(const key of ['rb14d','rb14']){
   if(key==='rb14')await p.locator('#catalog').click();
   const index=cars.findIndex(c=>c.key===key),label=cars[index].name;
   await p.locator('[data-car="'+index+'"]').click();
   await idle(key);
   await p.keyboard.press('e');
   await p.waitForFunction(k=>location.hash==='#'+k,key);
   assert.equal(await p.locator('#title').innerText(),label);
   await p.waitForTimeout(360);
   log.hd.push(key);
   await screen(p,'archive-show-'+key);
   await p.locator('#details').click();
   assert((await p.locator('#panel').textContent()).includes(key==='rb14d'?'Daniel Ricciardo':'Max Verstappen'));
   await p.keyboard.press('Escape');
   await p.keyboard.press('p');
   for(const [n,view] of ['portrait','front','tail','plan','cockpit','wing'].entries()){
      if(n)await p.keyboard.press(String(n+1));
      const target=key+'_'+view+'.webp';
      await p.waitForFunction(file=>{
         const img=document.querySelector('#picture');
         return !document.querySelector('#print').hidden&&img.src.endsWith(file)&&img.complete&&img.naturalWidth>0
      },target);
      const size=await p.locator('#picture').evaluate(img=>[img.naturalWidth,img.naturalHeight]);
      assert(size[0]>=1920);
      log.photo.push({target,size})
   }
   await p.keyboard.press('Escape');
   await p.waitForFunction(()=>location.hash==='#photo-Hall');
   await p.keyboard.press('Escape');await p.waitForSelector('body.walk')
 }
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,
   args:report?[]:['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]});
 try{
   const p=await browser.newPage({offline:true,viewport:{width:1440,height:900}});
   p.setDefaultTimeout(90000);
   p.on('pageerror',e=>{errors.push(e.message.slice(0,380));console.error(errors.at(-1))});
   p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,400));console.error(errors.at(-1))}});
   p.on('request',r=>{if(!/^(file|blob|data|about):/.test(r.url()))errors.push(r.url().slice(0,160))});
   p.on('requestfailed',r=>{if(r.failure()?.errorText!=='net::ERR_ABORTED')errors.push('Missing '+r.url().slice(-100))});
   if(report)await verifyReport(p);else await gallery(p);
   assert.deepEqual(errors,[]);console.log(log);
   fs.writeFileSync(result,JSON.stringify(log,null,2)+'\n')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
