// Advance fixed steps between photos without bypassing pit controls.
'use strict';
const {withGame,edit,root}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function observe(){
 options.sound=options.music=false;
 window.vdTool=(phase,goal)=>{
   for(let i=0;phase&&i<7200&&!options.paused;i++){
     if(phase==='station'?relative(state.s)>=goal:state.pit.service>=goal)break;
     dynamics.step(1/120,held);clock+=1/120;
     if(state.surface!=='road'||state.impact>.05||(state.pit.lane&&state.drsReady)||state.drs>0)
       throw Error('Unexpected contact or DRS on pit approach')
   }
   snap=dirty=true;paint(1/60);
   const rig=car.rig;
   const wheels=['FL','FR','RL','RR'].map(tag=>{
     const unit=rig['Carrier'+tag],rotor=rig['Spin'+tag],pivot=rig['King'+tag];
     const spare=car.root.getObjectByName('Reserve '+tag);
     if(unit.parent!==rotor||rotor.parent!==pivot||rotor.position.length()>1e-6||!rotor.children.length)
       throw Error('Detached rotor '+tag);
     const tread=unit.children.find(o=>o.material.name==='Slick');
     if(!tread?.unloadedRubber||spare?.visible&&!spare.children.some(o=>o.material===tread.unloadedRubber))
       throw Error('Incorrect spare rubber '+tag);
     return {tag,removed:unit.position.length(),spare:!!spare?.visible,brake:rotor.children.length}
   });
   return {model:car.key,service:state.pit.service,stops:state.pit.stops,station:relative(state.s),
      side:state.d,practice:state.pit.practice,guide:state.pit.guiding,paused:options.paused,
      lift:car.root.position.y-state.y,error:renderer.getContext().getError(),wheels}
 };
 paint(0)
}
async function run(){
 const records={};
 for(const key of ['rb14d','rb14']){
  const steps=records[key]=[];
  await withGame({hash:'#'+key+'-pit',width:1600,height:900,
   modify:s=>edit(s,'tick(0);','('+observe.toString()+')();')},async p=>{
    await p.waitForFunction(()=>!!window.vdTool);
    const read=async (kind,goal)=>{
      const point=await p.evaluate(([kind,goal])=>vdTool(kind,goal),[kind,goal]);
      assert.equal(point.error,0);assert.equal(point.model,key);
      steps.push(point);return point
    };
    assert((await read()).practice);
    await p.keyboard.down('w');
    const approach=await read('station',-56);
    assert(approach.guide&&approach.side>10);
    await p.keyboard.press('c');const lift=await read('service',.75);assert(lift.lift>.048);
    await p.keyboard.press('c');const change=await read('service',1.36);
    assert(change.wheels.every(t=>t.spare&&t.removed>.57));
    await p.screenshot({path:path.join(root,'RB14/previews/game',key+'-service.jpg'),quality:97});
    await p.keyboard.press('Escape');const paused=await read('service',2.2);
    assert(paused.paused&&paused.service===change.service);
    await p.keyboard.press('Escape');await p.keyboard.down('w');
    const final=await read('service',3.4);
    assert(final.stops===1&&final.lift<.001&&final.wheels.every(t=>t.removed<.001));
    await p.keyboard.press('c');const exit=await read('station',190);
    assert(exit.side<3.8&&!exit.guide&&exit.wheels.every(t=>t.removed<.001&&!t.spare));
    await p.keyboard.up('w');
    console.log(key,'detached four wheels, retained brake assemblies, completed stop and exit')
  })
 }
 fs.writeFileSync(path.join(root,'RB14/checks/game/pit.json'),JSON.stringify(records,null,2)+'\n')
}
run().catch(e=>{console.error(e);process.exitCode=1})
