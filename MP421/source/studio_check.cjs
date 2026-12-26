// Capture the public shortcut. Exercise the light switch both via L and the
// button and verify that it uses the same camera on the actual game grid.
'use strict';
const {withGame,root}=require('../../Circuit/source/browser.cjs');
const path=require('node:path'),assert=require('node:assert/strict');
const output=process.env.MP421_PREVIEW||path.join(root,'MP421/previews');
const entry=process.argv[2]||'index.html';
withGame({entry,width:1800,height:1200,hash:entry.endsWith('-Front.html')?'':'#mp421-studio'},async p=>{
 const key=k=>p.keyboard.press(k);
 const light=p.locator('#vd97 .inspectStudio');
 const pressed=async b=>p.waitForFunction(b=>document.querySelector('#vd97 .inspectStudio')?.getAttribute('aria-pressed')===b,String(b));
 const shot=async name=>{
   await p.waitForTimeout(950);
   await p.screenshot({path:path.join(output,name+'.jpg'),type:'jpeg',quality:99});
   console.log(name)
 };
 await p.waitForFunction(()=>!document.getElementById('vd-loading'),undefined,{timeout:65000});
 assert.equal(new URL(p.url()).hash,'#mp421-studio');
 assert((await p.locator('#vd97 .model').innerText()).includes('MP4-21'));
 await pressed(true);await key('h');await shot('studio-front');
 await key('l');await pressed(false);await shot('circuit-front');
 await key('h');await light.click();await pressed(true);
 await key('h');await key('c');await shot('studio-wheel');
 await key('p');await key('p');await pressed(false);
 await key('l');await pressed(true);await shot('studio-angle');
 await key('h');
 for(const [width,height] of [[320,645],[390,844],[844,390],[1366,768]]){
    await p.setViewportSize({width,height});await p.waitForTimeout(250);
    const valid=await p.locator('.inspectBar button:visible').evaluateAll(nodes=>nodes.length===5&&nodes.every(el=>{
       const r=el.getBoundingClientRect();
       return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight
    }));
    assert(valid,'Car inspector at '+width+' × '+height)
 }
 await key('v');assert(!await light.isVisible());
 for(let i=0;i<5;i++)await key('v');
 await pressed(false);await key('l');await pressed(true);
 await p.keyboard.down('w');
 await p.locator('.inspectBar').waitFor({state:'hidden'});
 await p.keyboard.up('w');
 console.log('Light control and return to track OK')
}).catch(e=>{console.error(e);process.exitCode=1})
