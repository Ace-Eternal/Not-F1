const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..'),folder=path.join(root,'RB22/work/game')
fs.mkdirSync(folder,{recursive:true})
const entry=path.resolve(process.argv[2]||'../.rb22-preview.html'),tmp=path.join(path.dirname(entry),'.rb22-probe-'+process.pid+'.html')
const marker='tick(0);\n\n\n})'
const probe=`window.checkRB=()=>({key:carKeys[selection],view:options.view,studio:options.studio,inspect:options.inspect,ready:!!car.ready,paused:options.paused,pit:state.pit?.practice,gear:state.gear,speed:state.speed,angle:state.steer,spin:car.rig?.SpinFL?.rotation.x,steering:car.rig?.Rack?.rotation.z,flap:car.rig?.FrontFlapL?.rotation.x,wing:car.rig?.RearFlap?.rotation.x,energy:state.energy,boost:state.boost,quality,started:state.started,tri:renderer.info.render.triangles,load:audiSwitching});
window.rb={get car(){return car},get state(){return state},options,actions,paint,inspection,held,carKeys,nextVehicle};\n`
function inject(){let code=fs.readFileSync(entry,'utf8');assert.ok(code.includes(marker));fs.writeFileSync(tmp,code.replace(marker,probe+marker))}
inject();
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--enable-unsafe-swiftshader']})
 try{
 const errors=[],p=await b.newPage({viewport:{width:1440,height:810},offline:true})
 p.setDefaultTimeout(80000)
 p.on('pageerror',e=>{console.log('PAGE',e.stack?.slice(0,540));errors.push(e.message)})
 p.on('console',m=>{if(m.type()==='error'||/INVALID_|Error|WebGL.*warning/i.test(m.text())){console.log(m.type(),m.text().slice(-450));if(m.type()==='error'||/INVALID_/.test(m.text()))errors.push(m.text().slice(0,80))}})
 p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())})
 const status=async()=>await p.evaluate(()=>checkRB()),shot=async key=>{await p.waitForTimeout(450);await p.screenshot({path:path.join(folder,key+'.jpg'),quality:95});console.log(key,JSON.stringify(await status()))},press=k=>p.keyboard.press(k);
 if(process.env.RACE){
 await p.goto(pathToFileURL(tmp).href+'#race');
 await p.selectOption('#gpCount','2');
 await p.locator('.gpModel').nth(0).selectOption('rb22');
 await p.locator('.gpModel').nth(1).selectOption('rb22');
 await p.click('.gpStart');await p.waitForFunction(()=>checkRB().key==='rb22'&&checkRB().ready&&document.querySelector('#gpPanel').hidden);
 await shot('double');await press('c');await shot('start');
 assert.deepEqual(errors,[]);console.log('GP OK');return
 }
 await p.goto(pathToFileURL(tmp).href+'#rb22-inspect');
 await p.waitForFunction(()=>window.checkRB?.().ready===true);
 await shot('grid');
 await press('l');await p.waitForTimeout(1200);await shot('studio');
 await press('c');await p.waitForTimeout(800);await shot('profile');
 await press('l');
 assert.equal((await status()).key,'rb22');
 await press('g');await shot('front');await p.keyboard.down('Shift');await p.keyboard.down('a');await shot('active');assert.ok((await status()).wing>.15);
 await p.keyboard.up('a');await p.keyboard.up('Shift');
 await p.evaluate(()=>rb.inspection.rb22View(4));await shot('wheel');
 await p.evaluate(()=>rb.inspection.rb22View(13));await shot('helmet');
 await press('p');await press('c');await shot('cab');
 await p.keyboard.down('w');await p.waitForFunction(()=>checkRB().speed>5);await p.keyboard.down('d');await p.waitForTimeout(275);await shot('steer');await p.keyboard.up('d');await p.keyboard.up('w');
 assert.ok(Math.abs((await status()).spin)>.0001);await press('Escape');await press('v');
 await p.waitForFunction(()=>checkRB().key!=='rb22');console.log('switch',JSON.stringify(await status()));
 assert.deepEqual(errors,[]);console.log('OK')
 }finally{await b.close();fs.unlinkSync(tmp)}
})().catch(e=>{console.error(e);process.exitCode=1})
