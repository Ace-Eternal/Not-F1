const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict'),{pathToFileURL,fileURLToPath}=require('node:url');
const root=path.dirname(path.resolve(process.env.ENTRY||'../index.html'));
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--enable-unsafe-swiftshader']});
 try{
  const p=await b.newPage({offline:true,viewport:{width:1440,height:1000}}),errors=[],requested=[];
  p.setDefaultTimeout(90000);
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-215))});
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());if(r.url().includes('Garage/data/'))requested.push(r.url().split('/').pop())});
  p.on('requestfailed',r=>errors.push(r.url()));
  const file=name=>pathToFileURL(path.join(root,name)).href;
  await p.goto(file('Garage/index.html'));
  await p.evaluate(()=>Promise.all(Array.from(document.images).map(i=>i.decode())));
  const anchor=async()=>p.evaluate(()=>Array.from(document.querySelectorAll('a')).map(a=>a.href));
  const check=async()=>{for(const href of await anchor())if(href.startsWith('file:'))assert.ok(fs.existsSync(fileURLToPath(href)),href)};
  await check();
  assert.equal(await p.locator('article').count(),8);
  const ferrari=p.locator('article').filter({hasText:'SF-26 · 44'});assert.equal(await ferrari.count(),1);
  assert.equal(await ferrari.locator('img').getAttribute('src'),'previews/sf26-44.jpg');
  assert.equal(await ferrari.locator('a',{hasText:'图集'}).getAttribute('href'),'../SF26/index.html');
  await ferrari.locator('a',{hasText:'查看'}).click();
  await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.body.innerText.includes('SF-26')&&document.body.innerText.includes('STUDIO LIGHT'));
  await p.keyboard.press('l');await p.waitForFunction(()=>document.body.innerText.includes('TRACK LIGHT'));
  await p.keyboard.press('p');await p.keyboard.press('Escape');await check();
  const pauseLinks=await p.locator('.hallDoor').evaluateAll(rows=>rows.map(a=>a.getAttribute('href')));
  assert.equal(pauseLinks.length,1);
  assert.deepEqual(requested,['ferrari_sf26_44.js']);assert.deepEqual(errors,[]);
  console.log('Garage OK',JSON.stringify({cards:8,pauseLinks,requested,errors}))
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
