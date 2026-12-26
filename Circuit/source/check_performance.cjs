/* Exercise the actual graphics selector and measure requestAnimationFrame
   intervals in the offline game. The simulation always uses its own clock. */
'use strict';
const {withGame}=require('./browser.cjs');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const width=+(process.env.VD_WIDTH||1512),height=+(process.env.VD_HEIGHT||945);
const entry=process.argv[2]?path.relative(path.resolve(__dirname,'../..'),path.resolve(process.argv[2])):'index.html';
const duration=Number(process.env.VD_INTERVAL||7600);
async function measure(page){
 return page.evaluate(async duration=>{
   const canvas=document.querySelector('#race'),times=[],sizes=[];
   let begin=null,last=null;
   await new Promise(resolve=>{
     const capture=now=>{
       if(begin===null)begin=now;
       if(last!==null)times.push(now-last);
       last=now;
       if(canvas.width!==sizes.at(-1)?.[0])sizes.push([canvas.width,canvas.height]);
       if(now-begin<duration)requestAnimationFrame(capture);else resolve()
     };
     requestAnimationFrame(capture)
   });
   times.sort((a,b)=>a-b);
   const gl=canvas.getContext('webgl2');
   return {sizes,frames:times.length,fps:+(times.length*1000/(last-begin)).toFixed(1),
     p95ms:+times[Math.floor(times.length*.95)].toFixed(1),over24ms:times.filter(t=>t>24).length,
     lost:gl.isContextLost(),error:gl.getError()}
 },duration)
}
async function run(){
 await withGame({entry,hash:'#'+(process.env.VD_CAR||'rb20')+'-forest',width,height,deviceScaleFactor:+(process.env.VD_DPR||2)},async page=>{
   const key=k=>page.keyboard.press(k);
   await page.waitForSelector('#vd-loading',{state:'detached',timeout:60000});
   const shot=async name=>{
     if(!process.env.VD_SHOTS)return;
     fs.mkdirSync(process.env.VD_SHOTS,{recursive:true});
     await page.screenshot({path:path.join(process.env.VD_SHOTS,name+'.jpg'),quality:94})
   };
   for(const name of ['chase','cockpit']){
     if(name==='cockpit'){await key('c');await page.waitForTimeout(500)}
     const stats=await measure(page);console.log(name,JSON.stringify(stats));
     assert(stats.frames>1&&!stats.lost&&!stats.error);await shot(name)
   }
   if(process.env.VD_REFERENCE)return;
   const control=page.locator('#vd97 .graphics');
   const mode=async text=>page.waitForFunction(text=>document.querySelector('.graphics span')?.textContent===text,text,{timeout:4000});
   await mode('AUTO');
   await key('k');await mode('FAST');await page.waitForTimeout(450);await shot('fast');
   const dims=()=>page.evaluate(()=>document.querySelector('#race').width);
   const fast=await dims();
   await control.click();await mode('FINE');await page.waitForTimeout(430);
   const fine=await dims();assert(fine>=fast);
   await key('k');await mode('AUTO');
   await key('o');await page.locator('#vd97 .go').waitFor();
   await key('k');await mode('FAST');
   await key('y');await page.locator('#vd97 .inspectBar').waitFor();
   await page.waitForTimeout(330);assert.equal(await dims(),fine);await shot('tyre');
   await key('p');await page.locator('#vd97 .go').waitFor();
   await page.waitForTimeout(160);assert.equal(await dims(),fast);
   await key('n');await page.locator('#vdTrail').waitFor();
   await page.waitForTimeout(160);assert.equal(await dims(),fine);
   await key('Escape');await page.locator('#vd97 .go').waitFor();
   await page.reload({timeout:90000});await mode('FAST');
   await key('k');await mode('FINE');await key('k');await mode('AUTO');
   assert.deepEqual(await page.evaluate(()=>{const gl=document.querySelector('#race').getContext('webgl2');return [gl.isContextLost(),gl.getError()]}),[false,0]);
   console.log('Selector, stored preference, inspection, woodland and return to grid OK')
 })
}
run().catch(e=>{console.error(e);process.exitCode=1})
