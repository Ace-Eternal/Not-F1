import {chromium} from 'playwright'
import fs from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {strict as assert} from 'node:assert'
import cars from './collection.json' with {type:'json'}
const hall=fileURLToPath(new URL('../',import.meta.url))
const visitor=process.env.VISITOR||hall
const out=process.env.TEST_OUT||hall+'work/browser'
fs.mkdirSync(out,{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-timer-throttling',...(process.platform==='darwin'&&!process.env.SOFTWARE?['--use-angle=metal']:[])]})
const failures=[],visited=[],mode=process.argv[2]||'all'
const report={network:'offline',modes:[],hd:[],photographs:0,checks:[],failures}
const p=await browser.newPage({viewport:{width:1360,height:765},deviceScaleFactor:1,offline:true})
p.on('pageerror',e=>failures.push(e.stack))
p.on('console',m=>{if(m.type()==='error')failures.push(m.text().slice(0,1600))})
p.on('request',r=>{if(/^https?:/.test(r.url()))failures.push('Unexpected remote load: '+r.url())})
p.on('requestfailed',r=>{if(r.failure()?.errorText!=='net::ERR_ABORTED')failures.push('Load failed: '+r.url().slice(0,120))})
const snap=async(name,delay=140)=>{
  await p.waitForTimeout(delay)
  await p.screenshot({path:out+'/'+name+'.jpg',quality:95,timeout:25000})
  console.log(name,Math.round(performance.now()),await p.evaluate(()=>[location.hash,document.body.className,document.querySelector('canvas').dataset.hd]))
}
const key=k=>p.keyboard.press(k)
const hold=async(k,ms)=>{await p.keyboard.down(k);await p.waitForTimeout(ms);await p.keyboard.up(k)}
const isHD=k=>p.waitForFunction(k=>document.querySelector('canvas').dataset.hd===k,k,{timeout:48000})
const ready=()=>p.waitForSelector('body.walk #world[data-exhibits="14"]',{timeout:60000})
const locked=async on=>p.waitForFunction(on=>document.body.classList.contains('locked')===on,on,{timeout:6000})
const load=async()=>{await p.goto(pathToFileURL(visitor+'index.html').href);await ready()}
const route=async s=>{await p.waitForFunction(s=>location.hash===s,s,{timeout:12000})}
const shot=async()=>{
 const data=await p.evaluate(()=>{const img=document.querySelector('#picture');return [img.src,img.naturalWidth,img.naturalHeight,img.complete]})
 assert(data[3]&&data[1]>0,data[0]);visited.push(data[0].split('/').at(-1));report.photographs++
}
const waitPhoto=async()=>{await p.waitForFunction(()=>document.querySelector('#picture').complete&&document.querySelector('#picture').naturalWidth>0&&!document.querySelector('#print').hidden);await shot()}
try{
 await load()
 const hardware=await p.evaluate(()=>{const gl=document.querySelector('#world').getContext('webgl2'),ext=gl.getExtension('WEBGL_debug_renderer_info');return ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)})
 report.renderer=hardware;console.log(hardware)
 await isHD('x01')
 await snap('Door')
 if(['all','keys'].includes(mode)){
   const first=await p.locator('#world').screenshot({type:'png'})
   await p.mouse.click(705,402);await locked(true)
   report.pointerLock=await p.evaluate(()=>document.pointerLockElement?'native':'relative + edge')
   await p.waitForTimeout(160)
   await p.mouse.move(868,553,{steps:11})
   await snap('Looking')
   assert(!first.equals(await p.locator('#world').screenshot({type:'png'})))
   for(const letter of ['w','a','s','d']){
      const prev=await p.locator('#world').screenshot({type:'png'})
      await hold(letter,450);await p.waitForTimeout(180)
      assert(!prev.equals(await p.locator('#world').screenshot({type:'png'})),letter)
      report.checks.push('WASD '+letter)
   }
   await key('c');await snap('Crouch',620);await key('c')
   await key('Escape')
   if(await p.evaluate(()=>!!document.pointerLockElement))await p.evaluate(()=>document.exitPointerLock())
   await locked(false);await p.waitForTimeout(300)
   await key('r');await p.mouse.move(482,395);await p.mouse.down();await p.mouse.move(752,444,{steps:10});await p.mouse.up()
   await snap('Drag')
   await key('h');await p.waitForSelector('body.hidden');await key('h')
   await key('f');await p.waitForTimeout(260)
   report.fullscreen=await p.evaluate(()=>!!document.fullscreenElement)
   if(report.fullscreen)await key('f')
   await key('m');await p.waitForSelector('dialog[open]');await snap('Catalogue')
   assert.equal(await p.locator('[data-car]').count(),14);await key('Escape')
   await key('g');await p.locator('#scheme').waitFor()
   assert.equal(await p.locator('[data-car-no]').count(),14)
   await p.locator('[data-car-no="9"]').click();await isHD('r26-27');await p.locator('#scheme').waitFor({state:'hidden'})
   report.checks.push('floor plan')
   await key('1');await snap('Entry')
   await key('2');await snap('Historic')
   await key('3');await snap('Top')
   await key('1');await key('e');await route('#x01');await snap('DoorClose')
   await key('Escape');await route('#walk')
   await key('t');await p.waitForSelector('[id=tour][aria-pressed=true]');await snap('Tour')
   await key('Space');await p.waitForTimeout(120);assert((await p.locator('#instructions').textContent()).includes('暂停'));await key('Space')
   await route('#mp421')
   await key('t');await route('#walk')
   report.checks.push('mouse','crouch','hide','navigation','catalogue','tour','return')
 }
 if(['all','cars'].includes(mode)){
   for(const [i,c] of cars.entries()){
     await key('m');await p.locator('[data-car="'+i+'"]').click()
     await route('#walk');await isHD(c.key)
     await snap('aisle-'+c.key)
     await key('e')
     await route('#'+c.key);await isHD(c.key)
     await snap('model-'+c.key)
     report.hd.push(c.key)
     await key('i');await p.waitForSelector('dialog[open]')
     if(i===0)await snap('Details')
     await key('Escape');await p.waitForSelector('dialog[open]',{state:'hidden'})
     for(const n of [1,2,3,4,5]){
       await key(String(n+1));await p.waitForTimeout(75)
       assert.equal(await p.locator('#lenses button[aria-pressed=true]').count(),1)
       if([0,3,4,6,8,10].includes(i)&&[1,2,3,4,5].includes(n))await snap(c.key+'-view-'+n)
     }
     await key('Escape');await route('#walk')
   }
   report.checks.push('car approach','HD geometry swaps','inspection presets')
 }
 if(['all','photo'].includes(mode)){
   await key('p');await route('#photo-Hall');await waitPhoto();await snap('Gallery')
   assert.equal(await p.locator('#picks button').count(),14)
   for(let i=2;i<=8;i++){
     const prev=p.url();await key(String(i));await p.waitForFunction(old=>location.href!==old,prev)
     await waitPhoto()
   }
   await key('1');await route('#photo-Hall')
   await p.locator('#picks button[data-index="0"]').click();await route('#photo-x01-portrait')
   await p.mouse.wheel(0,-430);await p.waitForSelector('#resetView');await key('r')
   for(const [i,c] of cars.entries()){
     if(i){await key('ArrowRight');await route('#photo-'+c.key+'-portrait')}
     for(const [n,v] of ['portrait','front','tail','plan','cockpit','wing'].entries()){
        await key(String(n+1));await route('#photo-'+c.key+'-'+v);await waitPhoto()
     }
     await key('1');await route('#photo-'+c.key+'-portrait')
     if(i===3)await snap('PrintView')
   }
   assert.equal(new Set(visited).size,92)
   await key('Escape');await route('#photo-Hall');await key('Escape');await route('#walk')
   report.checks.push('print gallery','photo hotspots','magnification','decode')
 }
 if(['all','layout'].includes(mode)){
   for(const [width,height] of [[1920,1080],[1280,720],[1120,740],[1024,768],[820,1180],[844,390],[667,375],[390,844],[360,720]]){
      await p.setViewportSize({width,height});await p.waitForTimeout(170)
      await key('1');await snap(width+'-walk')
      await key('e');await route('#x01');await snap(width+'-focus')
      const overlap=await p.evaluate(()=>{
        const ids=['.readout','#middle','#actions','#resetView','#home','#back','nav']
        const boxes=ids.map(id=>document.querySelector(id).getBoundingClientRect())
        const hits=[]
        boxes.forEach((a,i)=>{
          if(a.width<1||a.height<1)return
          if(a.x<0||a.right>innerWidth+1||a.y<0||a.bottom>innerHeight+1)hits.push(ids[i]+' out of bounds')
          for(let j=0;j<i;j++){
             if(i===3&&j===2)continue
             const b=boxes[j]
             if(Math.min(b.right,a.right)-Math.max(b.x,a.x)>2&&Math.min(b.bottom,a.bottom)-Math.max(b.y,a.y)>2)hits.push(ids[i]+' overlaps '+ids[j])
          }
        })
        return hits
      })
      for(const note of overlap)failures.push(width+' '+note)
      await key('Escape');await route('#walk')
   }
   report.checks.push('desktop','tablet','portrait','landscape')
 }
 report.modes.push(mode)
} catch(err){console.log('FAILED',String(err));failures.push(err.message);await snap('Failed').catch(()=>{})}
finally{
 fs.writeFileSync(hall+'checks/browser-'+mode+'.json',JSON.stringify(report,null,2))
 console.log(JSON.stringify(report));await browser.close()
}
if(failures.length)process.exitCode=1
