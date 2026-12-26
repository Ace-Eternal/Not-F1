// 从车库相邻车型按 V 切入，验证真实油门、直线模式、超车、能量回收与尾灯。
const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const dir=path.resolve(__dirname,'../..'),probe=path.join(dir,'.mac26-drive-'+process.pid+'.html');
const levels=require('../checks/lod.json').triangles;
fs.mkdirSync(path.join(dir,'MAC26/work/game'),{recursive:true});
const marker='tick(0);\n\n\n})';
const entry=path.resolve(process.argv[2]||path.join(dir,'index.html'));
const src=fs.readFileSync(entry,'utf8')
assert.ok(src.includes(marker));
fs.writeFileSync(probe,src.replace(marker,`window.testMAC26=()=>({
 id:carKeys[selection],state:state.mac26,rb:car.ready,ready:!audiSwitching,v:state.speed,rpm:state.rpm,
 stage:state.gear,cam:options.view,active:state.drs,output:state.boost,shifting:state.shifting,slip:state.wheelspin,accelerating:held.has("KeyX"),energy:state.energy,
 front:car.rig?.FrontFlapL?.rotation.x,rear:car.rig?.RearFlap?.rotation.x,
 wheel:car.rig?.KingFL?.rotation.y,angle:car.rig?.Rack?.rotation.z,spin:car.rig?.SpinFL?.rotation.x,
 counts:car.counts,auto:state.r26,level:car.detailLevel,brake:state.brake,rec:state.harvest,lcd:car.rig?.LCD.children[0]?.material?.map?.version,rain:car.rig?.Chassis.children.find(m=>m.material?.name==='Red diode')?.material.emissiveIntensity,service:state.pit?.practice,inspect:options.inspect});
`+marker))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
 try{
  const errors=[],p=await b.newPage({viewport:{width:1920,height:1080},offline:true})
  p.setDefaultTimeout(135000)
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
  p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(-250));console.log(errors.at(-1))}})
  const read=async l=>{let data=await p.evaluate(()=>testMAC26());console.log(l,JSON.stringify(data));return data};
  const shot=async name=>p.screenshot({path:path.join(dir,'MAC26/work/game',name+'.jpg'),quality:96})
  await p.goto(pathToFileURL(probe).href+'#w17');
  await p.waitForFunction(()=>window.testMAC26?.().rb===true);
  await p.keyboard.press('v');await p.waitForFunction(()=>testMAC26().id==='mac26'&&testMAC26().rb);
  let initial=await read('driver');assert(initial.state&&initial.auto);assert.deepEqual(initial.counts,levels)
  await p.keyboard.press('c');await p.keyboard.down('w');await p.keyboard.down('Shift');await p.keyboard.down('x');
  await p.waitForFunction(()=>testMAC26().v>52&&testMAC26().active>.93&&testMAC26().output>205,null,{timeout:80000});
  let active=await read('straight');assert(active.stage>1);assert(active.accelerating&&active.output<=350);assert(active.front>.07&&active.rear>.16);
  assert(active.lcd>initial.lcd&&active.energy<4);await shot('straight');
  await p.keyboard.up('x');await p.waitForFunction(()=>testMAC26().output<=204&&testMAC26().v>50);let release=await read('release');assert(release.output<=204);await p.keyboard.up('w');await p.keyboard.up('Shift');await p.keyboard.down('s');
  await p.waitForFunction(()=>testMAC26().active<.05&&testMAC26().v<25);
  const stop=await read('stop');assert(stop.brake>.10&&stop.rear<.02&&stop.rain>4);await p.keyboard.up('s');await p.keyboard.down('a');await p.waitForFunction(()=>Math.abs(testMAC26().angle)>.07);
  let corner=await read('braking');assert(Math.abs(corner.wheel)>.01&&Math.abs(corner.angle)>.03);
  await p.keyboard.up('a');await shot('braking');
  assert.deepEqual(errors,[]);console.log('ROAD OK')
 }finally{await b.close()}
})().finally(()=>fs.unlinkSync(probe)).catch(e=>{console.error(e);process.exitCode=1})
