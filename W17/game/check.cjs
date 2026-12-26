const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),folder=path.join(root,'W17/work/game')
fs.mkdirSync(folder,{recursive:true})
const entry=path.resolve(process.argv[2]||path.join(root,'index.html')),tmp=path.join(path.dirname(entry),'.w17-probe-'+process.pid+'.html')
const marker='tick(0);'
const probe=`window.checkW17=()=>({key:carKeys[selection],view:options.view,studio:options.studio,inspect:options.inspect,ready:!!car.ready,paused:options.paused,pit:state.pit?.practice,gear:state.gear,speed:state.speed,angle:state.steer,spin:car.rig?.SpinFL?.rotation.x,steering:car.rig?.Rack?.rotation.z,flap:car.rig?.FrontFlapL?.rotation.x,wing:car.rig?.RearFlap?.rotation.x,energy:state.energy,boost:state.boost,quality,started:state.started,lod:car.mode,load:audiSwitching});
window.mercedes={get car(){return car},get state(){return state},options,actions,paint,inspection,held,carKeys,nextVehicle,raceCars,get race(){return grandPrix},get clock(){return clock},visibleMirror,contactFor,serviceWheelSites,serviceLift,relative,renderer,trackLength,makePhysics,carPhysics,w17Asset,w17Axes,tireMoisture};\n`
function inject(){let code=fs.readFileSync(entry,'utf8');assert.ok(code.includes(marker));fs.writeFileSync(tmp,code.replace('return {attach,detach,update}','return {attach,detach,update,get cars(){return active}}').replace(marker,probe+marker))}
inject();
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
 try{
 const errors=[],p=await b.newPage({viewport:{width:1440,height:810},offline:true})
 p.setDefaultTimeout(80000)
 p.on('pageerror',e=>{console.log('PAGE',e.stack?.slice(0,540));errors.push(e.message)})
 p.on('console',m=>{if(m.type()==='error'||/INVALID_|Error|WebGL.*warning/i.test(m.text())){console.log(m.type(),m.text().slice(-450));if(m.type()==='error'||/INVALID_/.test(m.text()))errors.push(m.text().slice(0,80))}})
 p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 const status=async()=>await p.evaluate(()=>checkW17()),shot=async key=>{await p.waitForTimeout(450);await p.screenshot({path:path.join(folder,key+'.jpg'),quality:95});console.log(key,JSON.stringify(await status()))},press=k=>p.keyboard.press(k);
 if(process.env.MEASURE){
 await p.goto(pathToFileURL(tmp).href+'#w17');
 await p.waitForFunction(()=>window.checkW17?.().ready&&!document.querySelector('#vd-loading'));
 const measured=await p.evaluate(()=>{
   const {car,trackLength:L,w17Asset,carPhysics,makePhysics,tireMoisture,state}=mercedes;
   const N=Math.ceil(L/24),prefix='vale-dourado.1997.'+Math.round(L)+'.v2.';
   const record=t=>JSON.stringify(Array.from({length:N+1},(_,i)=>t*i/N));
   localStorage.setItem(prefix+'w17',record(78.63));localStorage.setItem(prefix+'rb22',record(84.03));
   const mer=carPhysics(),rb=makePhysics(true,true,false,false,false,false,false,false,'rb22');
   const laps=[mer.state.best,rb.state.best];
   localStorage.setItem(prefix+'w17','[]');laps.push(carPhysics().state.best);
   localStorage.removeItem(prefix+'w17');localStorage.removeItem(prefix+'rb22');
   const {wheelbase,halfTrack,front,halfLength,halfWidth}=mer.chassis;
   const counts=[0,0,0],retained={},tags=[],ao=[1,0],groups=new Set();
   for(const {node,mat,tag,lod} of w17Asset.parts){
      const n=mat.name,keep=/^mercedes_(decals|number|paint)|^sw_decals/.test(n);
      if(tag)tags.push(tag);
      for(let i=0;i<3;i++){
        const g=lod[i];
        if(!g.index.count||g.index.count%3!==0||!g.index.array.every(v=>v<g.attributes.position.count))throw Error('索引越界 '+node);
        if(g.attributes.position!==lod[2].attributes.position)throw Error('顶点未共享 '+node);
        if((keep||n==='Red diode'||n==='Red lens')&&g.index!==lod[2].index)throw Error('贴花索引发生改变 '+n);
        counts[i]+=g.index.count/3;
      }
      for(const value of lod[0].attributes.accessLight.array){ao[0]=Math.min(ao[0],value/255);ao[1]=Math.max(ao[1],value/255)}
      if(keep)retained[n]=(retained[n]||0)+lod[2].index.count/3;
      if(n==='mercedes_decals_01')groups.add(node);
   }
   const eye=car.helmet.visible;
   const pose={...state,speed:47,gear:3,rpm:12500,started:true,surface:'road',steer:0,yawRate:0};
   let wet=-1,dry=2,wz,dz;
   for(let z=-36;z<=36;z+=.33){
      pose.z=z;const t=tireMoisture(pose,-.7788494,1.6153159);
      if(t>wet){wet=t;wz=z}
      if(t<dry){dry=t;dz=z}
   }
   pose.z=wz;car.update(.18,pose,2);
   const patch=car.patches.FL,film=patch.film.value;
   pose.z=dz;pose.pitch=-.012;pose.roll=.018;pose.gear=2;
   car.update(.043,pose,2.1);
   const down=car.rig.PaddleL.rotation.y,load=patch.hub.value.z;
   pose.gear=4;car.update(.044,pose,2.2);
   const up=car.rig.PaddleR.rotation.y;
   car.update(1.8,pose,4);
   const evaporation=patch.film.value;
   const stroke=[];
   for(let i=0;i<=20;i++){
     pose.drs=i/20;car.update(.001,pose,4+i*.001);
     const angles=Object.entries(mercedes.w17Axes.hinges).map(([k,h])=>{
       const q=car.rig[k].quaternion;
       return 2*Math.acos(q.w)*180/Math.PI
     });
     if(angles.some((v,j)=>Math.abs(v-(j===2?16:8)*pose.drs)>1e-7))throw Error('翼片行程异常');
     stroke.push(angles)
   }
   car.update(.016,state,mercedes.clock);
   return {laps,declared:w17Asset.counts,chassis:{wheelbase,halfTrack,front,halfLength,halfWidth},tags,ao,counts,retained,decals:[...groups],eye,batches:w17Asset.parts.length,
    grip:{up,down,load},wetness:{wet,dry,film,evaporation},aero_samples:stroke.length,max_degrees:stroke.at(-1)};
 });
 console.log(JSON.stringify(measured));
 assert.deepEqual(measured.laps,[78.63,84.03,0]);
 assert.deepEqual(measured.counts,measured.declared);assert.equal(measured.counts[2],988336);
 assert.deepEqual(measured.tags.sort(),['LCD','Mirror L','Mirror R']);
 assert.ok(measured.ao[0]<.5&&measured.ao[1]>.94&&measured.eye);
 assert.ok(measured.wetness.film>.65&&measured.wetness.evaporation<.2);
 assert.ok(measured.grip.up<-.2&&measured.grip.down>.2&&measured.grip.load>.006);
 for(const n of ['Chassis','FrontFlapL','FrontFlapR','RearFlap'])assert.ok(measured.decals.includes(n));
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(root,'W17/checks/lod.json'),JSON.stringify(measured,null,2));
 console.log('MEASURE OK');return
 }
 if(process.env.PIT){
 await p.goto(pathToFileURL(tmp).href+'#w17-cockpit');
 await p.waitForFunction(()=>window.checkW17?.().ready&&checkW17().view===1&&!document.querySelector('#vd-loading'));
 for(const [k,side] of [['q',-1],['e',1]]){
   await p.keyboard.down(k);await p.waitForTimeout(550);
   await p.waitForFunction(n=>mercedes.visibleMirror(mercedes.car.root.getObjectByName('W17Mirror'+n)),side,{timeout:18000});
   const mirror=await p.evaluate(n=>{const glass=mercedes.car.root.getObjectByName('W17Mirror'+n);return {texture:glass.material.map?.isRenderTargetTexture&&glass.material.map.repeat.x===-1,helmet:mercedes.car.helmet.visible}},side);
   assert.ok(mirror.texture&&!mirror.helmet);console.log('mirror',side,mirror);
   await shot('mirror'+(side<0?'L':'R'));await p.keyboard.up(k)
 }
 await p.keyboard.down('a');await p.waitForFunction(()=>Math.abs(mercedes.state.steer)>.30);
 await p.waitForTimeout(350);const lock=await status();
 assert.ok(Math.abs(lock.angle)<=Math.PI/10+1e-7&&Math.abs(lock.steering)>1.5);
 console.log('lock',lock.angle,lock.steering);
 await p.keyboard.up('a');await p.waitForFunction(()=>Math.abs(mercedes.state.steer)<.001);
 await press('c');await press('c');await press('b');await p.waitForFunction(()=>checkW17().pit);
 await shot('entry');
 const positions=await p.evaluate(()=>mercedes.serviceWheelSites(mercedes.contactFor(mercedes.state)));
 console.log('spares',positions);assert.equal(positions.length,4);
 await p.keyboard.down('w');
 await p.waitForFunction(()=>mercedes.state.pit.service>=1.21,null,{timeout:220000});
 const sample=await p.evaluate(()=>{
    const m=mercedes.car,rig=m.rig;
    return {seconds:mercedes.state.pit.service,lift:mercedes.serviceLift(mercedes.state),
     corners:['FL','FR','RL','RR'].map(tag=>[tag,rig['Carrier'+tag].position.length(),rig['Spin'+tag].position.length(),m.root.getObjectByName('Reserve '+tag)?.visible,rig['Spin'+tag].children.some(x=>x.material?.name==='Brake'),rig['Incline'+tag].children.some(x=>x.material?.name==='Pad')])}
 });
 console.log('removed',JSON.stringify(sample));
 assert.ok(sample.lift>0&&sample.corners.every(x=>x[1]>.2&&x[2]<1e-6&&x[3]&&x[4]&&x[5]));
 await shot('service');
 await p.waitForFunction(()=>mercedes.state.pit.done&&mercedes.state.pit.stops===1);
 await p.waitForFunction(()=>mercedes.state.speed>4);
 const finished=await p.evaluate(()=>['FL','FR','RL','RR'].every(tag=>mercedes.car.rig['Carrier'+tag].position.length()<1e-6));
 assert.ok(finished);await shot('release');await p.keyboard.up('w');
 assert.deepEqual(errors,[]);console.log('PIT OK');return
 }
 if(process.env.RACE){
 await p.goto(pathToFileURL(tmp).href+'#w17');
 await p.waitForFunction(()=>window.checkW17?.().ready);
 await press('j');await p.waitForSelector('#gpPanel:not([hidden])');
 await p.selectOption('#gpCount','2');
 await p.locator('.gpModel').nth(0).selectOption('w17');
 await p.locator('.gpModel').nth(1).selectOption('w17');
 await p.click('.gpStart');await p.waitForFunction(()=>checkW17().key==='w17'&&checkW17().ready&&document.querySelector('#gpPanel').hidden);
 await shot('double');await press('c');await shot('start');
 const independent=await p.evaluate(()=>{
  const a=mercedes.car,b=mercedes.raceCars.cars[0].model;
  const mat=(m,n)=>m.rig.Chassis.children.find(x=>x.material?.name===n)?.material;
  const st=mercedes.state,first=mercedes.raceCars.cars[0].entry.p;
  const prev=a.rig.Rack.rotation.z,rot=a.rig.SpinFL.rotation.x;
  const lamp=mat(a,'Red diode'),base=lamp.emissiveIntensity;
  b.update(.018,{...first,started:true,steer:.105,drs:.88,brake:.34,speed:16,roll:.01,gear:4,rpm:12500},mercedes.clock);
  const tests={pair:a!==b&&a.ready&&b.ready&&st.w17&&first.w17&&first!==st,
   rack:prev===a.rig.Rack.rotation.z&&prev!==b.rig.Rack.rotation.z,
   sleeves:a.rig.SleeveL.children[0].geometry.attributes.position!==b.rig.SleeveL.children[0].geometry.attributes.position,
   lcd:a.display.mat.map!==b.display.mat.map,
   tyre:a.patches.FL.hub!==b.patches.FL.hub&&a.patches.FL.depth!==b.patches.FL.depth&&a.rig.SpinFL.rotation.x===rot&&rot!==b.rig.SpinFL.rotation.x,
   lamps:lamp!==mat(b,'Red diode')&&lamp.emissiveIntensity===base&&mat(b,'Red diode').emissiveIntensity>4,
   aerodynamic:b.rig.RearFlap.rotation.x>.2&&a.rig.RearFlap.rotation.x===0};
  b.update(.01,first,mercedes.clock);return tests;
 });
 console.log('independent',independent);assert.ok(Object.values(independent).every(Boolean));
 await p.keyboard.down('w');await p.waitForFunction(()=>mercedes.raceCars.cars[0].entry.p.speed>.5&&mercedes.state.speed>.5,null,{timeout:70000});
 await shot('duel');await p.keyboard.up('w');
 assert.deepEqual(errors,[]);console.log('GP OK');return
 }
 await p.goto(pathToFileURL(tmp).href+'#w17-inspect');
 await p.waitForFunction(()=>window.checkW17?.().ready===true);
 await shot('grid');
 await press('l');await p.waitForTimeout(1200);await shot('studio');assert.ok((await status()).studio);
 await press('c');await p.waitForTimeout(800);await shot('profile');
 await press('l');assert.ok(!(await status()).studio);
 assert.equal((await status()).key,'w17');assert.equal((await status()).lod,2);
 await press('g');await shot('front');await press('g');await shot('rear');await p.keyboard.down('Shift');await p.keyboard.down('a');await p.waitForFunction(()=>checkW17().wing>.23);await shot('active');assert.ok((await status()).wing>.15);
 await p.keyboard.up('a');await p.keyboard.up('Shift');
 await p.evaluate(()=>mercedes.inspection.w17View(4));await shot('wheel');
 await p.evaluate(()=>mercedes.inspection.w17View(13));await shot('helmet');
 await press('p');await press('c');await shot('cab');assert.equal((await status()).view,1);
 await p.keyboard.down('w');await p.waitForFunction(()=>checkW17().speed>5);await p.keyboard.down('d');await p.waitForFunction(()=>Math.abs(checkW17().steering)>.1);await shot('steer');await p.keyboard.up('d');await p.keyboard.up('w');
 assert.ok(Math.abs((await status()).spin)>.0001);await press('Escape');await press('v');
 await p.waitForFunction(()=>checkW17().key!=='w17'&&checkW17().ready);console.log('switch',JSON.stringify(await status()));
 assert.deepEqual(errors,[]);console.log('OK')
 }finally{await b.close();fs.unlinkSync(tmp)}
})().catch(e=>{console.error(e);process.exitCode=1})
