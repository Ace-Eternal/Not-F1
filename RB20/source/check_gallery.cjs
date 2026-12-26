/* Offline regression checks for the material viewer and the optional local
   comparison. Pass an extracted project directory to check its portable edition. */
'use strict';
const {chromium}=require('playwright');
const {fileURLToPath,pathToFileURL}=require('node:url');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const car=process.argv[2]?path.resolve(process.argv[2],'RB20'):path.resolve(__dirname,'..');
const portable=Boolean(process.argv[2])||!fs.existsSync(path.join(car,'compare.html'))&&
  fs.existsSync(path.join(car,'../SHA256SUMS'));
const sizes=[[1440,900],[1920,1080],[1024,666],[825,534],[390,844],[320,650]];
async function verify(){
  const browser=await chromium.launch({executablePath:process.env.W11_CHROMIUM||undefined});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1440,height:900}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message.slice(-240)));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url().slice(0,120))});
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-240))});
    async function visit(name){
      await page.goto(pathToFileURL(path.join(car,name)).href);
      const targets=await page.evaluate(()=>[...document.links].map(a=>a.href).filter(t=>t.startsWith('file:')));
      for(const target of targets)assert(fs.statSync(fileURLToPath(target)).size,target);
    }
    async function size(width,height){
      await page.setViewportSize({width,height});
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width,'Page overflow at '+width);
    }
    await visit('livery.html');
    const total=await page.evaluate(()=>pages.map(m=>m[2].length));
    assert.deepEqual(total,[13,15,11,9]);
    const seen=new Set();
    let views=0;
    async function openImage(m,i,k){
      await page.evaluate(parts=>show(...parts,false),[m,i,k]);
      await page.waitForFunction(()=>ready||$('status').textContent.includes('无法读取'));
      const info=await page.evaluate(async()=>{
        if(!ready)throw Error($('status').textContent);
        await art.decode();
        return {w:art.naturalWidth,h:art.naturalHeight,file:art.src,link:$('raw').href,
          count:$('channels').childElementCount,filter:art.style.filter}
      });
      assert(info.w>=500&&info.h>0,info.file);
      assert.equal(info.file,info.link);
      const channels=m!==2?0:[0,1,2,3,10].includes(i)?5:3;
      assert.equal(info.count,channels);
      if(channels===5&&(k===2||k===3))assert(info.filter.includes(k===2?'#rough':'#metal'));
      seen.add(info.file);views++;
      return channels;
    }
    for(const [m,n] of total.entries()){
      for(let i=0;i<n;i++){
        const channels=await openImage(m,i,0);
        for(let k=1;k<channels;k++)await openImage(m,i,k);
      }
    }
    assert.equal(seen.size,70);assert.equal(views,80);
    await openImage(2,10,0);
    assert.equal(await page.evaluate(()=>art.naturalWidth),4096);
    for(const dims of sizes){
      await size(...dims);
      assert(await page.evaluate(()=>list.offsetHeight>=43&&stage.offsetHeight>=162));
    }
    const press=k=>page.keyboard.press(k);
    await press('1');assert.equal(await page.evaluate(()=>zoom),1);
    await press('0');assert(await page.evaluate(()=>zoom<1));
    await page.locator('#channels button').nth(3).click();
    await page.waitForFunction(()=>ready&&map===3);
    await press('ArrowRight');await page.waitForFunction(()=>ready&&part===0&&map===3);
    await page.reload();await page.waitForFunction(()=>ready&&part===0&&map===3&&mode===2);
    assert.deepEqual(errors,[]);
    console.log('Verified all 70 files, 80 views, material channels, address restoration and local links');
    if(portable)return;
    await size(1440,900);
    await visit('compare.html');
    const split=page.locator('#guide'),toggle=page.locator('#dual');
    for(let i=0;i<3;i++){
      await page.locator('.tabs button').nth(i).click();
      await page.evaluate(async()=>{
        await Promise.all([...document.images].map(img=>img.decode()));
        for(const [key,img] of [[pairs[pair][0],$('left')],[pairs[pair][1],$('right')]]){
          const a=assets[key];
          if(img.naturalWidth!==a.width||img.naturalHeight!==a.height)throw Error('Size mismatch '+key);
        }
      });
      await page.locator('.places button').nth(5).click();
      await toggle.click();
      for(const dims of sizes){
        await size(...dims);
        const a=await page.locator('#mask').boundingBox(),b=await page.locator('#after').boundingBox();
        assert.equal(a.width,b.width);assert.equal(a.x,b.x);
        assert(Math.abs(a.height-b.height)<1&&Math.abs(a.y+a.height-b.y)<1);
      }
      const p=await page.locator('#after').boundingBox();
      await page.mouse.move(p.x+p.width*.6,p.y+p.height*.4);
      await page.mouse.wheel(0,-120);await page.waitForFunction(()=>zoom>4);
      const prior=await page.evaluate(()=>[cx,cy]);
      await page.mouse.down();await page.mouse.move(p.x+p.width*.7,p.y+p.height*.6,{steps:5});await page.mouse.up();
      assert.notDeepEqual(await page.evaluate(()=>[cx,cy]),prior);
      await press('v');assert.equal(await toggle.getAttribute('aria-pressed'),'false');
      await press('0');await split.focus();await press('ArrowRight');
      assert.equal(await split.getAttribute('aria-valuenow'),'52');
      await page.locator('#showB').click();assert.equal(await split.getAttribute('aria-valuenow'),'0');
      await page.locator('#showA').click();assert.equal(await split.getAttribute('aria-valuenow'),'100');
      await page.locator('#mid').click();assert.equal(await split.getAttribute('aria-valuenow'),'50');
    }
    const shots=JSON.parse(await page.locator('#shots').textContent());
    for(const [name,file] of [['studio','wing-studio'],['circuit','wing-track']]){
      const frame=fs.readFileSync(path.join(car,'previews',file+'.jpg'));
      assert(frame.equals(Buffer.from(shots[name].split(',')[1],'base64')),'Stale '+file);
    }
    assert.deepEqual(errors,[]);
    console.log('Three image pairs, split and stacked comparison, zoom, pan and six viewport sizes passed');
  }finally{await browser.close()}
}
verify().catch(e=>{console.error(String(e).slice(-600));process.exitCode=1});
