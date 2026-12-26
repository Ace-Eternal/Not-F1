// Codex · 2026-12-26。未修改的 file:// 入口，使用浏览器的实际时钟、键盘与 HUD。
'use strict';
const {chromium}=require('playwright-core'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const base=path.resolve(__dirname,'..'),entry=path.resolve(process.argv[2]||path.join(base,'../Play/W14.html'));
const folder=path.join(base,'work/game');
async function drive(){
 const browser=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader']});
 fs.mkdirSync(folder,{recursive:true});
 const report={entry:path.basename(entry),states:[],errors:[]};
 try{
  const p=await browser.newPage({offline:true,viewport:{width:1600,height:900}});
  p.setDefaultTimeout(120000);
  const fail=e=>{console.error(e);report.errors.push(e)};
  p.on('pageerror',e=>fail(e.message.slice(-350)));
  p.on('console',m=>{if(m.type()==='error')fail(m.text().slice(-350))});
  p.on('request',r=>{if(!/^(file|data|blob|about):/.test(r.url()))fail(r.url().slice(0,160))});
  const open=async name=>{
    await p.goto('about:blank');
    const hash=entry.endsWith('W14.html')?'#'+name:'#w14-'+name;
    await p.goto(pathToFileURL(entry).href+hash,{waitUntil:'domcontentloaded',timeout:150000}).catch(e=>{if(!e.message.includes('interrupted'))throw e});
    await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.querySelector('#vd97 .model')?.textContent.includes('W14'));
    assert.equal(new URL(p.url()).hash,'#w14-'+name)
  };
  async function sample(tag,save=false){
    const out=await p.evaluate(()=>Object.fromEntries(['model','power','hybridReadout','flap','clock','pitBoard'].map(id=>[id,document.querySelector('#vd97 .'+id)?.innerText])));
    report.states.push({tag,...out});console.log(tag,JSON.stringify(out));
    if(save)await p.screenshot({path:path.join(folder,'Live'+tag+'.jpg'),quality:96,timeout:40000});
    assert.deepEqual(report.errors,[]);return out
  }
  const key=k=>p.keyboard.press(k),down=k=>p.keyboard.down(k),up=k=>p.keyboard.up(k);
  await open('cockpit');const grid=await sample('Start');assert.match(grid.model,/44/);assert.match(grid.power,/8 SPEED/);
  if(process.argv.includes('--performance')){
   // 使用 Circuit/source/check_performance.cjs 的帧间隔统计方法。保留实际游戏循环和计时器。
   await key('o');await p.waitForTimeout(2200);
   const stats=[];
   for(const [mode,view] of [['AUTO','cockpit'],['AUTO','chase'],['FAST','chase'],['FINE','chase'],['FINE','cockpit'],['AUTO','cockpit']]){
    if(stats.length&&mode!==stats.at(-1).mode)await key('k');
    if(stats.length&&view!==stats.at(-1).view)await key('c');
    await p.waitForFunction(mode=>document.querySelector('#vd97 .graphics span')?.textContent===mode,mode);
    await p.waitForTimeout(900);
    const metrics=await p.evaluate(async()=>{
      const intervals=[],canvas=document.querySelector('#race'),gl=canvas.getContext('webgl2');
      const ext=gl.getExtension('WEBGL_debug_renderer_info');
      const current=()=>document.querySelector('#vd97 .clock').textContent;
      const from=current();
      let first,prev;
      await new Promise(done=>{
        function capture(t){
          if(first===undefined)first=t;else intervals.push(t-prev);
          prev=t;
          if(t-first<6000)requestAnimationFrame(capture);else done()
        }
        requestAnimationFrame(capture)
      });
      intervals.sort((a,b)=>a-b);
      return {viewport:[innerWidth,innerHeight],buffer:[canvas.width,canvas.height],dpr:devicePixelRatio,
        from,to:current(),count:intervals.length,ms:prev-first,averageFPS:1000*intervals.length/(prev-first),
        p95ms:intervals[Math.floor(intervals.length*.95)],over50ms:intervals.filter(n=>n>50).length,
        lost:gl.isContextLost(),error:gl.getError(),renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}
    });
    assert(metrics.count>1&&!metrics.lost&&!metrics.error&&metrics.from!==metrics.to);
    stats.push({mode,view,...metrics});console.log(mode,view,metrics.from,metrics.to,metrics.averageFPS.toFixed(1),metrics.p95ms.toFixed(1));
    await p.screenshot({path:path.join(folder,'Run'+stats.length+'.jpg'),quality:96})
   }
   await key('o');
   assert.deepEqual(report.errors,[]);
   fs.writeFileSync(path.join(base,'checks',entry.includes('unpack-')?'performance-zip.json':'performance.json'),
     JSON.stringify({browser:browser.version(),stats,errors:report.errors},null,2));
   console.log('W14 FRAME CHECK OK');return
  }
  await down('w');await down('x');await down('Shift');
  await p.waitForFunction(()=>/DRS OPEN.*X/.test(document.querySelector('#vd97 .flap').textContent));
  const launch=await sample('Power',true);assert(!launch.hybridReadout.includes('DAS'));
  await up('x');await p.waitForFunction(()=>!document.querySelector('#vd97 .flap').textContent.includes('X'));
  await up('w');await down('s');
  await p.waitForFunction(()=>!document.querySelector('#vd97 .flap').textContent.includes('OPEN'));
  await down('a');await p.waitForTimeout(260);await sample('Brake',true);
  await up('Shift');await up('a');await up('s');
  await open('pit');
  const waitPit=label=>p.waitForFunction(s=>{
    const el=document.querySelector('#vd97 .pitBoard');
    return el&&!el.hidden&&el.querySelector('b').textContent.startsWith(s)
  },label,{timeout:60000});
  await waitPit('PIT PRACTICE');await down('w');
  for(const label of ['PIT IN','BOX','HOLD','GO','MERGE LEFT','PIT OUT']){
   await waitPit(label);
   if(label==='BOX'||label==='HOLD')await key('c');
   if(label==='HOLD'){await p.waitForTimeout(1080);await sample('Stop',true)}
   else await sample(label)
  }
  await up('w');assert.deepEqual(report.errors,[]);
  const tag=entry.includes('unpack')?'release':'road';
  fs.writeFileSync(path.join(base,'checks',tag+'.json'),JSON.stringify(report,null,2));
  console.log('W14 LIVE OK')
 }finally{await browser.close()}
}
drive().catch(e=>{console.error(e);process.exitCode=1})
