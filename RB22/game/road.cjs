const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const dir=path.resolve(__dirname,'../..'),probe=path.join(dir,'.rb22-drive-'+process.pid+'.html');
const marker='tick(0);\n\n\n})';
const src=fs.readFileSync(path.join(dir,'index.html'),'utf8')
assert.ok(src.includes(marker));
fs.writeFileSync(probe,src.replace(marker,`window.testRB22=()=>({
 id:carKeys[selection],state:state.rb22,rb:car.ready,ready:!audiSwitching,v:state.speed,rpm:state.rpm,
 stage:state.gear,cam:options.view,active:state.drs,output:state.boost,shifting:state.shifting,slip:state.wheelspin,accelerating:held.has("KeyX"),energy:state.energy,
 front:car.rig?.FrontFlapL?.rotation.x,rear:car.rig?.RearFlap?.rotation.x,
 wheel:car.rig?.KingFL?.rotation.y,angle:car.rig?.Rack?.rotation.z,spin:car.rig?.SpinFL?.rotation.x,
 counts:car.counts,service:state.pit?.practice,inspect:options.inspect});
`+marker))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']})
 try{
  const errors=[],p=await b.newPage({viewport:{width:1440,height:810},offline:true})
  p.setDefaultTimeout(90000)
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)})
  p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(-250));console.log(errors.at(-1))}})
  const read=async l=>{let data=await p.evaluate(()=>testRB22());console.log(l,JSON.stringify(data));return data};
  const shot=async name=>p.screenshot({path:path.join(dir,'RB22/work/game',name+'.jpg'),quality:96})
  await p.goto(pathToFileURL(probe).href+'#sf26');
  await p.waitForFunction(()=>window.testRB22?.().rb===true);
  await p.keyboard.press('v');await p.waitForFunction(()=>testRB22().id==='rb22'&&testRB22().rb);
  let initial=await read('driver');assert(initial.state&&initial.counts[2]===968372)
  await p.keyboard.press('c');await p.keyboard.down('w');await p.keyboard.down('Shift');await p.keyboard.down('x');
  await p.waitForFunction(()=>testRB22().v>52&&testRB22().active>.93&&testRB22().output>205,null,{timeout:30000});
  let active=await read('straight');assert(active.stage>1);assert(active.accelerating&&active.output<=350);assert(active.front>.07&&active.rear>.16);
  await shot('straight');
  await p.keyboard.up('x');await p.waitForFunction(()=>testRB22().output<=204&&testRB22().v>50);await read('release');await p.keyboard.up('w');await p.keyboard.up('Shift');await p.keyboard.down('s');
  await p.waitForFunction(()=>testRB22().active<.05&&testRB22().v<25);
  await p.keyboard.up('s');await p.keyboard.down('a');await p.waitForTimeout(250);
  let corner=await read('braking');assert(Math.abs(corner.wheel)>.01&&Math.abs(corner.angle)>.03);
  await p.keyboard.up('a');await shot('braking');
  assert.deepEqual(errors,[]);console.log('ROAD OK')
 }finally{await b.close()}
})().finally(()=>fs.unlinkSync(probe)).catch(e=>{console.error(e);process.exitCode=1})
