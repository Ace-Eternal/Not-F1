const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
(async()=>{
const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']});
const file=path.resolve('.garage-check.html');
try{
const src=fs.readFileSync('index.html','utf8').replace('tick(0);\n\n\n})','window.probe=()=>[carKeys[selection],car.ready,state.speed,car.root.getObjectByName("SpinFL")?.rotation.x,options.view,options.inspect];tick(0);\n\n\n})');
fs.writeFileSync(file,src);
const p=await b.newPage({viewport:{width:880,height:495},offline:true});
p.on('pageerror',e=>console.log('ERROR',e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,240))});
await p.goto('file://'+file+'#w17',{timeout:90000});
for(const name of ['w17','mac26','w14','e20','sf26','rb22']){
 const press=k=>p.keyboard.press(k);
 if(name!=='w17'){await press('Escape');await press('v')}
 await p.waitForFunction(n=>window.probe?.()[1]&&probe()[0]===n,name);
 if((await p.evaluate(()=>probe()))[4]===0)await press('c');
 await p.waitForTimeout(550);
 await p.screenshot({path:'/tmp/garage-cab-'+name+'.jpg'});
 await p.keyboard.down('w');await p.waitForTimeout(1600);await p.keyboard.up('w');
 console.log(name,await p.evaluate(()=>probe()));
 if(!(await p.evaluate(()=>probe()[2]>0)))throw Error('not driving '+name)
}
}finally{await b.close();if(fs.existsSync(file))fs.unlinkSync(file)}})()
