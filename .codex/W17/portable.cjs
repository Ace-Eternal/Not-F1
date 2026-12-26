// 2026-12-26 · Codex。仅通过解压后的车库和图集打开驾驶入口，检查实际网页的链接和资源。
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('playwright-core');
const dir=path.resolve('W17/work/unpacked');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,headless:true,args:['--enable-gpu','--ignore-gpu-blocklist']});
 try{
  const p=await browser.newPage({offline:true,viewport:{width:1600,height:900},reducedMotion:'reduce'});
  const errors=[],scripts=[];
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-300))});
  p.on('request',r=>{
   const u=r.url();if(/^http/.test(u))errors.push(u);
   if(u.startsWith('file:')){
     const f=fileURLToPath(u);
     if(!f.startsWith(dir+path.sep))errors.push(f);
     if(f.endsWith('.js'))scripts.push(path.basename(f))
   }
  });
  p.setDefaultTimeout(100000);
  await p.goto(pathToFileURL(path.join(dir,'Garage/index.html')).href);
  const thumbs=await p.locator('article img').evaluateAll(imgs=>imgs.map(im=>im.naturalWidth));
  assert.equal(thumbs.length,8);assert.ok(thumbs.every(x=>x>0));
  const tile=p.locator('article').filter({hasText:'W17 · 63'});
  await tile.getByText('图集').click();
  await p.waitForURL(/W17\/index.html$/);
  await p.getByText('进入赛道').click();
  await p.waitForURL(/index.html#w17$/);
  await p.waitForFunction(()=>!document.getElementById('vd-loading')&&document.body.innerText.includes('W17'));
  await p.keyboard.press('c');await p.keyboard.down('w');
  await p.waitForTimeout(2600);
  await p.screenshot({path:'.codex/W17/offline.jpg',quality:95});
  await p.keyboard.up('w');
  assert.ok(scripts.includes('mercedes_w17_detail.js')&&!scripts.includes('mercedes_w17.js'));
  assert.deepEqual(errors,[]);
  console.log('PASS',thumbs.length,'thumbnails, W17 gallery and driving, loaded',scripts,'errors',errors)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
