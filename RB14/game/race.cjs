/* Advance full 120 Hz formation and race laps with the project keyboard driver.
 * Only the painting schedule and random seed are controlled for photography.
 * Performance is measured separately by check_fine_gp.cjs using the real RAF.
 */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(process.env.VD_ROOT||path.join(__dirname,'../..'));
const {edit,withGame}=require(path.join(root,'Circuit/source/browser.cjs'));
const {keyboard}=require(path.join(root,'Circuit/source/check_grandprix.cjs'));
const shots=path.resolve(process.env.VD_SHOTS||path.join(root,'RB14/previews/game'));
const log=path.join(root,'RB14/checks/game/race.json');
const line=['rb14d','rb14','rb22','sf26','w11'];
function observe(keyboard){
 let event,driver;
 options.music=false;options.sound=false;
 window.vdTool=(phase,seconds)=>{
   const gp=grandPrix;
   if(gp&&gp!==event){event=gp;driver=keyboard(gp,{sample,trackLength,gpRoute,makeDriver})}
   if(gp&&phase){
     for(let n=0;n<120*380&&gp.phase!=='results';n++){
       if(gp.phase===phase&&(phase==='lights'?gp.lights===seconds:phase==='race'?gp.time>=seconds:gp.age>=seconds))break;
       gp.step(1/120,gp.spectating?held:driver());clock+=1/120
     }
   }
   snap=dirty=true;paint(1/60);
   const gl=renderer.getContext();
   if(gl.getError()||gl.isContextLost())throw Error('Unable to render race');
   if(!gp)return {car:carKeys[selection],paused:options.paused};
   const roots=scene.children.filter(m=>m.isGroup&&m.name.startsWith('GP · '));
   const identity=node=>{
     const materials=new Set();
     node.traverse(m=>{if(m.isMesh)materials.add(m.material.name)});
     const camo=[...materials].some(n=>n?.startsWith('Disruptobull'));
     return {name:node.name,camo,race:materials.has('Racing blue'),
       helmet:materials.has('RB14 helmet'),lcd:[...materials].find(n=>n?.includes('LCD')),
       position:node.position.toArray(),visible:node.visible}
   };
   return {phase:gp.phase,age:gp.age,time:gp.time,lights:gp.lights,
    parked:gp.field.filter(a=>a.parked).length,view:options.view,spectator:gp.spectating,
    auto:gp.auto,id:carKeys[selection],car:identity(car.root),opponents:roots.map(identity),
    field:gp.field.map(a=>a.model),finish:gp.order.map(a=>({id:a.model,tour:a.tour,best:a.sessionBest,finish:a.finish})),
    drs:gp.field.map(a=>a.p.drs||0)}
 };
 paint(0)
}
async function main(){
 fs.mkdirSync(shots,{recursive:true});fs.mkdirSync(path.dirname(log),{recursive:true});
 const history=[];
 await withGame({width:Number(process.env.VD_WIDTH||1920),height:Number(process.env.VD_HEIGHT||1080),hash:'#race',
  init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
  modify:s=>edit(edit(s,'makeGrandPrix(entries,laps,Math.floor(Math.random()*0x7fffffff))','makeGrandPrix(entries,laps,42)'),
    'tick(0);','('+observe.toString()+')('+keyboard.toString()+');')},async p=>{
   await p.waitForFunction(()=>!!window.vdTool,undefined,{timeout:90000});
   const click=query=>p.locator(query).click({timeout:20000});
   const choose=(query,v)=>p.selectOption(query,String(v),{timeout:20000});
   const slot=(i,k,v)=>choose('[data-pos="'+i+'"] [data-key="'+k+'"]',v);
   const photo=name=>p.screenshot({path:path.join(shots,'race-'+name+'.jpg'),quality:96});
   const start=async()=>{
     await click('.gpStart');
     await p.locator('#gpPanel').waitFor({state:'hidden',timeout:120000})
   };
   const read=async(name,phase,seconds)=>{
     const state=await p.evaluate(([a,b])=>vdTool(a,b),[phase,seconds]);
     assert.deepEqual(state.field,line);
     if(phase)assert.equal(state.phase,phase);
     console.log(name,state.id,state.view,state.phase,state.time.toFixed(2));
     history.push({name,...state});
     if(name)await photo(name);
     return state
   };
   await choose('#gpCount',5);await choose('#gpLaps',1);
   await click('[data-pos="1"] [data-do=position]');
   await slot(0,'driver',14);await slot(1,'driver',1);
   for(const [i,model] of line.entries())await slot(i,'model',model);
   await photo('setup');
   for(const [width,height] of [[390,844],[844,390],[1920,1080]]){
     await p.setViewportSize({width,height});
     await p.evaluate(()=>vdTool());
     assert(await p.evaluate(()=>{const panel=document.querySelector('#gpPanel');return panel.scrollWidth<=panel.clientWidth+1}))
   }
   await start();
   const grid=await read('start');
   assert.equal(grid.id,'rb14');assert.equal(grid.view,1);
   assert(grid.car.race&&!grid.car.camo&&grid.car.lcd.includes('VER 33')&&grid.car.helmet);
   assert(grid.opponents.some(a=>a.camo&&!a.race&&a.helmet&&a.lcd.includes('RIC 3')));
   await p.keyboard.press('c');await p.keyboard.press('c');
   const lights=await read('lights','lights',5);
   assert(lights.parked===5&&lights.lights===5);
   await p.keyboard.press('h');await read('pair','race',.85);
   await p.keyboard.press('c');await read('pair-cockpit','race',1.4);
   await p.keyboard.press('h');
   const finish=await read('result','results',0);
   assert(finish.finish.every(a=>a.finish>0&&a.best>0&&a.tour===1));
   await click('[data-do="setup"]');await click('[data-do="spectate"]');
   await click('[data-pos="1"] [data-do=position]');
   await start();
   const first=await read('tv-grid');
   assert(first.spectator&&first.id==='rb14');
   await p.keyboard.press('1');await p.keyboard.press('h');
   const no3=await read('tv-disruptobull','formation',1.95);
   assert(no3.id==='rb14d'&&no3.car.camo&&no3.opponents.some(a=>a.race));
   await p.keyboard.press('2');
   const no33=await read('tv-regular','formation',2.8);
   assert(no33.id==='rb14'&&no33.car.race&&no33.opponents.some(a=>a.camo));
   await p.keyboard.press('c');await read('air','race',1.8);
   await p.keyboard.press('c');await read('visor','race',3.0);
   await p.keyboard.press('c');await read('following','race',4.7);
   await p.keyboard.press('o');await p.keyboard.press('h');
   const tv=await read('tv-live','race',8);
   assert(tv.auto);
   const done=await read('tv-result','results',0);
   assert(done.finish.every(a=>a.finish>0&&a.best>0&&a.tour===1));
   await click('[data-do="exit"]');
   const after=await p.evaluate(()=>vdTool());assert.equal(after.car,'w11')
 });
 fs.writeFileSync(log,JSON.stringify(history,null,2)+'\n')
}
main().catch(e=>{console.error(e);process.exitCode=1})
