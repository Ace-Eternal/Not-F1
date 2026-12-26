/* Exercise the unmodified offline HTML with actual keyboard events. */
'use strict';
const assert=require('node:assert/strict');
const {withGame}=require('../../Circuit/source/browser.cjs');
const entry=process.argv[2]||'index.html';
const hash=process.argv[2]?'':'#mp421-inspect';
const check=async page=>{
 const key=k=>page.keyboard.press(k);
 const get=name=>page.locator('#vd97 .'+name);
 const wait=async fn=>page.waitForFunction(fn,null,{timeout:60000});
 const vehicle=async model=>page.waitForFunction(m=>document.querySelector('#vd97 .model')?.textContent.includes(m),model,{timeout:60000});
 await wait(()=>!document.getElementById('vd-loading'));
 await vehicle('MP4-21');
 if(!hash)await key('p');
 await get('inspectBar').waitFor({state:'visible'});
 assert(!await get('wingHelp').isVisible());
 assert(!await get('hybrid').isVisible());
 await page.mouse.move(740,404);await page.mouse.down();await page.mouse.move(505,377,{steps:6});await page.mouse.up();
 await page.mouse.wheel(0,-168);
 for(let i=0;i<27;i++){await key('c');await page.waitForTimeout(110)}
 for(const [width,height] of [[320,640],[390,844],[844,390],[1440,810]]){
   await page.setViewportSize({width,height});await page.waitForTimeout(230);
   assert(await page.locator('.inspectBar button:visible').evaluateAll(list=>list.length>=3&&list.every(el=>{
     const r=el.getBoundingClientRect();
     return r.left>=-.1&&r.top>=-.1&&r.right<=innerWidth+.1&&r.bottom<=innerHeight+.1
   })),width+' x '+height)
 }
 await key('p');await key('Escape');
 assert(!await get('drsControl').isVisible());
 await key('Escape');await key('c');await page.waitForTimeout(800);
 await page.keyboard.down('z');await page.keyboard.down('q');await page.waitForTimeout(850);
 await page.keyboard.up('q');await page.keyboard.up('z');
 await key('c');await key('c');
 for(const name of ['VELOCE','SERRA','F97','W11','RB20','MP4-21']){
   await key('v');await vehicle(name);await page.waitForTimeout(180);
 }
 assert.equal(new URL(page.url()).hash,'');
 console.log('27 inspection views, cockpit and six-car selection OK');
 await key('o');await page.waitForTimeout(2200);await key('o');
 await key('r');await page.keyboard.down('w');await page.waitForTimeout(1660);await page.keyboard.up('w');
 await key('Escape');assert(!await get('drsControl').isVisible());
 await page.reload({timeout:90000});await vehicle('MP4-21');
 await wait(()=>!document.getElementById('vd-loading'));
 assert(await get('swap').isVisible());
 console.log('Demo, return, throttle and selection after reload OK')
};
withGame({hash,entry},check).catch(e=>{console.error(e);process.exitCode=1})
