const {chromium}=require('playwright'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),folder=process.env.TEST_DIR||path.join(root,'R26/work/drive-test')
fs.mkdirSync(folder,{recursive:true})
const entry=path.resolve(process.argv[2]||'index.html'),tmp=path.join(path.dirname(entry),'.audi-probe-'+process.pid+'.html')
const code=fs.readFileSync(entry,'utf8'),marker='tick(0);\n\n\n})'
const probe=`window.__audi=()=>({key:carKeys[selection],id:selection,roster:carKeys,cycle:nextVehicle,view:options.view,inspect:options.inspect,ready:!!car.ready,paused:options.paused,pit:state.pit?.practice,gear:state.gear,speed:state.speed,angle:state.steer,spin:car.rig?.SpinFL.rotation.x,steering:car.rig?.Steering.rotation.z,flap:car.rig?.['Front flap L'].rotation.x,wing:car.rig?.['Rear flap'].rotation.x,ers:state.energy,boost:state.boost,lap:state.lap,auto:options.watch,quality,started:state.started,tri:renderer.info.render.triangles,load:audiSwitching,gp:grandPrix?.phase,grid:grandPrix?.field.map(e=>e.model)});
window.__access=()=>({get car(){return car},get state(){return state},options,dynamics,garage,makePhysics,carKeys,makeGrandPrix,gpVehicle,actions,paint,inspection,held});
`
assert.ok(code.includes(marker))
fs.writeFileSync(tmp,code.replace(marker,probe+marker))
;(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--enable-unsafe-swiftshader']})
 try{
 const errors=[],p=await b.newPage({viewport:{width:1280,height:720},offline:true})
 p.setDefaultTimeout(60000)
 p.on('pageerror',e=>{console.log('PAGE',e.stack?.slice(0,700));errors.push(e.message)})
 p.on('console',m=>{if(m.type()==='error'||/INVALID_|Error|WebGL.*warning/i.test(m.text())){console.log(m.type(),m.text().slice(-640));if(m.type()==='error'||/INVALID_/.test(m.text()))errors.push(m.text().slice(0,80))}})
 p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 const press=k=>p.keyboard.press(k),hold=(k,t)=>p.keyboard.down(k).then(()=>p.waitForTimeout(t)).then(()=>p.keyboard.up(k))
 const read=()=>p.evaluate(()=>__audi())
 const ss=async label=>{await p.waitForTimeout(450);console.log(label,await read());await p.screenshot({path:path.join(folder,label+'.jpg'),quality:95})}
 const open=async hash=>{
    await p.goto(pathToFileURL(tmp).href+hash,{timeout:100000})
    await p.waitForFunction(()=>window.__audi&&!document.querySelector('#vd-loading'),null,{timeout:90000})
 }
 const waitCar=key=>p.waitForFunction(k=>window.__audi().key===k&&!__audi().load,key)
 await open('#r26-inspect')
 await ss('R26_grid')
 await press('g');await ss('R26_wing')
 await p.keyboard.down('Shift');await ss('R26_aero')
 assert.ok((await read()).wing>.19&&(await read()).flap>.1);await p.keyboard.up('Shift')
 await press('p');await press('c');await ss('R26_pilot')
 await p.keyboard.down('z');await ss('R26_lcd');await p.keyboard.up('z')
 await p.keyboard.down('w');await p.keyboard.down('x');await p.keyboard.down('Shift')
 await p.waitForFunction(()=>__audi().speed>38)
 await ss('R26_straight')
 await p.keyboard.up('Shift');await p.keyboard.up('x')
 await p.keyboard.down('a');await p.waitForTimeout(130);console.log('turn',await read());await p.keyboard.up('a');await p.keyboard.up('w')
 await press('Escape');await press('v');await waitCar('r26-27');await ss('27_pilot')
 await press('c');await press('p');await ss('27_grid')
 await press('g');await p.keyboard.down('Shift');await ss('27_aero');await p.keyboard.up('Shift')
 await press('p');await press('b');await ss('27_pit')
 await press('b');await press('w');await hold('w',1250);await ss('27_drive')
 assert.ok((await read()).speed>3)
 await press('Escape');await press('v');await waitCar('w11');await ss('return')
 assert.deepEqual(errors,[])
 console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(tmp,{force:true}))
