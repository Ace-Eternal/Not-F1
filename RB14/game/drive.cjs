/* Actual browser input, physical instruments and joint verification.
   The temporary instrumented page adds read-only telemetry. Its RAF, fixed
   timestep, vehicle geometry, controls, sound and camera are unchanged. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const base=path.resolve(process.env.VD_ROOT||path.join(__dirname,'../..'));
const {edit,withGame}=require(path.join(base,'Circuit/source/browser.cjs'));
const out=path.resolve(process.env.VD_SHOTS||path.join(base,'RB14/previews/game'));
const checks=path.join(base,'RB14/checks/game');
for(const dir of [out,checks])fs.mkdirSync(dir,{recursive:true});
function observe(){
 const peaks={rpm:0,led:0,shiftUp:0,shiftDown:0,boost:0,brake:0,gas:0,speed:0,service:0,heave:0,roll:0};
 const seen=new Set();
 let rot=0;
 window.vdTool={
    frame:()=>frame,
    sample(){
      const rig=car.rig;
      if(!rig?.RB14)return;
      const p=state;
      if(p.started)seen.add(p.gear);
      peaks.rpm=Math.max(peaks.rpm,p.rpm);
      peaks.boost=Math.max(peaks.boost,p.boost);
      peaks.brake=Math.max(peaks.brake,-rig.PedalL.rotation.x);
      peaks.gas=Math.max(peaks.gas,-rig.PedalR.rotation.x);
      peaks.shiftUp=Math.max(peaks.shiftUp,-rig.PaddleR.rotation.y);
      peaks.shiftDown=Math.max(peaks.shiftDown,rig.PaddleL.rotation.y);
      peaks.speed=Math.max(peaks.speed,p.speed*3.6);
      peaks.service=Math.max(peaks.service,p.pit?.service||0);
      peaks.heave=Math.max(peaks.heave,Math.abs(rig.Chassis.position.y));
      peaks.roll=Math.max(peaks.roll,Math.abs(rig.Chassis.rotation.z));
      rot=Math.max(rot,Math.abs(rig.SpinFL.rotation.x));
      let active=0;
      for(let i=0;i<15;i++)active+=Number(rig['Rev'+String(i).padStart(2,'0')].children[0].material.emissiveIntensity>1);
      peaks.led=Math.max(peaks.led,active)
    },
    read(){
      const a=rb14Assets.get(car.key),r=car.rig,s=state;
      car.root.updateMatrixWorld(true);
      let linkError=0;
      for(const [n,[start,end,target]] of Object.entries(a.links)){
        const link=r[n],tip=r[target],matrix=link.matrixWorld;
        const origin=vec().fromArray(a.groups[target][1]);
        const p=vec().fromArray(start),q=vec().fromArray(end);
        const from=p.clone().applyMatrix4(r.Chassis.matrixWorld);
        const to=q.clone().sub(origin).applyMatrix4(tip.matrixWorld);
        linkError=Math.max(linkError,p.applyMatrix4(matrix).distanceTo(from),q.applyMatrix4(matrix).distanceTo(to))
      }
      const sleeve=r.SleeveL.children.find(o=>o.material.name==='Nomex1');
      const rest=sleeve.userData.rest,pos=sleeve.geometry.attributes.position.array;
      let stretch=0;
      for(let i=0;i<pos.length;i+=3)stretch=Math.max(stretch,Math.hypot(pos[i]-rest[i],pos[i+1]-rest[i+1],pos[i+2]-rest[i+2]));
      const screen=r.LCD.getObjectByName('LCD')?.isMesh?r.LCD.getObjectByName('LCD'):r.LCD.children[0];
      const c=screen.material.map.image;
      const pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      let sum=0;
      for(let i=0;i<pixels.length;i+=8)sum=(sum+pixels[i]*((i>>3)+1))%1000000007;
      const pass=[-1,1].map(side=>car.body.getObjectByName('RB14Mirror'+side)?.material.map?.isRenderTargetTexture||false);
      const g=renderer.getContext();
      return {key:car.key,source:a.source,driver:screen.material.name,quality,frame,clock,started:s.started,
        position:[s.x,s.y,s.z],angle:[r.KingFL.rotation.y,r.KingFR.rotation.y],sleeve:stretch,
        rack:r.Rack.rotation.z,hand:r.HandL.getWorldPosition(vec()).toArray(),helmetVisible:car.helmet.visible,
        arm:[r.PaddleL.rotation.y,r.PaddleR.rotation.y],rear:r.RearFlap.rotation.x,paddle:r.DRSPaddleR.rotation.y,
        flapLabel:document.querySelector('#vd97 .flap')?.textContent,linkError,links:Object.keys(a.links).length,
        error:g.getError(),mirrors:pass,neutral:!s.started,lcd:sum,lcdVersion:screen.material.map.version,
        speed:s.speed*3.6,rpm:s.rpm,gear:s.gear,drs:s.drs,boost:s.boost,das:s.das,
        activeFront:Object.keys(r).some(k=>k.startsWith('FrontFlap')),
        cam:options.view,paused:options.paused,studio:options.studio,inspect:options.inspect,
        pit:s.pit?.stops,practice:s.pit?.practice,remote:options.watch,
        lights:peaks.led,max:peaks,rot,gears:Array.from(seen),levels:car.counts,
        model:document.querySelector('#vd97 .model')?.textContent}
    }
 }
}
async function run(key){
 const report={key,readings:{}};
 const start=Date.now();
 await withGame({width:Number(process.env.VD_WIDTH||1920),height:Number(process.env.VD_HEIGHT||1080),hash:'#'+key,
   init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
   modify:s=>{
     s=edit(s,'frame++;snap=dirty=false;','frame++;snap=dirty=false;window.vdTool.sample();');
     return edit(s,'tick(0);','('+observe.toString()+')();tick(0);')
   }},async p=>{
    const k=p.keyboard,press=code=>k.press(code);
    const wait=(fn,arg,timeout=14000)=>p.waitForFunction(fn,arg,{timeout});
    const frame=()=>p.evaluate(()=>vdTool.frame());
    const render=async(n=4)=>wait(t=>vdTool.frame()>=t,await frame()+n);
    const read=async name=>{
       const r=await p.evaluate(()=>vdTool.read());
       assert(!r.error&&!r.activeFront&&r.key===key&&r.quality===2&&r.das===0,name);
       assert(r.links===27&&r.linkError<.000005,name+' link error '+r.linkError);
       assert(r.driver.includes(key==='rb14'?'VER 33':'RIC 3'));
       report.readings[name]=r;
       return r
    };
    const shot=async name=>{
       await p.screenshot({path:path.join(out,key+'-'+name+'.jpg'),quality:97});
       console.log(key,name)
    };
    await wait(()=>window.vdTool?.frame()>5,undefined,45000);
    report.startupWithHarnessMs=Date.now()-start;
    const initial=await read('start');
    assert(initial.neutral&&initial.helmetVisible&&initial.cam===0);
    await wait(()=>Number.parseInt(document.querySelector('#vd97 .graphics small').textContent)>0);
    await shot('grid-ui');
    await press('h');await render();await shot('grid');
    await press('p');await press('l');await press('g');await render(18);
    const wing=await read('inspection');
    assert(wing.inspect&&wing.studio&&wing.rear===0);
    await press('g');await k.down('Shift');
    await wait(()=>vdTool.read().rear>.624);
    const open=await read('open');
    assert(Math.abs(open.paddle+.18)<1e-6&&Math.abs(open.rear-.625)<1e-6);
    await k.up('Shift');await wait(()=>vdTool.read().drs===0);
    await press('p');await press('c');await render(12);
    const cockpit=await read('cockpit');
    assert(cockpit.cam===1&&!cockpit.inspect&&!cockpit.helmetVisible&&cockpit.mirrors.every(Boolean));
    await shot('cockpit');
    await k.down('a');await wait(()=>vdTool.read().angle[0]>.32);
    const left=await read('turnLeft');
    assert(left.angle[0]>left.angle[1]&&left.angle[1]>.24&&left.rack>1.35&&left.sleeve>.07);
    await k.up('a');await k.down('d');await wait(()=>vdTool.read().angle[1]<-.32);
    const right=await read('turnRight');
    assert(right.angle[1]<right.angle[0]&&right.rack< -1.35&&right.sleeve>.07);
    await shot('steer');
    await k.up('d');await wait(()=>Math.abs(vdTool.read().rack)<.002);
    await k.down('z');await p.waitForTimeout(520);await shot('instruments');
    await k.down('e');await p.waitForTimeout(520);await shot('right-hand');
    await k.up('e');await k.up('z');await p.waitForTimeout(390);
    await k.down('w');await k.down('Shift');await k.down('x');
    await wait(()=>{const r=vdTool.read();return r.speed>141&&r.drs>.995&&r.boost>76});
    const moving=await read('driving');
    assert(moving.rot>4&&moving.lights>0&&moving.lcd!==cockpit.lcd&&moving.lcdVersion>cockpit.lcdVersion);
    assert(moving.gear>=3&&moving.rear>.62&&moving.max.shiftUp>.08);
    await shot('onboard');
    await k.up('w');await k.down('s');await wait(()=>vdTool.read().drs<.001);
    const brake=await read('braking');
    assert(brake.rear<1e-6&&Math.abs(brake.paddle)<1e-6&&brake.boost===0);
    await wait(()=>vdTool.read().speed<20);
    await k.up('s');await k.up('Shift');await k.up('x');
    const stopped=await read('stopped');
    assert(stopped.max.shiftDown>.05&&stopped.max.gas>.067&&stopped.max.brake>.072&&stopped.lights>6&&stopped.max.heave>.001);
    await press('c');await render();
    assert.equal((await read('trackside')).cam,2);
    await press('c');await k.down('w');await wait(()=>vdTool.read().speed>85);await k.up('w');
    await shot('chase');
    const chase=await read('chase');assert(chase.cam===0&&chase.helmetVisible);
    await press('Escape');await wait(()=>vdTool.read().paused);
    const pause=await read('pause');await p.waitForTimeout(190);
    assert.equal(pause.clock,(await read('stillPaused')).clock);
    await press('Escape');await press('o');await wait(()=>vdTool.read().remote&&vdTool.read().speed>32);
    await shot('demo');await press('o')
 });
 fs.writeFileSync(path.join(checks,key+'-drive.json'),JSON.stringify(report,null,2)+'\n')
}
(async()=>{for(const m of process.env.VD_CAR?[process.env.VD_CAR]:['rb14d','rb14'])await run(m)})()
.catch(e=>{console.error(e);process.exitCode=1})
