// 在离线页面的临时副本上锁定看车镜头，保持原车加载与着色流程。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),top=path.dirname(base);
const tag=process.argv[2]||'Before',entry=path.resolve(process.argv[3]||path.join(top,'index.html'));
const tmp=path.join(top,'.w17-shot-'+process.pid+'.html');
const shots={Left:[-1.57,.13,34,0,.55,-.35],Right:[1.57,.13,34,0,.55,-.35],
 Wheel:[-1.77,.15,7.6,-.78,.36,-1.8],Cockpit:[-.77,.95,8.9,0,.675,-.585],
 Front:[-2.82,.32,12.8,0,.29,-2.67],Rear:[.21,.21,10,0,.89,2.12],Tail:[-.48,.21,15,0,.56,1.95],
 Hero:[-2.38,.31,33,0,.52,-.45]};
(async()=>{
 const code=fs.readFileSync(entry,'utf8');
 const mark='return {toggle,orbit,stop,';
 assert.equal(code.split(mark).length,2);
 fs.writeFileSync(tmp,code.replace(mark,mark+'frame:a=>{goal.set(a);p.set(a);lensCut=dirty=snap=true},').replace('tick(0);','window.w17test={frame:inspection.frame,ready:()=>car.ready&&options.inspect&&carKeys[selection]==="w17",options};tick(0);'));
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
 try {
  const errors=[],p=await b.newPage({viewport:{width:1600,height:900},offline:true});
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(0,250))});
  p.on('request',r=>{if(/^http/.test(r.url()))errors.push(r.url())});
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-300))});
  await p.goto(pathToFileURL(tmp).href+'#w17-inspect',{timeout:90000});
  await p.waitForFunction(()=>window.w17test?.ready(),null,{timeout:60000});
  await p.waitForTimeout(900);
  for(const [k,a] of Object.entries(shots)){
   await p.evaluate(v=>{w17test.options.hud=false;w17test.frame(v)},a);
   await p.waitForTimeout(600);
   await p.screenshot({path:path.join(base,'previews','Game'+tag+k+'.jpg'),quality:96});
   console.log(tag,k,a);
  }
  assert.deepEqual(errors,[]);
 } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{if(fs.existsSync(tmp))fs.unlinkSync(tmp)});
