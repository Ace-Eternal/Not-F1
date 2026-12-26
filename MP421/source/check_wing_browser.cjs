/* Drive the shipped inspection controls. The images are actual WebGL frames. */
'use strict';
const path=require('node:path'),assert=require('node:assert/strict');
const {withGame,root}=require('../../Circuit/source/browser.cjs');
const output=process.env.MP421_PREVIEW||path.join(root,'MP421/previews');
const entry=process.argv[2]||'index.html';
const middle=entry.endsWith('MP421-Middle.html');
const hash=middle||entry.endsWith('MP421-Wing.html')?'':'#mp421-wing';
withGame({entry,hash,width:2000,height:1125},async page=>{
 const key=k=>page.keyboard.press(k);
 const button=page.locator('#vd97 .inspectWing');
 const light=page.locator('#vd97 .inspectStudio');
 const shot=async name=>{
    await page.waitForTimeout(640);
    await page.screenshot({path:path.join(output,name+'.jpg'),type:'jpeg',quality:99});
    console.log(name)
 };
 await page.waitForFunction(()=>!document.getElementById('vd-loading'),null,{timeout:85000});
 assert.equal(new URL(page.url()).hash,middle?'#mp421-wing-middle-right':'#mp421-wing');
 assert((await page.locator('#vd97 .model').innerText()).includes('MP4-21'));
 assert(await button.isVisible());assert.equal(await light.getAttribute('aria-pressed'),'true');
 if(process.env.MP421_PREVIEW)await shot('wing-ui');
 if(middle){
    // Visit the real file shortcut and drag across both seals. Return
    // to the full wing before verifying the rest of the G sequence.
    await key('h');
    for(const [side,x] of [['right',1215],['left',785]]){
       await page.mouse.move(1000,582);
       await page.mouse.down();
       await page.mouse.move(x,554,{steps:12});await page.mouse.up();
       await shot('middle-turn-'+side);
       await key('g')
    }
    await key('h')
 }
 await key('h');await shot('wing-studio');
 await key('h');await button.click();await key('h');await shot('wing-right');
 for(const name of ['wing-left','wing-layers','wing-inner','wing-outer','middle-right','middle-left']){
    await key('g');await shot(name)
 }
 await key('g');await key('l');await page.waitForFunction(()=>document.querySelector('#vd97 .inspectStudio')?.getAttribute('aria-pressed')==='false');
 await shot('wing-span');
 for(const name of ['wing-r','wing-l','wing-gap','wing-inner-day','wing-outer-day','middle-right-day','middle-left-day']){
    await key('g');await shot(name)
 }
 await key('h');await light.click();await page.mouse.move(900,628);await page.mouse.down();
 await page.mouse.move(1120,646,{steps:6});await page.mouse.up();await page.mouse.wheel(0,-145);
 for(const [width,height] of [[320,652],[390,844],[844,390],[1440,810]]){
    await page.setViewportSize({width,height});await page.waitForTimeout(185);
    const valid=await page.locator('.inspectBar button:visible').evaluateAll(nodes=>nodes.length===5&&nodes.every(el=>{
      const r=el.getBoundingClientRect();return r.left>=-.01&&r.top>=-.01&&r.right<=innerWidth+.01&&r.bottom<=innerHeight+.01
    }));
    assert(valid,[width,height].join('x'))
 }
 await key('p');await key('g');await button.waitFor({state:'visible'});
 await key('v');await button.waitFor({state:'hidden'});
 console.log('Wing selector, plate detail, gaps, light and responsive controls OK')
}).catch(e=>{console.error(e);process.exitCode=1})
