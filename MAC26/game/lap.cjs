// 2026-12-26 · Codex。使用项目的驾驶器跑完实圈，核对计时、能量、转向极限和重置。
'use strict';
const {chromium}=require('playwright-core'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),entry=path.resolve(process.argv[2]||path.join(base,'../index.html'));
const probe=path.join(path.dirname(entry),'.mac26-lap-'+process.pid+'.html'),marker='tick(0);\n\n\n})';
function exercise(){
 const make=key=>makePhysics(true,true,false,false,false,false,false,false,key);
 const sim=make('mac26'),p=sim.state,driver=makeDriver(p),empty=new Set();
 const sample={prior:p.best,hybrid:p.r26,wheelbase:sim.chassis.wheelbase};
 const max={speed:0,impact:0,rpm:0,boost:0,harvest:0,steer:0},min={energy:p.energy},h=1/120;
 let i=0;
 while(i<120*240 && p.lap===1){
   sim.step(h,empty,driver());i++;
   for(const key of Object.keys(max))max[key]=Math.max(max[key],Math.abs(p[key]));
   min.energy=Math.min(min.energy,p.energy);
   if(!Number.isFinite(p.x+p.z+p.d+p.speed+p.steer+p.energy))throw Error('无效车辆状态');
 }
 const result={...sample,ticks:i,max,min,lap:p.lastLap,best:p.best,newCar:make('mac26').state.best,rb22:make('rb22').state.best,
   records:Object.keys(localStorage).filter(x=>x.startsWith('vale-dourado.1997.')&&x.endsWith('.mac26'))};
 sim.reset();
 result.reset=[p.speed,p.steer,p.drs,p.boost,p.harvest];
 const idle=make('mac26'),limit=new Set(['KeyA','ShiftLeft']);
 for(let k=0;k<360;k++)idle.step(h,limit);
 result.lock=[idle.state.steer,idle.state.drs];
 for(let k=0;k<360;k++)idle.step(h,empty);
 result.release=[idle.state.steer,idle.state.drs];
 return result
}
async function run(){
 const src=fs.readFileSync(entry,'utf8');
 assert(src.includes(marker));
 fs.writeFileSync(probe,src.replace(marker,'window.macLap='+exercise.toString()+';'+marker));
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
 try{
  const p=await b.newPage({viewport:{width:1024,height:576},offline:true}),errors=[];
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-260));if(m.text().startsWith('GL_WARNING ORIGIN'))console.log(m.text().slice(0,490))});
  // Chrome 可能报告 ANGLE 的导数警告。只记录发出该警告的程序，原样返回日志。
  await p.addInitScript(()=>{
    const proto=WebGL2RenderingContext.prototype,orig=proto.getProgramInfoLog;
    proto.getProgramInfoLog=function(program){
      const msg=orig.call(this,program);
      if(msg?.includes('X3595')){
        const fragment=this.getAttachedShaders(program).find(s=>this.getShaderParameter(s,this.SHADER_TYPE)===this.FRAGMENT_SHADER);
        const source=this.getShaderSource(fragment),lines=source.split('\n');
        console.log('GL_WARNING ORIGIN',JSON.stringify([lines.find(l=>l.includes('SHADER_NAME')),source.includes('gridPass'),lines.slice(62,69),lines.filter(l=>l.includes('for(')).slice(0,2)]))
      }
      return msg
    }
  });
  await p.goto(pathToFileURL(probe).href+'#mac26',{timeout:120000});
  await p.waitForFunction(()=>window.macLap&& !document.querySelector('#vd-loading'),null,{timeout:120000});
  const data=await p.evaluate(()=>macLap());
  console.log('LAP',JSON.stringify(data));
  assert.equal(data.prior,0);assert.equal(data.rb22,0);assert.equal(data.records.length,1);
  assert(data.hybrid&&data.lap>0&&data.newCar===data.lap&&data.best===data.lap);
  assert(Math.abs(data.wheelbase-3.400071)<1e-6);
  assert(data.max.speed>45&&data.max.steer<=Math.PI/10+1e-7&&data.max.harvest>0&&data.max.boost>0&&data.min.energy>=0);
  assert.deepEqual(data.reset,[0,0,0,0,0]);assert.deepEqual(data.release,[0,0]);
  assert(Math.abs(data.lock[0]+Math.PI/10)<1e-5&&data.lock[1]===1);
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(base,'checks/lap.json'),JSON.stringify(data,null,2)+'\n');
  console.log('LAP OK')
 }finally{await b.close()}
}
run().finally(()=>fs.rmSync(probe,{force:true})).catch(e=>{console.error(e);process.exitCode=1})
