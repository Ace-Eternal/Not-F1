// Codex · 2026-12-26。离线核对图集的图像、操作、手机布局和本地入口。
'use strict';
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const base=path.resolve(__dirname,'..'),preview=process.argv.includes('--layout');
const entry=path.resolve(process.argv[2]&&!process.argv[2].startsWith('--')?process.argv[2]:path.join(base,'index.html'));
const target=path.join(base,'work/inspect');
async function run(){
 const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM,headless:true});
 const errors=[],dimensions=[],tested=[],files=[],studio=[];
 fs.mkdirSync(target,{recursive:true});
 try{
  const p=await browser.newPage({viewport:{width:1440,height:930},offline:true});
  p.setDefaultTimeout(16000);
  p.on('pageerror',e=>errors.push(e.message.slice(-320)));
  p.on('request',r=>{if(!/^(file|data|blob|about):/.test(r.url()))errors.push(r.url())});
  p.on('requestfailed',r=>{if(!preview&&r.failure()?.errorText!=='net::ERR_ABORTED')errors.push(r.url()+' '+r.failure()?.errorText)});
  await p.goto(pathToFileURL(entry).href);
  const photo=name=>p.screenshot({path:path.join(target,'Page'+name+'.jpg'),quality:90});
  const split=p.locator('#split');
  for(const [width,height] of [[1440,930],[1180,820],[820,870],[390,844],[360,740],[320,690]]){
    await p.setViewportSize({width,height});
    const out=await p.evaluate(()=>{
      const cut=[];
      for(const e of document.querySelectorAll('nav,section,.tile, .actions a, .bindings, .tabs, .fine a, .facts,footer')){
       const r=e.getBoundingClientRect();
       if(r.width&&(r.left<-.5||r.right>innerWidth+.5))cut.push(e.className)
      }
      return {width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,cut}
    });
    dimensions.push(out);console.log(out);assert(out.overflow<2&&!out.cut.length);
    if([1440,820,390].includes(width))await photo(String(width))
  }
  if(preview)return;
  await p.setViewportSize({width:1440,height:930});
  for(const b of await p.locator('#pairs button').all()){
    await b.click();
    const sizes=await p.locator('#split img').evaluateAll(imgs=>Promise.all(imgs.map(async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight]})));
    assert.deepEqual(sizes,[[2560,1440],[2560,1440]]);
    for(const key of ['Home','End','ArrowLeft']){
      await split.press(key);
      assert.equal(await split.getAttribute('aria-valuenow'),String({Home:0,End:100,ArrowLeft:98}[key]))
    }
    await split.scrollIntoViewIfNeeded();
    const r=await split.boundingBox(),y=r.y+r.height*.54;
    await p.mouse.move(r.x+.15*r.width,y);await p.mouse.down();
    await p.mouse.move(r.x+.59*r.width,y,{steps:4});await p.mouse.up();
    assert.equal(await split.getAttribute('aria-valuenow'),'59');
    tested.push(await b.textContent());
    if(tested.length===3)await photo('Split')
  }
  const entryLinks=await p.locator('a[href]').evaluateAll(els=>els.map(e=>e.href));
  for(const url of entryLinks.filter(u=>u.startsWith('file:')))assert(fs.existsSync(fileURLToPath(url)),url);
  // 以浏览器合成后的实际像素复核分界线两端。透明层若遮住精修图，只靠计数和可见性无法发现。
  const divider=p.locator('#dual'),toggle=p.locator('#toggle');
  const examine=async (link,width,height)=>{
    const area=await p.locator('#plate').boundingBox();
    const clip={x:Math.floor(area.x+.18*area.width),y:Math.floor(area.y+.22*area.height),
      width:Math.floor(.64*area.width),height:Math.floor(.53*area.height)};
    const picture=()=>p.screenshot({clip});
    const full=await picture();
    await toggle.click();assert(await divider.isVisible());
    const [source,w,h]=await p.locator('#stock').evaluate(async el=>{await el.decode();return [el.src,el.naturalWidth,el.naturalHeight]});
    assert.equal(source,await p.locator('#stockLink').evaluate(a=>a.href));
    const tag=path.basename(fileURLToPath(link),'.png');
    assert.equal(path.basename(fileURLToPath(source)),tag+'.jpg');
    assert.deepEqual([w,h],[width,height]);
    assert.equal(await divider.evaluate(el=>getComputedStyle(el).backgroundColor),'rgba(0, 0, 0, 0)');
    await divider.press('Home');assert.equal(await divider.getAttribute('aria-valuenow'),'0');
    const fresh=await picture();
    // 浏览器将图片合成为不同图层时，偶有单通道 1 级舍入差。按解码后的 RGB 数值比较。
    const [mean,peak]=await p.evaluate(async pair=>{
      const [a,b]=await Promise.all(pair.map(async png=>{
        const img=new Image();img.src='data:image/png;base64,'+png;await img.decode();
        const cvs=document.createElement('canvas');cvs.width=img.width;cvs.height=img.height;
        const ctx=cvs.getContext('2d');ctx.drawImage(img,0,0);
        return ctx.getImageData(0,0,img.width,img.height).data
      }));
      let total=0,max=0;
      for(let i=0;i<a.length;i+=4){
        const diff=Math.max(...[0,1,2].map(k=>Math.abs(a[i+k]-b[i+k])));
        max=Math.max(max,diff);total+=diff
      }
      return [total*4/a.length,max]
    },[full.toString('base64'),fresh.toString('base64')]);
    assert(mean<.08&&peak<=2,tag+' 精修图显示误差 '+mean+' / '+peak);
    await divider.press('End');assert.equal(await divider.getAttribute('aria-valuenow'),'100');
    assert(!full.equals(await picture()),tag+' 无原件变化');
    await divider.press('ArrowLeft');assert.equal(await divider.getAttribute('aria-valuenow'),'98');
    const r=await divider.boundingBox();await p.mouse.move(r.x+.81*r.width,r.y+.5*r.height);
    await p.mouse.down();await p.mouse.move(r.x+.46*r.width,r.y+.45*r.height,{steps:4});await p.mouse.up();
    assert.equal(await divider.getAttribute('aria-valuenow'),'46');
    assert.equal(link,await p.locator('#large').evaluate(el=>el.src));
    if(['Hero','Driver','Service','Brake','DRS','Top'].includes(tag))await photo('Compare-'+tag);
    await toggle.click();assert(!await divider.isVisible());
    studio.push({tag,width,height,mean,peak})
  };
  if(process.argv.includes('--probe')){
    await p.goto(pathToFileURL(entry).href+'#model-Top');await toggle.click();
    const sample=await p.locator('#large').evaluate(async el=>{await el.decode();return [el.src,el.naturalWidth,el.naturalHeight]});
    await examine(...sample);assert.deepEqual(errors,[]);console.log('DIVIDER PIXELS OK',studio);return
  }
  for(const [tab,wall] of [['series','plates'],['runs','track']]){
    for(const button of await p.locator('#'+tab+' button').all()){
      await button.click();const text=await button.textContent();
      const count=await p.locator('#'+wall+' .tile').count();
      const thumbs=await p.locator('#'+wall+' img').evaluateAll(els=>Promise.all(els.map(async img=>{img.loading='eager';await img.decode();return img.naturalWidth})));
      assert(thumbs.every(w=>w===864));
      await p.locator('#'+wall+' .tile').first().click();
      const modal=p.locator('dialog');
      assert(await modal.isVisible());
      for(let i=0;i<count;i++){
        if(i)await p.keyboard.press('ArrowRight');
        const [link,width,height]=await p.locator('#large').evaluate(async el=>{await el.decode();return [el.src,el.naturalWidth,el.naturalHeight]});
        assert.equal(link,await p.locator('#raw').evaluate(a=>a.href));
        assert(wall==='plates'?width>=2880:width===1920&&height===1080);
        if(wall==='plates')await examine(link,width,height);
        else assert(!await toggle.isVisible());
        files.push([path.basename(fileURLToPath(link)),width,height])
      }
      console.log(text,count,'OK');await p.keyboard.press('Escape');assert(!await modal.isVisible())
    }
  }
  assert.equal(files.length,62);assert.equal(new Set(files.map(f=>f[0])).size,62);assert.equal(tested.length,5);
  assert.equal(studio.length,30);assert.equal(new Set(studio.map(f=>f.tag)).size,30);
  await p.setViewportSize({width:390,height:844});
  await p.locator('#track .tile').first().click();
  assert(await p.locator('dialog').isVisible());await p.locator('#next').click();await p.locator('#close').click();
  assert(!await p.locator('dialog').isVisible());
  const touch=await browser.newPage({offline:true,hasTouch:true,isMobile:true,viewport:{width:390,height:844}});
  await touch.goto(pathToFileURL(entry).href+'#compare');
  const slider=touch.locator('#split');await slider.scrollIntoViewIfNeeded();const rect=await slider.boundingBox();
  await touch.touchscreen.tap(rect.x+.28*rect.width,rect.y+rect.height*.45);
  assert(Math.abs(Number(await slider.getAttribute('aria-valuenow'))-28)<=1);
  await touch.goto(pathToFileURL(entry).href+'#model-Service');
  const compare=touch.locator('#dual');
  await compare.waitFor({state:'visible'});
  await touch.locator('#stock,#large').evaluateAll(els=>Promise.all(els.map(img=>img.decode())));
  const frame=await compare.boundingBox();
  await touch.touchscreen.tap(frame.x+.67*frame.width,frame.y+.38*frame.height);
  assert(Math.abs(Number(await compare.getAttribute('aria-valuenow'))-67)<=1);
  await touch.locator('#next').tap();assert.equal(await touch.locator('#name').textContent(),'中空半轴');
  await touch.locator('#close').tap();
  await touch.goto(pathToFileURL(entry).href+'#game-Speed');
  await touch.locator('dialog').waitFor({state:'visible'});
  assert.equal(await touch.locator('#name').textContent(),'直道加速');
  assert(!await touch.locator('#toggle').isVisible());
  // 打开离线视频的真实链接，检查 Chrome 可解码画面及向后跳转。
  await p.setViewportSize({width:1440,height:930});
  const [player]=await Promise.all([p.waitForEvent('popup'),p.locator('#film').click()]);
  await player.waitForFunction(()=>document.querySelector('video')?.readyState>=2);
  const film=await player.locator('video').evaluate(async v=>{
    v.muted=true;v.pause();
    const positions=[];
    for(const t of [1.6,11.2,16.5,27.5,36,41.5,2]){
      await new Promise((resolve,reject)=>{
        v.onseeked=resolve;v.onerror=()=>reject(new Error('视频解码失败'));v.currentTime=t
      });
      positions.push(v.currentTime)
    }
    return {width:v.videoWidth,height:v.videoHeight,duration:v.duration,positions}
  });
  assert.equal(film.width,1920);assert.equal(film.height,1080);assert(Math.abs(film.duration-42)<.02);
  assert.deepEqual(film.positions,[1.6,11.2,16.5,27.5,36,41.5,2]);
  await player.close();console.log('VIDEO OK',film.width,film.height,film.duration);
  assert.deepEqual(errors,[]);
  const name=entry.includes('unpack')?'gallery-zip':'gallery';
  fs.writeFileSync(path.join(base,'checks',name+'.json'),JSON.stringify({dimensions,tested,files,studio,film,errors,touch:true},null,1));
  console.log('GALLERY OK')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
