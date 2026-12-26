// End-user links in their unmodified form. No probe, localhost or network.
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const root=path.dirname(path.resolve(process.env.ENTRY||'work/site/index.html'));
const out=path.resolve(__dirname,'../work/entry');fs.mkdirSync(out,{recursive:true});
const full={SF26:'studio','SF26-Grid':'','SF26-Studio':'studio','SF26-Cockpit':'cockpit','SF26-Controls':'controls','SF26-Wing':'wing','SF26-Tyre':'tyre','SF26-Pit':'pit'};
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[]),'--enable-unsafe-swiftshader']});
 try{
   const errors=[],requests=[],ctx=await b.newContext({viewport:{width:+process.env.WIDTH||2048,height:+process.env.HEIGHT||1152},offline:true});
   for(const name of process.env.ENTRIES?.split(',')||Object.keys(full)){
     const mode=full[name],p=await ctx.newPage();p.setDefaultTimeout(100000);
     p.on('pageerror',e=>errors.push(e.message.slice(0,255)));
     p.on('console',m=>{if(m.type()==='error'||/GL_INVALID|shader error/.test(m.text()))errors.push(m.text().slice(0,250))});
     p.on('requestfailed',r=>errors.push([r.url().slice(-115),r.failure()?.errorText]));
     p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());if(r.url().includes('Garage/data/'))requests.push(r.url().split('/').pop())});
     const target=pathToFileURL(path.join(root,'Play',name+'.html')).href;
     const key=k=>p.keyboard.press(k);
     await p.goto(target,{waitUntil:'commit'});
     await p.waitForURL(u=>u.pathname.endsWith('index.html')&&u.hash==='#sf26'+(mode?'-'+mode:''));
     await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.body.innerText.includes('SF-26'));
     const waitFrames=n=>p.evaluate(n=>new Promise(done=>{const f=()=>--n?requestAnimationFrame(f):done();requestAnimationFrame(f)}),n);
     const shot=async(label,frames=24)=>{
       await waitFrames(frames);await p.screenshot({path:path.join(out,label+'.jpg'),quality:97})
     };
     const text=await p.locator('body').innerText();
     console.log(name,p.url().split('#')[1],text.replace(/\s+/g,' ').slice(-140));
     assert.ok(text.includes('44')&&requests.at(-1)==='ferrari_sf26_44.js');
     if(mode==='studio')assert.match(text,/TRACK LIGHT/);
     if(['tyre','wing','controls'].includes(mode))assert.match(text,/STUDIO LIGHT/);
     if(mode==='pit')assert.match(text,/BACK TO GRID/);
     await shot(name);
     if(name==='SF26'){
       await key('h');await shot('Salon');
       await key('c');await shot('Flank',85);
       await key('g');await shot('StudioWing');await key('g');await shot('StudioRear');
       await key('y');await shot('StudioTyre');
       await key('h');await key('l');await waitFrames(4);assert.match(await p.locator('body').innerText(),/STUDIO LIGHT/);
       await key('p');await key('c');await shot('Eyes');
       await key('j');await p.waitForSelector('#gpCount');assert.ok(await p.locator('.gpModel').first().locator('option[value="sf26"]').count()===1)
     }
     if(mode==='controls'){
       await key('l');await key('h');await shot('Dash');
       await p.keyboard.down('a');await p.keyboard.down('Shift');await shot('Gloves',38);
       await p.keyboard.up('a');await p.keyboard.up('Shift')
     }
     if(mode==='cockpit'){
       await key('h');await shot('Helmet');
       await p.keyboard.down('z');await shot('LookDown',28);await p.keyboard.up('z')
     }
     if(mode==='wing'||mode==='tyre'){
       await key('h');await shot(mode==='wing'?'Nose':'Tyre')
     }
     await p.close();
     assert.deepEqual(errors,[])
   }
   assert.ok(requests.every(n=>n==='ferrari_sf26_44.js'));console.log('ENTRY OK',requests.length,'loads,',errors.length,'errors')
 } finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
