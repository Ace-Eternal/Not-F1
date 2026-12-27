'use strict';
const {edit,withGame}=require('./browser.cjs'),assert=require('node:assert/strict'),path=require('node:path');
function instrument(){
 const direct=renderer.renderBufferDirect.bind(renderer);
 let casters=0;
 renderer.renderBufferDirect=(eye,world,geometry,material,mesh,group)=>{
   if(geometry.attributes.jointSlot&&mesh.layers.mask===(1<<6)){
     if(!material.isMeshDepthMaterial||!geometry.index?.count)throw Error('Invalid opponent shadow');
     casters++
   }
   return direct(eye,world,geometry,material,mesh,group)
 };
 window.vdTool=(seconds,until)=>{
   const gp=grandPrix;
   for(let i=0;i<seconds*120&&!options.paused&&gp.phase!==until&&gp.phase!=='results';i++){
     gp.step(1/120,held);clock+=1/120;
     if(i%30===0&&gp.spectating)raceUI.direct()
   }
   casters=0;paint(1/60);
   if(!gp)return null;
   const gl=renderer.getContext();
   if(gl.isContextLost()||gl.getError())throw Error('WebGL failed');
   if(state!==gp.me.p||carKeys[selection]!==gp.me.model)throw Error('Incorrect camera subject');
   if(gp.field.some(a=>a.model==='x01'&&a!==gp.me)){
     let actuators=0;
     for(const root of scene.children)if(root.name.startsWith('GP · ')){
       root.traverse(m=>{if(m.isMesh&&m.userData.independentTransform&&m.visible&&m.castShadow)actuators++})
     }
     if(actuators<2)throw Error('X01 rival lost moving actuator or its shadow')
   }
   return {phase:gp.phase,seat:gp.me.index+1,auto:gp.auto,view:options.view,age:gp.age,time:gp.time,lights:gp.lights,casters,
     players:gp.field.filter(a=>a.player).length,order:gp.order.map(a=>a.finish),
     parked:gp.field.filter(a=>a.parked).length,rivals:scene.children.filter(o=>o.name.startsWith('GP · ')&&!o.name.includes('guide')).length}
 };
 paint(0)
}
withGame({hash:'#spectate',width:1440,height:810,modify:s=>edit(s,'tick(0);','('+instrument.toString()+')()')},async page=>{
 const key=k=>page.keyboard.press(k),click=s=>page.locator(s).click({timeout:6000});
 const start=async()=>{
   await click('.gpStart');
   await page.locator('#gpPanel').waitFor({state:'hidden',timeout:90000})
 };
 const shot=async name=>{if(process.env.VD_SHOTS)await page.screenshot({path:path.join(process.env.VD_SHOTS,name+'.jpg'),quality:90})};
 const step=(s=0,until)=>page.evaluate(a=>vdTool(...a),[s,until]);
 await page.waitForFunction(()=>!!window.vdTool);
 await shot('setup');await page.selectOption('#gpLaps','1');
 // Exercise transitions between the sampled engines and both V10 rigs.
 const model='[data-pos="4"] [data-key=model]';
 if(await page.locator(model+' option[value=x01]').count())await page.selectOption(model,'x01');
 await start();let r=await step();assert(r.auto&&r.players===0&&r.rivals===4);
 assert(r.casters>=r.rivals,'Missing articulated opponent shadows on grid');
 await shot('grid');r=await step(5);assert.equal(r.phase,'formation');await shot('air');
 for(let i=1;i<=5;i++){
   await key(String(i));r=await step(.12);assert.equal(r.seat,i);assert(!r.auto);assert.equal(r.rivals,4);
   const seen=new Set();
   for(let k=0;k<4;k++){await key('c');r=await step(.2);seen.add(r.view)}
   assert.deepEqual(seen,new Set([0,1,2,4]))
 }
 await key('h');await step();assert(!await page.locator('.gpDesk').isVisible());await key('h');
 await key('Escape');const paused=await step(3);assert.equal(paused.age,r.age);await key('Escape');await key('o');
 r=await step(160,'lights');assert.equal(r.parked,5);assert(r.auto);
 r=await step(5);assert.equal(r.lights,5);await shot('lights');
 r=await step(4);assert.equal(r.phase,'race');await shot('start');
 const cuts=new Set();
 for(let i=0;i<10;i++){r=await step(5);cuts.add(r.seat+'-'+r.view)}
 assert(cuts.size>2);
 r=await step(200);assert.equal(r.phase,'results');assert(r.order.every(t=>t>0));await shot('results');
 await click('[data-do=setup]');await click('[data-do=drive]');await start();
 r=await step(4);assert.equal(r.players,1);assert.equal(r.phase,'ready');
 console.log('Verified all seats, lenses, auto cuts, lights, classification, return to manual',cuts)
}).catch(e=>{console.error(e);process.exitCode=1})
