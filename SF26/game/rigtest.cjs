// Offline local release harness. Only a temporary sibling copy exposes diagnostics.
const {chromium}=require('playwright-core'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const home=path.resolve(__dirname,'..'),out=path.join(home,'work/game'),source=path.resolve(process.env.ENTRY||'work/site/index.html');
fs.mkdirSync(out,{recursive:true});
const marker='tick(0);\n\n\n})';
const code=`window.sf={
 get car(){return car},get state(){return state},get index(){return selection},get gp(){return grandPrix},get dynamics(){return dynamics},get n(){return frame},
 carKeys,options,actions,inspection,held,scene,camera,renderer,paint,contactFor,sample,serviceLift,serviceWheelSites,makePhysics,
 status(){const v=state,r=car.rig,m=options.view;return {id:carKeys[selection],ready:car.ready,model:v.sf26,hybrid:v.r26,track:v.s,d:v.d,v:v.speed,rpm:v.rpm,gear:v.gear,steer:v.steer,shifting:v.shifting,boost:v.boost,energy:v.energy,drs:v.drs,spin:r?.SpinFL?.rotation.x,angle:r?.KingFL?.rotation.y,rack:r?.Rack?.rotation.z,front:r?.FrontFlap?.rotation.x,rear:r?.RearFlap?.rotation.x,paddle:r?.PaddleR?.rotation.y,pedal:r?.PedalR?.rotation.x,brake:r?.PedalL?.rotation.x,helmet:car.helmet?.visible,pit:v.pit?.practice,service:v.pit?.service,key:localStorage.getItem(garageKey),quality,frame,view:m,inspect:options.inspect,studio:options.studio,paused:options.paused,started:v.started,counts:car.counts,gp:grandPrix?.phase,lap:v.lap,collision:v.impact,watch:options.watch}}
};\n`;
async function run(tag,hash,job,modify=s=>s){
 let p,b,tmp;
 try{
  let data=fs.readFileSync(source,'utf8');assert.ok(data.includes(marker));
  tmp=path.join(path.dirname(source),'.sf26-'+tag+'-'+process.pid+'.html');
  fs.writeFileSync(tmp,modify(data.replace(marker,code+marker)));data=null;
  b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[]),'--enable-unsafe-swiftshader']});
  const errors=[],warnings=[],requests=[];
  p=await b.newPage({offline:true,viewport:{width:+process.env.WIDTH||1600,height:+process.env.HEIGHT||900},deviceScaleFactor:1});
  p.setDefaultTimeout(90000);
  p.on('pageerror',e=>{console.log('PAGE',e.stack?.slice(0,490));errors.push(e.message)});
  p.on('console',m=>{if(m.type()==='error'||/INVALID_|GL_INVALID|shader error/i.test(m.text())){console.log(m.type(),m.text().slice(-550));errors.push(m.text().slice(0,124))}else if(m.type()==='warning')warnings.push(m.text().slice(0,180))});
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());if(r.url().includes('Garage/data/'))requests.push(r.url().split('/').pop())});
  const status=()=>p.evaluate(()=>sf.status()),wait=(f,timeout=46000)=>p.waitForFunction(f,undefined,{timeout}),key=k=>p.keyboard.press(k),down=k=>p.keyboard.down(k),up=k=>p.keyboard.up(k);
  const frames=n=>p.evaluate(n=>new Promise(done=>{function loop(){if(--n>0)requestAnimationFrame(loop);else done()}requestAnimationFrame(loop)}),n);
  const shot=async(name,n=2)=>{
    if(n)await frames(n);
    await p.screenshot({path:path.join(out,name+'.jpg'),quality:97});
    const s=await status();console.log(name,JSON.stringify(s));return s
  };
  const go=async fragment=>{
    await p.goto(pathToFileURL(tmp).href+'#'+fragment);
    await wait(()=>window.sf?.car?.root!=null&&sf.n>0,100000);
  };
  const suite={p,status,wait,key,down,up,frames,shot,go,assert,requests};
  await go(hash);await job(suite);
  console.log(tag,'requested',requests,'errors',errors.length,'warnings',[...new Set(warnings)].slice(0,6));
  assert.deepEqual(errors,[]);console.log(tag,'OK')
 }finally{if(b)await b.close();if(tmp&&fs.existsSync(tmp))fs.unlinkSync(tmp)}
}
module.exports=run;
