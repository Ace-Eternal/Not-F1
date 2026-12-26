// 离线页面副本向断言层暴露车辆状态，生产页面不保留探针。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),folder=path.join(root,'MAC26/work/game')
fs.mkdirSync(folder,{recursive:true})
const entry=path.resolve(process.argv[2]||path.join(root,'index.html')),tmp=path.join(path.dirname(entry),'.mac26-probe-'+process.pid+'.html')
const marker='tick(0);\n\n\n})'
const probe=`window.checkMAC=()=>({key:carKeys[selection],view:options.view,studio:options.studio,inspect:options.inspect,ready:!!car.ready,paused:options.paused,pit:state.pit?.practice,gear:state.gear,speed:state.speed,angle:state.steer,spin:car.rig?.SpinFL?.rotation.x,steering:car.rig?.Rack?.rotation.z,flap:car.rig?.FrontFlapL?.rotation.x,wing:car.rig?.RearFlap?.rotation.x,energy:state.energy,boost:state.boost,quality,started:state.started,tri:renderer.info.render.triangles,level:car.detailLevel,helmet:car.helmet?.visible,wheel:car.rig?.KingFL?.rotation.y,car11:state.mac26,hybrid:state.r26,load:audiSwitching});
window.mac={get car(){return car},get state(){return state},options,actions,paint,inspection,held,carKeys,nextVehicle};\n`
function inject(){let code=fs.readFileSync(entry,'utf8');assert.ok(code.includes(marker));code=code.replace('const raceCars=(()=>{','const raceCars=(()=>{ window.macField=()=>active;');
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
 if(process.env.RACE){
 await p.goto(pathToFileURL(tmp).href+'#mac26');await p.waitForFunction(()=>window.checkMAC?.().ready);
 await press('j');await p.waitForSelector('#gpCount');
 await p.selectOption('#gpCount','2');
 await p.locator('.gpModel').nth(0).selectOption('mac26');
 await p.locator('.gpModel').nth(1).selectOption('mac26');
 await p.click('.gpStart');await p.waitForFunction(()=>checkMAC().key==='mac26'&&checkMAC().ready&&document.querySelector('#gpPanel').hidden);
 await shot('double');
 const solo=await p.evaluate(()=>{
  const a=mac.car,b=macField()[0].model;
  const mat=(c,n,k)=>c.rig[n].children.find(x=>x.material?.name===k).material;
  const rain=c=>mat(c,'Chassis','Red diode');
  const sleeve=c=>c.rig.SleeveL.children[0].geometry.attributes.position;
  const snapshot=()=>[a.rig.Rack.rotation.z,rain(a).emissiveIntensity,sleeve(a).array[24],a.rig.SpinFL.rotation.x];
  const before=snapshot();
  b.update(.1,{...mac.state,gear:4,rpm:13500,speed:51,steer:.18,brake:1,roll:.012,drs:1,started:true},.4);
  const separate=[a!==b,a.rig.KingFL!==b.rig.KingFL,sleeve(a).array!==sleeve(b).array,
    mat(a,'CarrierFL','Slick')!==mat(b,'CarrierFL','Slick'),rain(a)!==rain(b),
    mat(a,'Rev07','Red diode')!==mat(b,'Rev07','Red diode'),
    a.rig.LCD.children[0].material.map!==b.rig.LCD.children[0].material.map,
    a.rig.HandR.children[0].material!==b.rig.HandR.children[0].material];
  const remoteLED=b.rig.Chassis.children.find(m=>m.material?.name==='Red diode').geometry.index.count;
  const report={remoteLED,count:macField().length+1,separate,before,after:snapshot(),peer:[b.rig.Rack.rotation.z,rain(b).emissiveIntensity,b.rig.SpinFL.rotation.x,b.detailLevel],visible:b.helmet.visible};
  b.update(.016,macField()[0].entry.p,.5);
  return report
 });
 console.log('INDEPENDENT',JSON.stringify(solo));assert.equal(solo.count,2);assert(solo.remoteLED>0);assert.ok(solo.separate.every(Boolean));assert.deepEqual(solo.before,solo.after);
 assert.ok(solo.visible&&Math.abs(solo.peer[0])>.2&&solo.peer[1]>4&&Math.abs(solo.peer[2])>.1&&solo.peer[3]===0);
 await press('c');await shot('start');
 await p.keyboard.down('w');await p.waitForFunction(()=>checkMAC().speed>2&&macField()[0].entry.p.speed>1);await shot('formation');await p.keyboard.up('w');
 assert.deepEqual(errors,[]);console.log('GP OK');return
 }
 await p.goto(pathToFileURL(tmp).href+'#mac26-inspect');
 await p.waitForFunction(()=>window.checkMAC?.().ready===true);
 await shot('grid');assert.equal((await status()).level,2);assert.ok((await status()).inspect);
 await press('l');await p.waitForTimeout(1200);await shot('studio');
 await press('c');await p.waitForTimeout(800);await shot('profile');
 await press('l');
 assert.equal((await status()).key,'mac26');assert.ok((await status()).car11&&(await status()).hybrid);
 await press('g');await shot('front');await p.keyboard.down('Shift');await p.waitForFunction(()=>checkMAC().wing>.18);
 await shot('active');assert.ok((await status()).wing>.15);
 await press('g');await shot('rearOpen');await p.keyboard.up('Shift');await p.waitForFunction(()=>checkMAC().wing<.01);await shot('rearClosed');
 await p.evaluate(()=>mac.inspection.mac26View(4));await shot('wheel');
 await p.evaluate(()=>mac.inspection.mac26View(13));await shot('helmet');
 await press('p');await press('c');await shot('cab');assert.equal((await status()).helmet,false);
 await p.keyboard.down('w');await p.waitForFunction(()=>checkMAC().speed>5);await p.keyboard.down('d');await p.waitForTimeout(275);await shot('steer');await p.keyboard.up('d');await p.keyboard.up('w');
 assert.ok(Math.abs((await status()).spin)>.0001);await press('Escape');await press('v');
 await p.waitForFunction(()=>checkMAC().key!=='mac26'&&checkMAC().ready);console.log('switch',JSON.stringify(await status()));
 assert.deepEqual(errors,[]);console.log('OK')
 }finally{await b.close();fs.unlinkSync(tmp)}
})().catch(e=>{console.error(e);process.exitCode=1})
