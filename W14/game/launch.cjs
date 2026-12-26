// 2026-12-26 · Codex。用离线 Chrome 检查车库、默认入口、查看按钮与真实按键。兼容解压目录。
const {chromium}=require('playwright-core'),{pathToFileURL}=require('node:url');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),root=path.resolve(process.argv[2]||path.dirname(base));
const out=path.join(base,'work/game');fs.mkdirSync(out,{recursive:true});
async function run(){
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,headless:true,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-unsafe-swiftshader']});
 try{
  const p=await browser.newPage({offline:true,viewport:{width:1550,height:940}}),errors=[],assets=[];
  p.setDefaultTimeout(145000);
  p.on('request',r=>{
    if(!/^(file|blob|data|about):/.test(r.url()))errors.push(r.url().slice(0,90));
    if(/Garage\/data\/mercedes_w14/.test(r.url()))assets.push(r.url())
  });
  p.on('pageerror',e=>errors.push(e.message.slice(-640)));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-540))});
  const url=file=>pathToFileURL(path.join(root,file)).href;
  await p.goto(url('Garage/index.html'));
  const garage=await p.locator('article img').evaluateAll(imgs=>Promise.all(imgs.map(async img=>{
    await img.decode();
    return img.naturalWidth
  })));
  assert(garage.length>=8&&garage.every(v=>v>0));
  console.log('ALL GARAGE PREVIEWS',garage);
  if(root.includes('unpack-')){
    const {fileURLToPath}=require('node:url');
    const links=await p.locator('a[href]').evaluateAll(els=>els.map(e=>e.href));
    for(const href of links)assert(href.startsWith('file:')&&fs.existsSync(fileURLToPath(href)),href)
  }
  const w=p.locator('article').filter({hasText:'W14 · 44'});
  assert.equal(await w.count(),1);
  const links=await w.locator('a').evaluateAll(el=>el.map(a=>a.getAttribute('href')));
  assert.deepEqual(links,['../index.html#w14-inspect','../W14/index.html','../index.html#w14-inspect','../index.html#w14']);
  const ok=await w.locator('img').evaluate(async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight]});
  assert.deepEqual(ok,[2048,1024]);
  await w.screenshot({path:path.join(out,'Garage.jpg'),quality:94});
  console.log('GARAGE',ok,links);
  await w.locator('a').filter({hasText:'图集'}).click();
  assert.equal(p.url(),url('W14/index.html'));
  await p.goto(url('Play/W14.html'),{waitUntil:'domcontentloaded'}).catch(e=>{if(!e.message.includes('interrupted'))throw e});
  await p.waitForFunction(()=>location.hash==='#w14-studio'&&!document.querySelector('#vd-loading')&&document.querySelector('.inspectStudio')?.getAttribute('aria-pressed')==='true');
  const press=k=>p.keyboard.press(k),button=p.locator('.inspectStudio');
  const active=async flag=>p.waitForFunction(flag=>document.querySelector('.inspectStudio').getAttribute('aria-pressed')===String(flag),flag);
  assert.equal(assets.length,1);assert(assets[0].endsWith('mercedes_w14_detail.js'));
  assert(await p.locator('.inspectWing').isVisible());
  assert(await button.isVisible());
  await p.waitForTimeout(1250);
  await p.screenshot({path:path.join(out,'RealStudio.jpg'),quality:95});
  await press('l');await active(false);
  await press('g');await p.waitForTimeout(140);
  await press('g');await p.keyboard.down('Shift');await p.waitForTimeout(580);
  await p.screenshot({path:path.join(out,'RealWing.jpg'),quality:95});
  await p.keyboard.up('Shift');
  await press('p');await p.waitForFunction(()=>document.querySelector('#vd97 .model')?.clientWidth>0);
  await press('p');await press('l');await active(true);
  for(let i=1;i<=17;i++){
    await press('c');
    if([7,16].includes(i)){
      await p.waitForTimeout(850);
      await p.screenshot({path:path.join(out,'Cycle'+i+'.jpg'),quality:93})
    }
  }
  await press('c');await p.waitForTimeout(335);await press('p');
  await p.locator('#vd97 .model').waitFor({state:'visible'});
  await press('Escape');
  await p.waitForFunction(()=>document.querySelector('#vd97 .paused')?.clientHeight>0);
  const desc=await p.locator('#vd97 .paused').innerText();
  assert(!desc.includes('DAS')&&desc.includes('ERS overtake')&&desc.includes('DRS'));
  await press('Escape');await press('v');
  await p.waitForFunction(()=>document.querySelector('#vd97 .model')?.textContent.includes('E20')&&!document.body.innerText.includes('LOADING'));
  await p.waitForTimeout(670);
  console.log('DEFAULT LAUNCH OK / 18 view cycle / G Shift / P L / W14 to E20 / '+assets[0]);
  assert.deepEqual(errors,[]);
  console.log('UI OK / 0 errors')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
