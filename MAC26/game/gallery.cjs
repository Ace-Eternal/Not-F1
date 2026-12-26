// 2026-12-26 · Codex。图集和车库在 file 协议下运行，测试对照、放大、键盘及手机排版。
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core'),{pathToFileURL,fileURLToPath}=require('node:url');
const base=path.resolve(__dirname,'..'),entry=path.resolve(process.argv[2]||path.join(base,'index.html'));
const folder=path.join(base,'work/gallery'),quick=!!process.env.DRAFT;
fs.mkdirSync(folder,{recursive:true});
const verifyLinks=async p=>{
 const links=await p.locator('a').evaluateAll(a=>a.map(el=>el.href));
 for(const href of links){
   assert(href.startsWith('file:'),href);assert(fs.existsSync(fileURLToPath(href)),href)
 }
};
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM});
 try{
  for(const width of [1536,390,320]){
   const height=width===1536?960:844,errors=[];
   const p=await b.newPage({viewport:{width,height},offline:true,isMobile:width<500,hasTouch:width<500});
   p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errors.push(r.url())});
   p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-200))});
   const shot=name=>p.screenshot({path:path.join(folder,name+width+'.jpg'),quality:94});
   const checkWidth=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'溢出 '+width);
   const decode=async css=>p.locator(css).evaluateAll(async els=>Promise.all(els.map(async img=>{
    img.loading='eager';await img.decode();return [img.naturalWidth,img.naturalHeight]
   })));
   await p.goto(pathToFileURL(entry).href);
   await checkWidth();assert.deepEqual(await decode('#cover'),[[4096,2003]]);
   await shot('home');await p.locator('[data-hero=Right]').click();
   await decode('#cover');assert.match(await p.locator('#cover').getAttribute('src'),/Right\.png/);
   await p.evaluate(()=>document.querySelector('#compare').scrollIntoView());
   const slider=p.locator('#split');await slider.focus();await slider.press('ArrowRight');
   assert.equal(await slider.inputValue(),'47');
   const rect=await slider.boundingBox(),x=rect.x+rect.width*.77,y=rect.y+rect.height*.5;
   if(width<500)await p.touchscreen.tap(x,y);else {await p.mouse.move(rect.x+rect.width*.47,y);await p.mouse.down();await p.mouse.move(x,y,{steps:8});await p.mouse.up()}
   assert(Math.abs(Number(await slider.inputValue())-77)<2,'滑块');
   await shot('compare');
   if(!quick)await verifyLinks(p);
   let number=0,imgs=0;
   for(let i=0;i<(quick?1:4);i++){
    await p.locator('.variants button').nth(i).click();
    const view=p.locator('#view'),n=await view.locator('option').count();
    assert.equal(n,[12,10,5,3][i]);await checkWidth();
    for(let j=0;j<(width===1536?n:1);j++){
     await view.selectOption({index:j});const [a,z]=await decode('.comparison img');
     assert.deepEqual(a,z);assert(a[0]>1400);number++
    }
    await p.locator('[data-step="1"]').click();
    assert.equal(await view.evaluate(s=>s.selectedIndex),width===1536?0:1)
   }
   for(let i=0;i<(quick?1:5);i++){
    await p.locator('.tabs button').nth(i).click();
    const n=await p.locator('.tile').count();assert.equal(n,[8,8,10,6,14][i]);
    if(width===1536){
     const list=await decode('.tile img');assert(list.every(([w,h])=>w>=1920&&h>=1000));imgs+=list.length
    }
    await checkWidth();
    if(i===0||i===4){
      await p.evaluate(()=>document.querySelector('#archive').scrollIntoView());await shot('tiles'+i+'-');
      await p.locator('.tile').first().click();await decode('#photo');
      assert(await p.locator('dialog').isVisible());
      await p.keyboard.press('ArrowRight');await decode('#photo');
      assert.match(await p.locator('#photoTitle').innerText(),/2 \/ /);
      await p.locator('#photo').click();assert.equal(await p.locator('#canvas').getAttribute('class'),'native');
      await p.keyboard.press('Escape');assert(!(await p.locator('dialog').isVisible()))
    }
   }
   console.log('GALLERY',width,number,'comparisons',imgs,'full image decodes');
   if(!quick){
    await p.goto(new URL('../Garage/index.html',pathToFileURL(entry)).href);
    const card=p.locator('article').filter({hasText:'MAC-26'});
    assert.equal(await card.count(),1);assert.match(await card.innerText(),/11/);
    const src=await card.locator('img').evaluate(async img=>{await img.decode();return img.naturalWidth});
    assert.equal(src,2304);
    const links=await card.locator('a').evaluateAll(a=>a.map(el=>el.href));
    for(const suffix of ['MAC26/index.html','index.html#mac26-inspect','index.html#mac26'])assert(links.some(l=>l.endsWith(suffix)),suffix)
   }
   assert.deepEqual(errors,[]);await p.close()
  }
  console.log('GALLERY OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
