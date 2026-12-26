/* Optional integration test. Run with Playwright and a WebGL 2 Chromium build.
   Uses a fresh offline context. Only the page's own Web Audio mix is metered. */
'use strict';
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
const file=pathToFileURL(path.resolve(__dirname,process.argv[2]||'../../index.html')).href;
(async()=>{
  const browser=await chromium.launch({
    executablePath:process.env.W11_CHROMIUM||undefined,
    args:process.platform==='darwin'?['--use-angle=metal','--enable-gpu','--enable-webgl']:[]
  });
  try{
    const page=await browser.newPage({viewport:{width:1440,height:810}});
    await page.context().setOffline(true);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Remote request '+r.url())});
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(-300))});
    await page.addInitScript(()=>{
      const connect=AudioNode.prototype.connect;
      AudioNode.prototype.connect=function(...args){
        if(args[0]===this.context.destination){
          const meter=this.context.createAnalyser();
          meter.fftSize=2048;
          connect.call(this,meter);
          window.mixRMS=()=>{
            const samples=new Float32Array(meter.fftSize);
            meter.getFloatTimeDomainData(samples);
            return Math.sqrt(samples.reduce((a,x)=>a+x*x,0)/samples.length)
          }
        }
        return connect.apply(this,args)
      }
    });
    const query=cls=>page.locator('#vd97 .'+cls);
    const model=name=>page.waitForFunction(s=>document.querySelector('#vd97 .model')?.textContent.includes(s),name);
    const click=cls=>query(cls).click();
    const press=key=>page.keyboard.press(key);
    const delay=ms=>page.waitForTimeout(ms);
    await page.goto(file+(process.argv[2]?'':'#rb20'),{timeout:90000});await model('RB20');
    await press('Escape');await query('paused').waitFor({state:'visible'})
    assert(await query('drsControl').isVisible())
    assert(!await query('drsControl div:last-child').isVisible())
    await press('Escape');
    await click('inspectBtn');
    assert(!await query('demoDAS').isVisible());
    for(const ctl of ['demoDRS']){
      await click(ctl);
      await page.waitForSelector('.'+ctl+'[aria-pressed="true"]')
    }
    await page.mouse.move(710,450);await page.mouse.down();
    await page.mouse.move(820,412,{steps:8});await page.mouse.up();
    await page.mouse.wheel(0,-135);
    await click('inspectWing');await delay(180);
    await press('l');
    await page.waitForSelector('.inspectStudio[aria-pressed="true"]');
    await press('c');await delay(310);
    await press('g');await delay(200);
    await click('inspectStudio');
    await page.waitForSelector('.inspectStudio[aria-pressed="false"]');
    await press('p');await press('g');await delay(240);
    assert(await query('inspectWing').isVisible());
    assert(await query('inspectStudio').isVisible());
    for(let i=0;i<20;i++){await press('c');await delay(140)}
    for(const [width,height] of [[320,658],[390,844],[800,360],[1440,810]]){
      await page.setViewportSize({width,height});await delay(250);
      const ok=await page.locator('.inspectBar button:visible').evaluateAll(list=>list.length===6&&list.every(e=>{
        const r=e.getBoundingClientRect();
        return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&
          list.every(other=>{
            if(e===other)return true;
            const b=other.getBoundingClientRect();
            return r.right<=b.left+.5||r.left>=b.right-.5||r.bottom<=b.top+.5||r.top>=b.bottom-.5
          })
      }));
      assert(ok,'Inspector overflow at '+width+' × '+height)
    }
    await click('inspectExit');await click('inspectBtn');await delay(150);
    assert.equal(await query('wingHelp [aria-pressed=true]').count(),0);
    
    await click('inspectModel');await model('MP4-21');assert(!await query('wingHelp').isVisible());
    await click('inspectModel');await model('VELOCE');assert(!await query('wingHelp').isVisible());
    assert.equal(new URL(page.url()).hash,'');await page.reload();await model('VELOCE');
    for(const car of ['SERRA','F97','W11','RB20','MP4-21','VELOCE']){await press('v');await model(car)}
    await press('v');await model('SERRA')
    for(const car of ['F97','W11','RB20']){await press('v');await model(car)}
    await page.reload();await model('RB20');
    await page.goto(file+'#rb20-cockpit');await page.reload();await model('RB20');await delay(420)
    await page.goto(file+'#rb20');await page.reload();await model('RB20');
    console.log('Offline load, car selection, inspection buttons and layout OK');
    await click('inspectBtn');await click('demoDRS');assert(!await query('demoDAS').isVisible());
    await page.keyboard.down('w');
    await page.waitForFunction(()=>window.mixRMS?.()>.001);
    assert(!await query('inspectBar').isVisible());
    assert(!/OPEN/.test(await query('flap').textContent()));
    await press('c');
    await page.keyboard.down('Shift');await page.keyboard.down('x');
    await page.waitForFunction(()=>document.querySelector('#vd97 .flap').textContent.includes('OPEN'));
    assert(!(await query('hybridReadout').textContent()).includes('DAS'));
    const active=await page.evaluate(()=>window.mixRMS());
    await page.keyboard.up('w');await page.keyboard.down('s');
    await delay(400);
    assert(!/OPEN/.test(await query('flap').textContent()));
    await page.keyboard.up('s');await page.keyboard.up('x');await page.keyboard.up('Shift');
    await press('m');await delay(630);
    const muted=await page.evaluate(()=>window.mixRMS());
    assert(active>.001&&muted<.0001,'Audio output mismatch');
    await press('m');
    await page.waitForFunction(()=>window.mixRMS()>.001);
    console.log('Accelerate, DRS, no DAS, braking, sound and mute OK. RMS',active,muted);
    await press('Escape');await click('watchPause');await delay(500);await press('o');await delay(250);
    assert(await query('paused').isVisible());
    assert.deepEqual(errors,[]);
    console.log('Driver demo and resume OK. No external calls or runtime errors.')
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
