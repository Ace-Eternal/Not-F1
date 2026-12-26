/* Exercise the real offline pages and controls, including the grid restored
   after leaving the forest. VD_SHOTS optionally saves browser captures. */
'use strict';
const {withGame}=require('./browser.cjs'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const dir=process.env.VD_SHOTS;
if(dir)fs.mkdirSync(dir,{recursive:true});
function controls(page){
 const press=k=>page.keyboard.press(k),visible=sel=>page.locator(sel).isVisible();
 const photo=async name=>{
   if(!dir)return;
   await page.screenshot({path:path.join(dir,name+'.jpg'),type:'jpeg',quality:97})
 };
 return {press,photo,visible}
}
const launchers=[
 ['Play/Grove.html','','RB20','grove'],['Play/Forest.html','','RB20','forest'],
 ['Play/Tyres.html','','RB20','tyre'],['index.html','#w11-tyre','W11','tyre'],
 ['index.html','#f97-tyre','F97','tyre'],['index.html','#mp421-tyre','MP4-21','tyre']
];
async function run(){
 for(const [entry,hash,car,mode] of launchers){
   await withGame({entry,hash,width:1536,height:864},async page=>{
     const {press,photo,visible}=controls(page);
     await page.waitForSelector('#vd-loading',{state:'detached'});
     await page.waitForFunction(()=>document.querySelector('#vd97 .model')?.textContent.trim());
     const name=await page.locator('#vd97 .model').textContent();
     assert(name.includes(car),name);
     const driver=()=>page.locator('#vd97 .go').waitFor({state:'visible',timeout:4500});
     if(mode==='grove'){
       const trail=page.locator('#vdTrail');
       await trail.waitFor();
       const label=()=>trail.locator('strong').textContent(),first=await label();
       await photo('grove');
       const camera=()=>page.evaluate(()=>document.querySelector('#race').getBoundingClientRect().width);
       assert(await camera()>0);
       await page.mouse.move(320,330);await page.mouse.down();await page.mouse.move(620,410,{steps:12});await page.mouse.up();
       await page.mouse.wheel(0,-240);await page.waitForTimeout(250);await photo('pan');
       await press('r');await press('h');assert(!await trail.isVisible());
       const seen=new Set();
       for(let j=0;j<8;j++){
         seen.add(await label());
         await page.waitForTimeout(135);await photo('station-'+(j+1));
         await press('c')
       }
       assert.equal(seen.size,8);assert.equal(first,await label());
       await page.mouse.click(214,419);assert(await trail.isVisible());
       for(const [width,height] of [[390,844],[320,650],[843,390],[1440,810]]){
         await page.setViewportSize({width,height});
         await trail.locator('[data-act="next"]').click();
         const problems=await trail.locator('button').evaluateAll(buttons=>buttons.filter(btn=>{
           const b=btn.getBoundingClientRect();
           return b.left<0||b.right>innerWidth||b.bottom>innerHeight||b.top<0||btn.scrollWidth>btn.clientWidth+1
         }).map(b=>b.textContent));
         assert.deepEqual(problems,[]);await photo('layout-'+width)
       }
       await press('o');await trail.waitFor({state:'detached'});await page.waitForTimeout(240);
       assert(!await visible('#vd97 .go'));await photo('from-grove');await press('o');await driver()
       for(const [width,height] of [[320,660],[844,390],[1080,620],[1536,864]]){
         await page.setViewportSize({width,height});await page.waitForTimeout(170);
         const ok=await page.locator('#vd97 .fieldShortcut').evaluateAll(buttons=>buttons.length===2&&buttons.every(b=>{
           const r=b.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
           return r.width>0&&r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&b.contains(hit)
         }));
         assert(ok,'Grid controls at '+width);
         await photo('grid-'+width)
       }
       await page.locator('#vd97 .trailEntry').click();await trail.waitFor();
       await press('Escape');await driver();
       await page.locator('#vd97 .tyreEntry').click();await page.locator('#vd97 .inspectBar').waitFor();
       await press('p');await driver();
       await press('n');await trail.waitFor();await press('Escape');await driver();
       await press('y');await page.locator('#vd97 .inspectBar').waitFor();await press('p');await driver();
     }else if(mode==='forest'){
       assert(!await visible('#vd97 .go'));await photo('forest');
       await press('c');await page.waitForTimeout(880);await photo('forest-driver');
       await press('o');await driver()
     }else{
       assert(await visible('#vd97 .inspectBar'));await photo(car+'-entry');await press('h');
       for(let j=0;j<3;j++){
         if(j)await press('c');
         await page.waitForTimeout(j?1220:180);
         await photo(car+'-'+j)
       }
       await press('h');await press('p');await driver();assert(!await visible('#vd97 .inspectBar'))
     }
     assert.equal(await page.evaluate(()=>localStorage.getItem('vale-dourado.1997.garage')),null);
     const flags=await page.evaluate(()=>{
       const gl=document.getElementById('race').getContext('webgl2');
       return [gl.getError(),gl.isContextLost()]
     });
     assert.deepEqual(flags,[0,false]);
     console.log(car,mode,'offline use and return to the grid OK')
   })
 }
}
run().catch(err=>{console.error(err);process.exitCode=1})
