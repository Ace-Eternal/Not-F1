/* Exercise the standalone package in a network-disabled browser. */
const {withGame}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict'),path=require('node:path');
const dir=path.resolve(__dirname,'../previews');
const compact=process.argv.includes('--compact');
withGame({entry:compact?'Play/ValeDourado-Offline.html':'Play/X01.html',hash:compact?'#x01-photo':'',width:1920,height:1280},async p=>{
 const errors=[];
 p.on('console',m=>{if(/GL_INVALID|Feedback loop|shader error/i.test(m.text()))errors.push(m.text().slice(-180))});
 await p.waitForFunction(()=>!document.querySelector('#vd-loading'));
 const key=k=>p.keyboard.press(k),wait=ms=>p.waitForTimeout(ms);
 const shot=async(name,delay=750)=>{
   await wait(delay);
   if(!compact)await p.screenshot({path:path.join(dir,name+'.jpg'),quality:98})
 };
 const txt=sel=>p.locator(sel).innerText();
 assert.match(await txt('.inspectModel'),/X-01/);
 assert.match(await txt('.inspectStudio'),/GRID/);
 await key('h');await shot('Forest');await key('l');await shot('Grid');
 for(const name of ['Side','Rear','Front','Canopy','Fans','Wing','Plan','Wheel']){
   await key('c');await shot(name,1140);
   if(name==='Wing'){await p.keyboard.down('Shift');await shot('Velocity',730);await p.keyboard.up('Shift')}
 }
 await key('p');await key('c');await shot('Cockpit');
 await p.keyboard.down('z');await shot('Instruments',700);await p.keyboard.up('z');
 await key('c');await key('c');await key('h');
 await p.setViewportSize({width:1440,height:900});
 await shot('Chase');
 await p.keyboard.down('w');await p.keyboard.down('x');
 await p.waitForFunction(()=>document.querySelector('.hybridReadout').textContent.includes('OVERDRIVE'),null,{timeout:4000});
 await shot('Boost',1550);await p.keyboard.up('x');
 await p.keyboard.down('Shift');
 await p.waitForFunction(()=>document.querySelector('.hybridReadout').textContent.includes('VELOCITY'),null,{timeout:2000});
 await p.keyboard.up('w');await p.keyboard.up('Shift');await p.keyboard.down('s');
 await wait(250);assert.match(await txt('.flap'),/REC/);await p.keyboard.up('s');
 await key('Escape');await wait(290);await key('v');
 await p.waitForFunction(()=>document.querySelector('.model').textContent.includes('RB20'),null,{timeout:20000});
 await key('v');await p.waitForFunction(()=>document.querySelector('.model').textContent.includes('MP4-21'),null,{timeout:20000});
 if(!compact)for(const car of ['VELOCE','SERRA','F97']){
   await key('v');await p.waitForFunction(car=>document.querySelector('.model').textContent.includes(car),car)
 }
 await key('v');await p.waitForFunction(()=>document.querySelector('.model').textContent.includes('W11'));
 await key('v');await p.waitForFunction(()=>document.querySelector('.model').textContent.includes('X-01'));
 await key('o');await wait(1200);await key('o');await wait(300);
 assert.match(await txt('.model'),/X-01/);
 assert.deepEqual(errors,[]);console.log('Offline gallery, cockpit, telemetry, controls, complete car cycle and pro lap entry / exit OK')
}).catch(e=>{console.error(e);process.exitCode=1})
