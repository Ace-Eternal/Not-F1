/* Exercise the offline edition. Only the frame scheduler is replaced for
   reproducible screenshots; driving uses normal W/A/S/D/Shift inputs. */
'use strict';
const {edit,withGame}=require('./browser.cjs'),{keyboard}=require('./check_grandprix.cjs');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const dir=process.env.VD_SHOTS;
if(dir)fs.mkdirSync(dir,{recursive:true});
function instrument(keyboard){
 let last,drive;
 options.sound=false;
 window.vdTool=(op,n)=>{
   const gp=grandPrix;
   if(gp&&gp!==last){
     drive=keyboard(gp,{sample,trackLength,gpRoute,makeDriver});last=gp
   }
   const remaining=()=>trackLength+gp.me.slot.s-gp.me.s;
   if(gp)for(let i=0;i<120*300&&!options.paused;i++){
     if(!op||op==='grid'&&remaining()<n||op==='lights'&&gp.phase==='lights'&&gp.lights===n||
        op==='parked'&&gp.me.parked||op==='race'&&gp.phase==='race'&&gp.time>=n||gp.phase==='results')break;
     gp.step(1/120,drive());clock+=1/120
   }
   snap=true;paint(1/60);
   const gl=renderer.getContext();
   if(gl.isContextLost()||gl.getError())throw Error('WebGL failure');
   if(!gp)return {car:carKeys[selection],started:state.started,paused:options.paused};
   const rivals=scene.children.filter(o=>o.name.startsWith('GP · ')&&!o.name.includes('guide'));
   const boxes=rivals.map(o=>{const b=new THREE.Box3().setFromObject(o);return b.getSize(vec()).toArray()});
   return {stage:gp.phase,age:gp.age,lights:gp.lights,parked:gp.field.filter(a=>a.parked).length,
     car:carKeys[selection],time:gp.time,paused:options.paused,s:state.s,left:remaining(),boxes,
     view:options.view,places:gp.order.map(a=>[a.driver,a.finish,a.tour]),slots:gp.field.map(a=>a.model)}
 };
 paint(0)
}
async function run(){
 await withGame({width:1440,height:900,hash:'#race',modify:s=>edit(s,'tick(0);','('+instrument.toString()+')('+keyboard.toString()+')')},async page=>{
   await page.waitForFunction(()=>!!window.vdTool);
   const snapshot=(op,n)=>page.evaluate(([op,n])=>vdTool(op,n),[op,n]);
   const key=k=>page.keyboard.press(k),click=s=>page.locator(s).click({timeout:5000});
   const start=async()=>{
     await click('.gpStart');
     await page.locator('#gpPanel').waitFor({state:'hidden',timeout:90000})
   };
   const select=(s,v)=>page.selectOption(s,String(v),{timeout:5000});
   const photo=async name=>{if(dir)await page.screenshot({path:path.join(dir,name+'.jpg'),quality:94})};
   const display=async(name,op,n)=>{
     const r=await snapshot(op,n);await photo(name);
     console.log(name,r.stage,r.lights,r.parked,r.left?.toFixed(1),r.time?.toFixed(1));return r
   };
   for(const [width,height] of [[390,844],[844,390],[1440,900]]){
     await page.setViewportSize({width,height});await snapshot();
     const widthDiff=await page.evaluate(()=>{const panel=document.querySelector('#gpPanel');return panel.scrollWidth-panel.clientWidth});
     assert(widthDiff<=1,'Menu overflow '+widthDiff);
     await photo('menu-'+width)
   }
   await select('#gpCount',2);await click('[data-pos="0"] [data-do="position"]');
   await select('[data-pos="0"] [data-key="driver"]',5);
   await select('[data-pos="1"] [data-key="model"]','w11');
   await select('#gpLaps',1);await start();
   const two=await snapshot();
   assert.deepEqual(two.slots,['w11','w11']);assert.equal(two.places[0][0],5);
   assert.equal(two.boxes.length,1);assert(two.boxes[0][2]>5);
   await key('j');await snapshot();await select('#gpCount',5);
   await click('[data-pos="2"] [data-do="position"]');
   const other=await page.locator('.gpModel option[value=f97]').count()?'f97':'x01';
   for(const [i,model] of ['rb20','mp421','w11',other,'w11'].entries())
     await select('[data-pos="'+i+'"] [data-key="model"]',model);
   await start();
   const grid=await display('grid');
   assert.equal(grid.stage,'ready');assert.equal(grid.view,1);assert.equal(grid.boxes.length,4);
   assert(grid.boxes.every(b=>b[0]>1.5&&b[1]>.8&&b[2]>4));
   await key('o');await key('v');await key('b');assert.equal((await snapshot()).stage,'ready');
   await key('c');await display('bank');await key('c');await display('formation','grid',2390);
   await key('c');await display('approach','grid',51);await display('parking','grid',6);
   const stopped=await display('waiting','parked');assert(stopped.parked<5);
   for(let i=0;i<=5;i++){
     const red=await display('lamp-'+i,'lights',i);
     assert.equal(red.parked,5);assert.equal(red.stage,'lights');assert.equal(red.lights,i);
     assert.equal(await page.locator('.gpLights .on').count(),i);
     if(i===3){
       await key('Escape');const paused=await snapshot('race',1);assert.equal(paused.age,red.age);assert(paused.paused);
       await key('Escape')
     }
   }
   const go=await display('launch','race',.6);assert.equal(go.lights,0);assert.equal(go.stage,'race');
   await key('c');await key('c');await display('straight','race',5.4);
   await display('turn','race',10);
   const result=await display('results','results');assert.equal(result.stage,'results');
   assert(result.places.every((b,i)=>b[1]>0&&b[2]===1&&(!i||b[1]>=result.places[i-1][1])));
   assert.equal(await page.locator('.gpResult.mine').count(),1);
   await start();assert.equal((await snapshot()).stage,'ready');
   await key('Escape');await snapshot();await click('.gpExit + .gpExit');
   const home=await snapshot();assert(!home.paused&&!home.started);
   await key('j');assert(await page.locator('#gpPanel').isVisible());
   await key('Escape');await snapshot();assert(await page.locator('.gpEntry').isVisible());
   for(const car of ['rb20','mp421',other]){
     await key('j');await select('[data-pos="2"] [data-key="model"]',car);
     await start();const game=await display('seat-'+car);assert.equal(game.car,car);
     await key('Escape');await snapshot();await click('.gpExit + .gpExit');await snapshot()
   }
   console.log('Race setup, grid, cameras, manual lap, lights, pause, classification, rematch and solo return OK')
 })
}
run().catch(e=>{console.error(e);process.exitCode=1});
