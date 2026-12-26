// Codex · 2026-12-26。复用原项目比赛驾驶器。只在一次性副本中替换帧调度器，保留键盘、物理、模型和实际渲染。
'use strict';
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {keyboard}=require('../../Circuit/source/check_grandprix.cjs');
const base=path.resolve(__dirname,'..'),entry=path.resolve(process.argv[2]||path.join(base,'../index.html'));
const temporary=path.join(path.dirname(entry),'.w14-frame-'+process.pid+'.html');
const packed=entry.includes('unpack-');
const target=path.join(base,packed?'work/packed-game':'previews/game'),selected=process.argv.slice(3);
const phases=selected.length?selected:['gallery','road','pit','gp'];
function instrument(keyboard){
 let lastGP,drive;
 options.sound=false;
 window.carId=()=>carKeys[selection];
 // 同一个试验车依次经过赛道最湿和最干位置，不改动玩家或比赛状态。
 window.vdSurface=()=>{
   const test=car.opponent(),w=test.wheels.find(a=>a.t==='FL');
   const patch=test.patches.FL;
   let dry,wet;
   for(let i=0;i<600;i++){
     const s=i*trackLength/600,point=sample(s);
     const v={...state,x:point.x,z:point.z,yaw:Math.atan2(point.tx,-point.tz),s,d:0,speed:52,started:true,surface:'road',roll:0,pitch:0,steer:0};
     const film=tireMoisture(v,w.x,-w.z);
     if(!wet||film>wet.film)wet={v,film};
     if(!dry||film<dry.film)dry={v,film}
   }
   const exposure=(s,n)=>{
     for(let i=0;i<n;i++)test.update(1/60,s,clock+i/60);
     return {film:patch.film.value,flat:patch.hub.value.z,blur:patch.angular.value,level:test.level}
   };
   return {min:dry.film,max:wet.film,wet:exposure(wet.v,35),dry:exposure(dry.v,160),
      atRest:exposure({...dry.v,started:false,speed:0},1),corner:exposure({...dry.v,roll:.019,pitch:-.01},1)}
 };
 window.vdTool=(mode,n,still=1,pose=null)=>{
   if(pose){
     const v=w14Views()[pose.lens];
     window.vdOrbit=v.map((k,i)=>k+(pose.motion[i]||0))
   }else window.vdOrbit=null;
   const gp=grandPrix;
   if(gp&&gp!==lastGP){drive=keyboard(gp,{sample,trackLength,gpRoute,makeDriver});lastGP=gp}
   if(mode==='lens')inspection.w14View(n);
   const rotating=['steps','distance','service','lights','race','results'].includes(mode);
   if(rotating)for(let k=0;k<120*360&&!options.paused;k++){
     if((mode==='steps'&&k>=n)||(mode==='distance'&&relative(state.s)>=n)||(mode==='service'&&state.pit.service>=n)||
       (mode==='lights'&&gp.phase==='lights'&&gp.lights===n)||(mode==='race'&&gp.phase==='race'&&gp.time>=n)||gp?.phase==='results')break;
     if(gp)gp.step(1/120,drive());else{readTurn(Infinity);dynamics.step(1/120,held)}
     clock+=1/120;
     if(!gp&&state.pit.practice&&(state.impact>.05||state.surface!=='road'))throw Error('进站偏离路面 '+relative(state.s))
   }
   snap=true;
   for(let i=0;i<still;i++)paint(1/60);
   const gl=renderer.getContext(),error=gl.getError();
   if(gl.isContextLost()||error)throw Error('WebGL '+error);
   const a={model:carKeys[selection],w14:state.w14,paused:options.paused,ready:!!car.ready,started:state.started,
      studio:options.studio,inspect:options.inspect,lens:inspection.w14Part(),view:options.view,quality};
   if(!a.w14)return a;
   const r=car.rig,ct=car.root;
   const wheels=car.wheels.map(({t,spin,carrier,pivot})=>{
     const spare=ct.getObjectByName('Reserve '+t);
     if(spin.parent!==r['Axle'+t]||spin.parent.parent!==pivot||spin.position.length()>1e-6||carrier.parent!==spin||
        !spin.children.some(m=>m.isMesh)||!r['Axle'+t].children.length)throw Error('制动器不在原轴 '+t);
     if(spare?.visible){
       if(spare.children.length!==carrier.children.length||!spare.children.some(m=>m.material.name==='Slick')||
          spare.children.some(m=>m.customDepthMaterial))throw Error('备胎内容 '+t)
     }
     const patch=car.patches[t];
     return {t,shift:carrier.position.length(),spare:!!spare?.visible,roll:spin.rotation.x,
       load:patch.hub.value.z,blur:patch.angular.value,film:patch.film.value,visible:carrier.visible}
   });
   const slot=state.pit;
   Object.assign(a,{wheels,level:car.level,levelCounts:car.counts,speed:3.6*state.speed,gear:state.gear,rpm:state.rpm,
     drs:state.drs,aero:r.RearFlap.rotation.x,hydraulic:r.Actuator.scale.z,body:r.Chassis.quaternion.toArray(),
     shiftLED:car.lamps.filter(m=>m.emissiveIntensity>1).length,lamp:car.rain[0]?.emissiveIntensity,
     dash:car.display.mat.map.version,boost:state.boost,harvest:state.harvest,energy:state.energy,
     steer:state.steer,angles:[r.SteerL.rotation.y,r.SteerR.rotation.y],rack:r.Rack.rotation.z,brake:state.brake,
     helmet:r.Helmet.visible,torso:r.SuitTorso.visible,mirror:ct.getObjectByName('W14Mirror1').material.map?.isRenderTargetTexture===true,
     service:slot.service,s:relative(state.s),d:state.d,lift:ct.position.y-state.y,stops:slot.stops,guide:slot.guiding,
     practice:slot.practice,drum:r.AxleFL.children.filter(m=>m.name==='Drum'&&m.visible).length,gl:error});
   if(gp){
     const rivals=scene.children.filter(o=>o.name.startsWith('GP · ')&&!o.name.includes('guide'));
     const other=rivals[0],independent=[];
     if(other){
       const by=(root,part)=>root.getObjectByName(part);
       for(const part of ['RearFlap','Rack','HandL','RotorFL','SpinFR','SteerR']){
         if(!by(other,part)||by(ct,part)===by(other,part))throw Error('两车共用 '+part);
         independent.push(part)
       }
       const mat=(root,name)=>{
         let m;root.traverse(o=>{if(o.material?.name===name)m=o.material});return m
       };
       for(const name of ['Red diode','Slick','Glove1']){
         if(!mat(other,name)||mat(other,name)===mat(ct,name))throw Error('共用动态材质 '+name);
         independent.push(name)
       }
       // Rev00 的第一个子对象是原版固定灯座，只有标记为 LED 的发光材质需要逐车独立。
       for(let i=0;i<15;i++){
         const id='Rev'+String(i).padStart(2,'0');
         if(by(ct,id).getObjectByName('LED').material===by(other,id).getObjectByName('LED').material)throw Error('换挡灯混用 '+id)
       }
       if(by(ct,'LCD').children[0].material.map===by(other,'LCD').children[0].material.map)throw Error('共用仪表画布');
       for(const id of ['SleeveR','SleeveL']){
         const sleeve=by(ct,id),aiSleeve=by(other,id);
         for(const [i,m] of sleeve.children.entries())
           if(m.geometry.attributes.position.array===aiSleeve.children[i].geometry.attributes.position.array)throw Error('袖口坐标混用 '+id)
       }
       independent.push('LED','LCD','SleeveR');
       a.otherRack=by(other,'Rack').rotation.z;
       a.otherLength=new THREE.Box3().setFromObject(other).getSize(vec()).length()
     }
     Object.assign(a,{independent,phase:gp.phase,time:gp.time,lights:gp.lights,places:gp.order.map(a=>[a.driver,a.finish,a.tour]),slots:gp.field.map(a=>a.model),opponents:rivals.length})
   }
   return a
 };
 paint(0)
}
function stage(){
 const buf=fs.readFileSync(entry),key='tick(0);',i=buf.indexOf(key);
 assert(i>=0&&buf.lastIndexOf(key)===i);
 const fd=fs.openSync(temporary,'wx');
 try{
   if(selected[0]==='film'){
     const marker='let [a,b,f,x,y,z]=p;',at=buf.indexOf(marker);
     assert(at>0&&at<i&&at===buf.lastIndexOf(marker));
     fs.writeFileSync(fd,buf.subarray(0,at));
     fs.writeFileSync(fd,'if(window.vdOrbit)p.set(window.vdOrbit);');
     fs.writeFileSync(fd,buf.subarray(at,i))
   }else fs.writeFileSync(fd,buf.subarray(0,i));
   fs.writeFileSync(fd,'('+instrument.toString()+')('+keyboard.toString()+');');
   fs.writeFileSync(fd,buf.subarray(i+key.length))
 }finally{fs.closeSync(fd)}
}
async function test(){
 let browser;
 const errors=[],run={};
 try{
  stage();fs.mkdirSync(target,{recursive:true});
  browser=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader']});
  const p=await browser.newPage({offline:true,viewport:{width:1920,height:1080}});
  p.setDefaultTimeout(100000);
  const problem=e=>{console.error(e);errors.push(e)};
  p.on('pageerror',e=>problem(e.message.slice(-780)));
  p.on('console',m=>{if(m.type()==='error')problem(m.text().slice(-560))});
  p.on('request',r=>{if(!/^(file|data|blob|about):/.test(r.url()))problem('外部请求 '+r.url().slice(0,95))});
  const press=k=>p.keyboard.press(k),down=k=>p.keyboard.down(k),up=k=>p.keyboard.up(k);
  const snap=(...args)=>p.evaluate(args=>vdTool(...args),args);
  const shot=async(name,...args)=>{
    const a=await snap(...args);
    console.log(name,a.model,a.level,a.speed?.toFixed(1),a.gear,a.lens,a.drs?.toFixed(2),a.phase||'',a.service?.toFixed(2));
    run[name]=a;
    await p.screenshot({path:path.join(target,name+'.jpg'),quality:96,timeout:45000});
    assert.deepEqual(errors,[]);return a
  };
  const open=async hash=>{
    await p.goto('about:blank');await p.goto(pathToFileURL(temporary).href+'#'+hash,{timeout:160000});
    await p.waitForFunction(()=>!!window.vdTool);console.log('已载入 '+hash)
  };
  async function twoCars(){
    await open('w14');await press('j');
    const select=(s,v)=>p.selectOption(s,String(v),{timeout:9000});
    await select('#gpCount',2);await p.locator('[data-pos="1"] [data-do="position"]').click({timeout:8000});
    for(let i=0;i<2;i++)await select('[data-pos="'+i+'"] [data-key="model"]','w14');
    await select('#gpLaps',1);await p.locator('.gpStart').click({timeout:8000});
    await p.waitForFunction(()=>!document.querySelector('#gpPanel').clientWidth);
  }
  async function film(){
   // 对每一帧推进两次 120 Hz 物理步。仅在临时副本内控制现有摄影机，不改动车辆、赛道或游戏数据。
   const preview=!!process.env.W14_FILM_PROOF,fps=preview?4:60;
   const folder=path.join(base,'work',preview?'film-proof':'film');
   fs.mkdirSync(folder,{recursive:true});
   const segments=[];let frame=0;
   async function take(label,seconds,{lens,from=[],to=[],keys={}}={}){
     const count=Math.round(seconds*fps),start=frame;
     if(lens!==undefined)await snap('lens',lens,3);
     let first,last,peak=0,boost=0,highest=0,shifting=0;
     const events=Object.entries(keys).map(([k,v])=>[Math.round(Number(k)*fps),v]);
     for(let i=0;i<count;i++){
       for(const [when,actions] of events)if(i===when){
         for(const key of actions.split(' '))await (key[0]==='-'?up(key.slice(1)):down(key))
       }
       const t=i/(count-1),r=t*t*(3-2*t);
       const pose=lens===undefined?null:{lens,motion:from.map((v,j)=>v+r*(to[j]-v))};
       const a=await snap('steps',120/fps,1,pose);
       assert(a.ready&&a.w14&&a.gl===0,label+' car');
       if(!i)first=a;last=a;peak=Math.max(a.drs,peak);boost=Math.max(boost,a.boost);
       highest=Math.max(highest,a.speed);shifting=Math.max(shifting,a.shiftLED);
       const file=preview?label+'-'+String(i).padStart(2,'0'):String(frame).padStart(5,'0');
       await p.screenshot({path:path.join(folder,file+'.jpg'),quality:96,timeout:40000});
       frame++;
     }
     assert.deepEqual(errors,[]);
     const stats={label,start,count,peak,boost,highest,shifting,view:last.view,first:first.speed,last:last.speed};
     segments.push(stats);console.log('CLIP',label,start,count,last.view,last.speed.toFixed(1),peak.toFixed(2));
     return {first,last,peak,boost,highest}
   }
   await open('w14-studio');await press('h');
   const hero=await take('Hero',3.5,{lens:0,from:[-.24,-.028,1],to:[.25,.048,1.05]});
   assert(hero.last.studio&&hero.last.helmet);
   await take('Rim',2,{lens:15,from:[-.09,.035,.4],to:[.39,0,-.85]});
   const brake=await take('Rotor',2.5,{lens:16,from:[-.094,-.001,4.46,.002,-.002,-.011],to:[.074,-.047,-.14,0,0,0]});
   assert(!brake.last.wheels[0].visible&&brake.last.drum===0);
   await take('Helmet',2.25,{lens:13,from:[.15,.082,.32],to:[-.12,-.008,.18]});
   const wing=await take('DRS',3,{lens:12,from:[.124,.045,.6],to:[-.082,-.008,.43],keys:{.5:'Shift',2.25:'-Shift'}});
   assert(wing.peak>.99&&wing.last.drs===0);
   await press('p');await press('h');await press('c');
   await snap('steps',4,4);
   const launch=await take('Speed',6,{keys:{0:'w x Shift',5.75:'-w -x s d'}});
   assert(launch.highest>203&&launch.peak===1&&launch.last.drs===0&&launch.boost>105);
   for(const k of ['s','d','Shift'])await up(k);
   await press('o');await press('c');await snap('steps',740,4);
   const follow=await take('Chase',3.25);
   assert(follow.last.view===0&&follow.last.speed>50);
   await press('c');await snap('steps',12,4);
   const bend=await take('Driver',3.5);
   assert(bend.last.speed>50&&bend.last.view===1);
   await open('w14-pit');await down('w');await snap('distance',9,5);
   await press('c');await press('c');await snap('service',.008,3);
   const pit=await take('Service',4.25);
   assert(pit.last.stops===1&&pit.last.lift<.001);
   await up('w');
   await twoCars();await snap('lights',4,4);
   await take('Lights',1.75);
   await snap('race',.24,4);await press('c');await snap('steps',4,5);
   await take('Race',3);
   await press('c');await snap('steps',10,4);
   const race=await take('Battle',4);
   assert(race.last.opponents===1&&race.last.speed>170);
   await open('w14-inspect');await press('h');
   await take('Tail',3,{lens:2,from:[-.26,.015,1.2],to:[.093,-.022,.36]});
   const report={source:'Chrome WebGL / actual game / 120 Hz fixed steps',width:1920,height:1080,fps,frames:frame,seconds:frame/fps,segments,errors};
   if(!preview){
     const temp=path.join(folder,'W14.mp4');
     require('node:child_process').execFileSync('ffmpeg',['-y','-loglevel','error','-framerate',String(fps),'-i',path.join(folder,'%05d.jpg'),
       '-frames:v',String(frame),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','16','-threads','6',
       '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',temp]);
     fs.copyFileSync(temp,path.join(base,'previews/W14.mp4'));
     fs.writeFileSync(path.join(base,'checks/film.json'),JSON.stringify(report,null,2))
   }
   console.log('WEBGL FILM OK',fps,frame,report.seconds)
  }
  if(selected[0]==='film'){await film();return}
  for(const phase of phases){
   if(phase==='gallery'){
    await open('w14-inspect');await press('h');
    const hero=await shot('Hero');assert(!!hero.w14&&hero.helmet&&hero.inspect&&hero.level===2&&hero.drum>0);
    for(const [i,key] of [[1,'Left'],[9,'Right'],[2,'Rear'],[6,'Driver'],[8,'Tail'],[15,'Tyre']])await shot(key,'lens',i);
    await press('g');const front=await shot('Front');assert.equal(front.lens,11);
    await press('g');const rear=await shot('Wing');assert.equal(rear.lens,12);
    await down('Shift');const wing=await shot('DRS','steps',78);await up('Shift');
    assert(wing.aero>.52&&wing.hydraulic!==1&&wing.drs===1);
    const shut=await snap('steps',80);assert.equal(shut.aero,0);
    await press('l');
    const studio=await shot('Studio','lens',0,15);assert(studio.studio);
    const at=await shot('Service','lens',16,13);
    assert(!at.wheels[0].visible&&at.wheels.slice(1).every(t=>t.visible)&&at.drum===0);
    const dash=await shot('Dashboard','lens',7,10);assert(!dash.helmet&&!dash.torso);
    const head=await shot('Helmet','lens',13,13);assert(head.helmet&&head.torso);
    await press('l');await press('p');
    const grid=await snap();assert(!grid.inspect&&!grid.studio)
   }else if(phase==='road'){
    await open('mac26');
    assert.equal((await snap()).model,'mac26');await press('v');
    await p.waitForFunction(()=>carId()==='w14');
    const grid=await shot('Grid');assert(grid.w14&&grid.ready&&!grid.started&&!grid.inspect);
    await press('c');
    const fp=await shot('Cockpit');assert(fp.view===1&&!fp.helmet&&fp.mirror);
    await down('w');await down('x');await down('Shift');
    const launch=await shot('Launch','steps',300,3);assert(launch.started&&launch.speed>62&&launch.dash>fp.dash);
    const a=await shot('Speed','steps',400,3);
    assert(a.speed>160&&a.gear>=4&&a.boost>100&&a.aero>.5&&a.energy<4&&a.shiftLED>0);
    assert(a.wheels.every(v=>v.load>.003&&v.blur>.5&&v.roll!==0));
    await up('w');await up('x');await down('s');await down('d');
    const b=await shot('Brake','steps',22,3);
    assert(b.brake>.45&&b.aero===0&&b.harvest>0&&b.speed<a.speed&&b.gear<=a.gear&&b.lamp>=4&&Math.abs(b.rack)>.01&&b.angles[0]!==b.angles[1]);
    await up('d');await up('Shift');await up('s');await press('c');await press('c');
    const chase=await shot('Chase','steps',25);
    assert(chase.helmet&&chase.level===1);
    await press('k');const fast=await snap('steps',2);
    await press('k');const fine=await snap('steps',2);
    assert(fast.level===0&&fine.level===1&&grid.level===2);
    run.levels=[fast.level,fine.level,grid.level];
    const surface=run.surface=await p.evaluate(()=>vdSurface());
    console.log('TYRE',JSON.stringify(surface));
    assert(surface.max>.93&&surface.min<=.25&&surface.wet.film>.95&&surface.dry.film<.01);
    assert(surface.wet.blur>.3&&surface.atRest.blur===0&&surface.dry.flat>surface.atRest.flat&&surface.corner.flat>surface.dry.flat);
    await press('k')
   }else if(phase==='pit'){
    await open('w14');await press('b');const pre=await snap();assert(pre.practice&&!pre.started);
    await down('w');const inbound=await shot('Approach','distance',-56);assert(inbound.guide&&inbound.d>10);
    await snap('distance',18);await press('c');
    const held=await shot('Hold','service',.75);assert(held.view===1&&held.lift>.048);
    await press('c');const pit=await shot('Pit','service',1.36);
    assert(pit.view===2&&pit.wheels.every(w=>w.spare&&w.shift>.57&&w.load===0));
    await press('Escape');const wait=await snap('steps',90);assert(wait.paused&&wait.service===pit.service);
    await press('Escape');await down('w');
    const end=await shot('Release','service',3.4);
    assert(end.stops===1&&end.lift<.001&&end.wheels.every(w=>w.spare&&w.shift<.001));
    await press('c');const exit=await shot('Merge','distance',190);await up('w');
    assert(exit.d<3.8&&!exit.guide&&exit.wheels.every(w=>!w.spare&&w.shift<.001))
   }else if(phase==='gp'){
    await twoCars();
    const grid=await shot('RaceGrid');assert.deepEqual(grid.slots,['w14','w14']);assert(grid.opponents===1&&grid.otherLength>5&&grid.independent.length===12);
    for(let i=0;i<5;i++){const lights=await snap('lights',i);assert.equal(lights.lights,i)}
    const red=await shot('Lights','lights',5);assert.equal(red.phase,'lights');assert.equal(await p.locator('.gpLights .on').count(),5);
    await shot('Go','race',.63);await press('c');
    const race=await shot('Race','race',2.27);assert.equal(race.phase,'race');
    await press('c');const first=await shot('Battle','race',6.54);
    assert(first.speed>race.speed&&first.gear>race.gear&&first.speed>120&&first.opponents===1);
    const turn=await shot('Turn','race',10.32);
    assert(Math.abs(turn.rack-turn.otherRack)>.0001,'车手转向应由各自的轨迹决定');
    const end=await shot('Result','results');assert.equal(end.phase,'results');assert(end.places.every(a=>a[1]>0&&a[2]===1))
   }
   assert.deepEqual(errors,[]);console.log('PASS',phase)
  }
  const log=packed?'browser-zip.json':selected.length?'browser-'+selected.join('-')+'.json':'browser.json';
  fs.writeFileSync(path.join(base,'checks',log),JSON.stringify({phases,errors,run},null,1));
  console.log('W14 / BROWSER OK')
 }finally{
   if(browser)await browser.close();
   if(fs.existsSync(temporary))fs.unlinkSync(temporary)
 }
}
test().catch(e=>{console.error(e);process.exitCode=1})
