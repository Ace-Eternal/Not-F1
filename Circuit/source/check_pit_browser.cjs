/* Use the real UI and time step, stopping only RAF for deterministic checks.
   With --release, also exercise the actual local launcher in real time. */
'use strict';
const {withGame,edit}=require('./browser.cjs');
const assert=require('node:assert/strict');
function instrument(){
 options.sound=false;
 function draw(){
   snap=true;paint(1/60);
   const a=state.pit,spins=['FL','FR','RL','RR'].map(s=>{
     const spin=car.root.getObjectByName('Spin'+s);
     const spare=car.root.getObjectByName('Reserve '+s);
     if(['mp421','rb20','f97','w11','x01'].includes(carKeys[selection])){
       const rotor=car.root.getObjectByName('Rotor'+s);
       if(!rotor?.children.length||rotor.parent!==spin.parent||rotor.position.length()>.00001||
          Math.abs(rotor.rotation.x-spin.rotation.x)>1.e-5)
         throw Error('Brake lost its upright or rotation '+s);
       const tyre=spin.children.find(o=>o.unloadedRubber);
       if(!tyre||spin.children.some(o=>o.name.endsWith(' · Brake')))throw Error('Bad wheel '+s);
       const stand=scene.getObjectByName('Stand '+s);
       const detached=spare?.visible?spare:stand?.parent.visible&&stand?.parent.parent.visible?stand:null;
       if(detached&&(!detached.children.some(o=>o.geometry===tyre.geometry&&o.material===tyre.unloadedRubber)||
         detached.children.some(o=>o.name.endsWith(' · Brake')||o.customDepthMaterial)))throw Error('Bad spare '+s);
     }
     return [spin.position.length(),!!spare?.visible,spare?.visible?spare.matrixWorld.toArray():null]
   });
   return {vehicle:carKeys[selection],s:relative(state.s),d:state.d,lift:car.root.position.y-state.y,
      laneMap:!!document.querySelector('.pitMap')?.clientWidth,
      spins,manual:a.manual,guide:a.guiding,stops:a.stops,started:state.started,watch:options.watch,
      paused:options.paused,view:options.view,service:a.service,practice:a.practice}
 }
 window.vdTool=(mode,value)=>{
   for(let k=0;k<6400&&!options.paused;k++){
     if(mode==='s'&&relative(state.s)>=value||mode==='time'&&state.pit.service>=value||
        mode==='steps'&&k>=value||!mode)break;
     readTurn(Infinity);dynamics.step(1/120,held);clock+=1/120;
     if(state.impact>.05||state.surface!=='road')throw Error('Unexpected pit impact or surface at '+relative(state.s));
   }
   return draw()
 };
 draw();
}
async function run(){
 await withGame({hash:'#rb20',width:1440,height:810,modify:s=>edit(s,'tick(0);','('+instrument.toString()+')()')},async page=>{
   await page.waitForFunction(()=>!!window.vdTool);
   const snapshot=(mode,value)=>page.evaluate(arg=>vdTool(...arg),[mode,value]);
   const key=k=>page.keyboard.press(k),down=k=>page.keyboard.down(k),up=k=>page.keyboard.up(k);
   const click=()=>page.locator('.pitSwitch').click({timeout:3000});
   const board=()=>page.locator('.pitBoard').innerText();
   function idleWheels(first,second){
     for(let i=0;i<4;i++){
       const a=first.spins[i][2],b=second.spins[i][2];
       assert(a&&b&&a.every((v,j)=>Math.abs(v-b[j])<.00001),'Moving spare '+i+' at '+second.s)
     }
   }
   await click();assert((await snapshot()).practice);assert.match(await board(),/PIT PRACTICE/);
   // The practice shortcut, current-car selector and HUD must fit on small screens.
   for(let [width,height] of [[390,844],[844,390],[1120,630],[1440,810]]){
     await page.setViewportSize({width,height});await snapshot();
     const problems=await page.evaluate(()=>{
       const rect=s=>document.querySelector('#vd97 .'+s).getBoundingClientRect();
       const issue=[];
       for(let n of ['watch','pitSwitch','pitBoard','tools','tips']){
         let a=rect(n);
         if(a.left<-.5||a.right>innerWidth+.5||a.top<-.5||a.bottom>innerHeight+.5)issue.push(n+' overflow');
         for(let b of ['pitBoard','pitSwitch']){
           if(n===b)continue;
           const r=rect(b);
           if(Math.min(a.right,r.right)-Math.max(a.left,r.left)>1&&Math.min(a.bottom,r.bottom)-Math.max(a.top,r.top)>1)issue.push(n+' covers '+b)
         }
       }
       return issue
     });
     assert.deepEqual(problems,[],width+'x'+height+' '+problems)
   }
   await key('b');const grid=await snapshot();assert.equal(grid.s,-22.5);assert(!grid.laneMap);
   const seen=new Set();
   for(let j=0;j<7;j++){
     if(j){await key('Escape');await key('v')}
     await key('b');
     const t=await snapshot();assert(t.practice&&!t.started&&t.laneMap);seen.add(t.vehicle);
     await down('w');
     const approach=await snapshot('s',-56);
     assert(approach.guide&&approach.d>10);assert.match(await board(),/BOX /);
     idleWheels(approach,await snapshot('s',18));await key('c');
     const waiting=await snapshot('time',.75);assert.equal(waiting.view,1);
     assert.match(await board(),/HOLD/);assert(waiting.lift>.048);
     await key('c');
     if(t.vehicle==='veloce'||t.vehicle==='serra'){
       assert.equal((await snapshot()).view,3);
       await key('c')
     }
     const change=await snapshot('time',1.36);
     assert.equal(change.view,2);
     assert(change.spins.every(([x,spare])=>spare&&x>.57),JSON.stringify(change));
     await key('Escape');const paused=await snapshot('steps',64);
     assert(paused.paused&&paused.service===change.service);
     await key('Escape');await down('w');
     const release=await snapshot('time',3.4);assert.match(await board(),/GO/);
     assert(release.stops===1&&release.lift<.001);
     assert(release.spins.every(([x,spare])=>x<.001&&spare));
     idleWheels(release,await snapshot('s',55));
     await key('c');const out=await snapshot('s',190);await up('w');
     assert.equal(out.view,0);assert(out.d<3.8&&!out.guide&&!out.laneMap);
     assert(out.spins.every(([x,spare])=>x<.001&&!spare));
     console.log(t.vehicle,'loaded, paused in pit, wheels changed, green light and merge OK')
   }
   assert.equal(seen.size,7);
   await key('Escape');await key('v');await key('b');await down('w');
   await snapshot('s',-65);await down('d');
   const m=await snapshot('steps',4);assert(!m.guide&&m.manual);
   await up('d');await key('r');const rescued=await snapshot();assert(rescued.d>10&&rescued.d<13);
   await key('b');await down('w');
   const stop=await snapshot('time',1.4);
   assert(stop.spins.every(([x])=>x>.4));
   await key('o');assert((await snapshot()).watch);
   await key('o');const resume=await snapshot();
   assert(!resume.watch&&resume.paused&&stop.service===resume.service);
   await key('v');await snapshot();
   for(let i=0;i<6;i++){await key('v');await snapshot()}
   assert((await snapshot()).spins.every(([x,show])=>!show&&x<.001));
   console.log('Keyboard override, recovery, suspended drive and cached wheels OK')
 });
 if(!process.argv.includes('--release'))return;
 await withGame({entry:'Play/Pit.html',hash:'',width:1440,height:810},async page=>{
   const waitFor=label=>page.waitForFunction(value=>{
     const b=document.querySelector('#vd97 .pitBoard');
     return b&&!b.hidden&&b.querySelector('b').textContent.startsWith(value)
   },label,{timeout:45000});
   await waitFor('PIT PRACTICE');
   assert.match(await page.locator('#vd97 .model').innerText(),/RB20/);
   assert.equal(new URL(page.url()).hash,'#rb20-pit');
   assert(await page.locator('.pitMap').isVisible());
   await page.keyboard.down('w');
   for(const label of ['PIT IN','BOX','HOLD','GO','MERGE LEFT','PIT OUT']){
     await waitFor(label);
     if(label==='HOLD'||label==='GO')await page.keyboard.press('c')
   }
   await page.keyboard.up('w');
   assert(await page.locator('.pitMap').isHidden());
   assert(await page.locator('.map svg').isVisible());
   console.log('Offline Play/Pit.html — real keyboard, service, release and live merge OK')
 })
}
run().catch(e=>{console.error(e);process.exitCode=1});
