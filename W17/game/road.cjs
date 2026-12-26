const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const dir=path.resolve(__dirname,'../..'),probe=path.join(dir,'.w17-drive-'+process.pid+'.html');
const marker='tick(0);';
fs.mkdirSync(path.join(dir,'W17/work/game'),{recursive:true});
const src=fs.readFileSync(process.argv[2]||path.join(dir,'index.html'),'utf8')
assert.ok(src.includes(marker));
fs.writeFileSync(probe,src.replace(marker,`window.testW17=()=>({
 id:carKeys[selection],state:state.w17,mounted:car.ready,ready:!audiSwitching,v:state.speed,rpm:state.rpm,
 stage:state.gear,cam:options.view,active:state.drs,output:state.boost,shifting:state.shifting,slip:state.wheelspin,accelerating:held.has("KeyX"),energy:state.energy,
 front:car.rig?.FrontFlapL?.rotation.x,rear:car.rig?.RearFlap?.rotation.x,
 wheel:car.rig?.KingFL?.rotation.y,angle:car.rig?.Rack?.rotation.z,spin:car.rig?.SpinFL?.rotation.x,
 rpmLight:car.rig?.Rev00?.children[0]?.material.emissiveIntensity,display:car.display?.mat.map.version,blur:car.patches?.FL.angular.value,load:car.patches?.FL.hub.value.z,tail:car.rig?.Chassis?.children.find(x=>x.material?.name==="Red diode")?.material.emissiveIntensity,counts:car.counts,service:state.pit?.practice,inspect:options.inspect});
`+marker))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist']})
 try{
  const errors=[],p=await b.newPage({viewport:{width:1440,height:810},offline:true})
  p.setDefaultTimeout(90000)
  p.on('request',r=>{if(/^http/.test(r.url()))errors.push(r.url())});
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
  p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(-250));console.log(errors.at(-1))}})
  const read=async l=>{let data=await p.evaluate(()=>testW17());console.log(l,JSON.stringify(data));return data};
  const shot=async name=>p.screenshot({path:path.join(dir,'W17/work/game',name+'.jpg'),quality:96})
  await p.goto(pathToFileURL(probe).href+'#mp421');
  await p.waitForFunction(()=>window.testW17?.().id==='mp421'&&!document.querySelector('#vd-loading'));
  await p.keyboard.press('v');await p.waitForFunction(()=>testW17().id==='w17'&&testW17().mounted);
  let initial=await read('driver');assert(initial.state&&initial.counts[2]===988336)
  await p.keyboard.press('c');await p.keyboard.down('w');await p.keyboard.down('Shift');await p.keyboard.down('x');
  await p.waitForFunction(()=>testW17().v>52&&testW17().active>.93&&testW17().output>205,null,{timeout:110000});
  let active=await read('straight');assert(active.stage>1);assert(active.display>initial.display&&active.blur>0&&active.load>0&&active.rpmLight>0);assert(active.accelerating&&active.output<=350);assert(active.front>.07&&active.rear>.16);
  await shot('straight');
  await p.keyboard.up('x');await p.waitForFunction(()=>testW17().output<=204&&testW17().v>50);await read('release');await p.keyboard.up('w');await p.keyboard.up('Shift');await p.keyboard.down('s');
  await p.waitForFunction(()=>testW17().active<.05&&testW17().v<25);
  let stopping=await read('deceleration');assert.ok(stopping.tail>4);await p.keyboard.up('s');await p.keyboard.down('a');await p.waitForTimeout(250);
  let corner=await read('braking');assert(Math.abs(corner.wheel)>.01&&Math.abs(corner.angle)>.03);
  await p.keyboard.up('a');await shot('braking');
  assert.deepEqual(errors,[]);console.log('ROAD OK')
 }finally{await b.close()}
})().finally(()=>fs.unlinkSync(probe)).catch(e=>{console.error(e);process.exitCode=1})
