// 2026-12-26 · Codex。在 file 协议下测试全部对照机位、原图、触屏布局和键盘操作。
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {pathToFileURL,fileURLToPath}=require('node:url'),{chromium}=require('playwright-core');
const base=path.resolve(__dirname,'..'),root=path.resolve(process.argv[2]||base);
const where=path.join(base,'work',process.argv[2]?'offline-gallery':'gallery');
fs.mkdirSync(where,{recursive:true});
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM});
 try{
  for(const [width,height] of [[1440,900],[390,844],[320,640],[860,768]]){
   const p=await browser.newPage({viewport:{width,height},offline:true,hasTouch:width<600,reducedMotion:'reduce'});
   const errors=[];
   p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
   p.on('response',r=>{if(!r.ok())errors.push(r.url())});
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-160))});
   p.setDefaultTimeout(20000);
   await p.goto(pathToFileURL(path.join(root,'index.html')).href);
   const loaded=async query=>p.locator(query).evaluateAll(async imgs=>{
     await Promise.all(imgs.map(img=>{img.loading='eager';return img.decode()}));
     return imgs.map(i=>[i.naturalWidth,i.naturalHeight])
   });
   assert.deepEqual(await loaded('#hero'),[[4096,1988]]);
   const shot=name=>p.screenshot({path:path.join(where,name+width+'.jpg'),quality:94});
   await shot('cover');
   const check=async()=>{const result=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);assert.ok(result<=1,'横向超宽 '+width+' '+result)};
   await check();
   await p.click('#heroNext');assert.match(await p.locator('#shotLabel').innerText(),/左侧/);
   await p.click('#heroZoom');await loaded('#full');await p.keyboard.press('ArrowRight');
   await loaded('#full');assert.match(await p.locator('#zoomTitle').innerText(),/右侧/);
   await p.keyboard.press('Escape');assert.equal(await p.locator('dialog').isVisible(),false);
   await p.locator('#compare').evaluate(n=>n.scrollIntoView());
   const rect=await p.locator('#ratio').boundingBox();
   await p.mouse.move(rect.x+rect.width*.49,rect.y+rect.height*.5);
   await p.mouse.down();await p.mouse.move(rect.x+rect.width*.28,rect.y+rect.height*.5,{steps:5});await p.mouse.up();
   const pos=Number(await p.inputValue('#ratio'));
   assert.ok(pos>20&&pos<35,'拖动失败 '+pos);await p.keyboard.press('ArrowRight');
   assert.equal(Number(await p.inputValue('#ratio')),pos+1);
   await p.click('#reset');assert.equal(await p.inputValue('#ratio'),'50');
   await loaded('#old,#new');await p.locator('#compare').evaluate(n=>n.scrollIntoView());await shot('compare');
   let pairs=0;
   for(let i=0;i<4;i++){
    await p.locator('#types button').nth(i).click();
    const angles=p.locator('#angles button');
    for(let j=0;j<await angles.count();j++){
     await angles.nth(j).click();
     const [a,b]=await loaded('#old,#new');assert.deepEqual(a,b);pairs++
    }
    await check()
   }
   assert.equal(pairs,18);
   for(let i=0;i<3;i++){
    await p.locator('#categories button').nth(i).click();
    assert.equal((await loaded('.card img')).length,6);
    await p.locator('.card').first().click();await loaded('#full');
    if(i===1)await shot('zoom');
    await p.click('#close');await check();
    if(i===0){await p.locator('#detail').evaluate(n=>n.scrollIntoView());await shot('parts')}
   }
   const tabs=p.locator('#gameTabs button');
   for(let i=0;i<await tabs.count();i++){await tabs.nth(i).click();await loaded('#live')}
   await p.locator('#game').evaluate(n=>n.scrollIntoView());await shot('game');await check();
   if(process.env.FINAL){
    const links=await p.locator('a[href]').evaluateAll(els=>els.map(x=>x.href));
    for(const url of links)if(url.startsWith('file:'))assert.ok(fs.existsSync(fileURLToPath(url)),url)
   }
   console.log(width,height,'pairs',pairs,'slider',pos,'parts 18, live',await tabs.count(),'errors',errors);
   assert.deepEqual(errors,[]);await p.close()
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
