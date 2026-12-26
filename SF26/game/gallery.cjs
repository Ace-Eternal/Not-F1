// Exercise the actual local files without an HTTP server.
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL,fileURLToPath}=require('node:url'),assert=require('node:assert/strict');
const original=path.resolve(__dirname,'..'),source=path.resolve(process.env.GALLERY||path.join(original,'index.html')),out=path.join(original,'work/inspection');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']});
 try{
  const errors=[],missing=new Set(),log=[];
  const p=await browser.newPage({offline:true,viewport:{width:1440,height:900}});
  p.setDefaultTimeout(20000);
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,180))});
  p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errors.push(r.url())});
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  const check=async()=>{
    const links=await p.evaluate(()=>[...document.querySelectorAll('a[href],img[src],video[src],link[href],script[src]')].flatMap(el=>[el.href,el.src,el.poster].filter(Boolean)));
    for(const url of links)if(url.startsWith('file:')&&!fs.existsSync(fileURLToPath(url)))missing.add(fileURLToPath(url))
  };
  const go=async name=>{await p.goto(pathToFileURL(source).href+'#'+name);await p.waitForFunction(()=>document.querySelector('#split').dataset.pair)};
  const screenshot=async name=>{await p.screenshot({path:path.join(out,name+'.jpg'),quality:96})};
  const light=async()=>{
     await p.waitForFunction(()=>document.getElementById('lightbox').open);
     return p.evaluate(async()=>{const i=document.getElementById('lightimage');await i.decode();return [i.naturalWidth,i.naturalHeight,i.alt]})
  };
  await go('studio');await check();await screenshot('desktop');
  let count=0;
  for(let group=0;group<4;group++){
     await p.locator('#groups button').nth(group).click();
     const bar=p.locator('#negatives button'),qty=await bar.count();
     for(let n=0;n<qty;n++){
       await bar.nth(n).click();
       await p.waitForFunction(()=>document.querySelector('#hero').src.split('frames/')[1].replace('.webp','.png')===document.getElementById('source').href.split('/previews/')[1]);
       await p.evaluate(async()=>Promise.all(Array.from(document.querySelectorAll('#negatives img,#hero')).map(i=>i.decode())));
       await p.locator('#enlarge').click();const [w,h,title]=await light();await check();
       assert.ok(w>=2304&&h>950);assert.equal((await p.locator('#source span').innerText()).replace(/[^0-9]/g,''),String(w));
       if(!count){
         await p.locator('#zoom').click();assert.ok(await p.locator('#lightstage').evaluate(i=>i.scrollWidth>i.clientWidth&&i.scrollHeight>i.clientHeight));
         await p.keyboard.press('ArrowRight');assert.notEqual((await light())[2],title);await p.keyboard.press('ArrowLeft');
         assert.equal((await light())[2],title)
       }
       await p.keyboard.press('Escape');count++
     }
  }
  assert.equal(count,27);
  await p.keyboard.press('ArrowRight');assert.equal(await p.locator('#shot-title').innerText(),'左前全景');
  await go('compare');
  for(let n=0;n<8;n++){
     await p.locator('#choices button').nth(n).click();
     await p.waitForFunction(()=>!document.getElementById('split').hasAttribute('aria-busy'));
     const shape=await p.evaluate(async()=>Promise.all(['before','after'].map(async name=>{
       const im=document.getElementById(name);await im.decode();return [im.naturalWidth,im.naturalHeight]
     })));
     assert.deepEqual(shape,[[2304,1296],[2304,1296]]);await check();
     const r=await p.locator('#split').boundingBox();
     await p.mouse.move(r.x+r.width*.49,r.y+r.height*.4);await p.mouse.down();await p.mouse.move(r.x+r.width*.28,r.y+r.height*.4,{steps:3});await p.mouse.up();
     assert.equal(await p.locator('#split').getAttribute('aria-valuenow'),'28');
     await p.locator('#split').press('ArrowRight');assert.equal(await p.locator('#split').getAttribute('aria-valuenow'),'30');
     await p.locator('#split').press('Home');assert.equal(await p.locator('#split').getAttribute('aria-valuenow'),'0');
     await p.locator('#split').press('End');assert.equal(await p.locator('#split').getAttribute('aria-valuenow'),'100');
     await p.locator('#split').press('Enter');assert.equal(await p.locator('#split').getAttribute('aria-valuenow'),'50');
     if(n===5)await screenshot('compare')
  }
  await go('track');
  const video=await p.evaluate(async()=>{
     const v=document.getElementById('film');v.muted=true;await v.play();v.pause();
     const checks=[];
     for(const target of [3,39,73]){
       const once=new Promise((res,rej)=>{v.onseeked=()=>res(true);v.onerror=()=>rej(v.error)});v.currentTime=target;await once;
       checks.push([v.currentTime,v.readyState])
     }
     return {width:v.videoWidth,height:v.videoHeight,duration:v.duration,checks}
  });
  assert.ok(video.width===1920&&video.height===1080&&Math.abs(video.duration-4576/60)<.002);
  await screenshot('track');
  for(const b of await p.locator('#captures button').all()){
    await b.click();const shot=await light();assert.ok(shot[0]>=1600);await p.locator('#closebox').click()
  }
  assert.equal(await p.locator('#captures button').count(),9);
  for(const [width,height] of [[1920,1080],[1366,768],[1024,768],[820,1180],[390,844],[320,640]]){
    await p.setViewportSize({width,height});
    for(const name of ['studio','compare','track','files']){
      await p.locator('nav [href="#'+name+'"]').click();
      await p.waitForTimeout(60);const layout=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,document.getElementById('split').getBoundingClientRect().bottom]);
      assert.ok(layout[0]<=layout[1],name+' '+layout.join(' '));
      if(name==='compare'&&width>920)assert.ok(layout[2]<=height+1,JSON.stringify({width,layout}));
      if(width===390||width===1366)await screenshot(name+'-'+width)
    }
    log.push([width,height])
  }
  await check();console.log(JSON.stringify({count,pairs:8,photos:9,video,viewports:log,errors,missing:[...missing]}));
  assert.deepEqual(errors,[]);assert.deepEqual([...missing],[]);
  console.log('GALLERY OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
