// 离线页面副本向断言层暴露车辆状态，生产页面不保留探针。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),folder=path.join(root,'MAC26/work/game')
fs.mkdirSync(folder,{recursive:true})
const entry=path.resolve(process.argv[2]||path.join(root,'index.html')),tmp=path.join(path.dirname(entry),'.mac26-pit-'+process.pid+'.html')
const marker='tick(0);\n\n\n})'
const probe=`window.checkMAC=()=>({
   service:state.pit.service,stops:state.pit.stops,lane:state.pit.lane,assisted:state.pit.guiding,exit:state.pit.exitAge,
   wheels:['FL','FR','RL','RR'].map(t=>{
    const r=car.rig,reserve=car.root.getObjectByName('Reserve '+t);
    return [r['Carrier'+t].position.length(),r['Spin'+t].position.length(),r['Camber'+t].position.length(),!!reserve?.visible,reserve?.children.length||0]
   }),key:carKeys[selection],view:options.view,studio:options.studio,inspect:options.inspect,ready:!!car.ready,paused:options.paused,pit:state.pit?.practice,gear:state.gear,speed:state.speed,angle:state.steer,spin:car.rig?.SpinFL?.rotation.x,steering:car.rig?.Rack?.rotation.z,flap:car.rig?.FrontFlapL?.rotation.x,wing:car.rig?.RearFlap?.rotation.x,energy:state.energy,boost:state.boost,quality,started:state.started,tri:renderer.info.render.triangles,level:car.detailLevel,helmet:car.helmet?.visible,wheel:car.rig?.KingFL?.rotation.y,car11:state.mac26,hybrid:state.r26,load:audiSwitching});
window.mac={get car(){return car},get state(){return state},options,actions,paint,inspection,held,carKeys,nextVehicle};\n`
function inject(){let code=fs.readFileSync(entry,'utf8');assert.ok(code.includes(marker));
fs.writeFileSync(tmp,code.replace(marker,probe+marker))}
inject();
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
 try{
 const errors=[],p=await b.newPage({viewport:{width:1920,height:1080},offline:true})
 p.setDefaultTimeout(135000)
 p.on('pageerror',e=>{console.log('PAGE',e.stack?.slice(0,540));errors.push(e.message)})
 p.on('console',m=>{if(m.type()==='error'||/INVALID_|Error|WebGL.*warning/i.test(m.text())){console.log(m.type(),m.text().slice(0,900));if(m.type()==='error'||/INVALID_/.test(m.text()))errors.push(m.text().slice(0,80))}})
 p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 const status=async()=>await p.evaluate(()=>checkMAC()),shot=async key=>{await p.waitForTimeout(450);await p.screenshot({path:path.join(folder,key+'.jpg'),quality:97});console.log(key,JSON.stringify(await status()))},press=k=>p.keyboard.press(k);
 await p.goto(pathToFileURL(tmp).href+'#mac26');
 await p.waitForFunction(()=>window.checkMAC?.().ready);
 await press('b');await p.waitForFunction(()=>checkMAC().pit);
 const grid=await status();await shot('pitPractice');
 await p.keyboard.down('w');
 await p.waitForFunction(()=>checkMAC().lane&&checkMAC().assisted);
 const lane=await status();console.log('LANE',lane.speed,lane.wheels);
 await p.waitForFunction(()=>checkMAC().service>=1.1);
 const box=await status();
 console.log('SERVICE',JSON.stringify(box));
 assert.ok(box.service<1.8&&box.speed<.3&&box.wheels.every((w,i)=>w[0]>.46&&w[1]<.00001&&Math.abs(w[2]-grid.wheels[i][2])<1e-6&&w[3]&&w[4]>4));
 await p.screenshot({path:path.join(folder,'pitService.jpg'),quality:96});
 await p.waitForFunction(()=>checkMAC().stops===1&&checkMAC().speed>1);
 const done=await status();assert.ok(done.wheels.every(w=>w[0]<.000001&&w[1]<.000001));
 await shot('pitReturn');
 await p.waitForFunction(()=>!checkMAC().lane&&checkMAC().exit<4);
 await p.keyboard.up('w');const finish=await status();
 assert.ok(finish.stops===1&&finish.speed>0);
 await shot('pitExit');
 assert.deepEqual(errors,[]);console.log('PIT OK')
 }finally{await b.close();fs.unlinkSync(tmp)}
})().catch(e=>{console.error(e);process.exitCode=1})
