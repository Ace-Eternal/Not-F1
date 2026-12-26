import {chromium} from 'playwright'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]})
const trials=[]
try{
 const p=await browser.newPage({viewport:{width:1540,height:925},deviceScaleFactor:2,offline:true})
 p.on('pageerror',e=>console.log(e.message))
 p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(-300))})
 await p.goto(new URL('../index.html',import.meta.url).href)
 await p.waitForSelector('body.walk #world[data-hd=x01]')
 const log=async stage=>{
   const point=await p.evaluate(()=>{
     const pos=document.querySelector('#cursor').getAttribute('transform').match(/[-0-9.]+/g).map(Number)
     return {pos,zone:document.querySelector('h1').textContent}
   })
   console.log(stage,JSON.stringify(point))
   return point
 }
 await p.keyboard.press('g')
 await p.mouse.click(702,425)
 await p.waitForSelector('body.locked')
 await p.waitForTimeout(240)
 await p.mouse.move(1099,428,{steps:17})
 for(let turn=0;turn<2;turn++){
   if(turn){
      await p.keyboard.press('Escape')
      if(await p.evaluate(()=>!!document.pointerLockElement))await p.evaluate(()=>document.exitPointerLock())
      await p.waitForTimeout(300)
      await p.keyboard.press('1')
      await p.waitForSelector('#world[data-hd=x01]')
      await p.mouse.click(709,425)
      await p.waitForSelector('body.locked')
      await p.waitForTimeout(230)
      await p.mouse.move(312,428,{steps:17})
   }
   await log('start')
   await p.evaluate(()=>{
     let prev=0
     const surface=document.querySelector('canvas')
     window.series=[]
     const tick=t=>{
       if(prev)series.push([t-prev,surface.dataset.hd])
       prev=t;window.job=requestAnimationFrame(tick)
     }
     tick(performance.now())
   })
   await p.keyboard.down('w');await p.keyboard.down('Shift')
   await p.waitForFunction(()=>document.querySelector('h1').textContent.includes('2026'),null,{timeout:16000})
   await p.waitForTimeout(390)
   await p.keyboard.up('w');await p.keyboard.up('Shift')
   await p.mouse.move(turn?1188:210,545,{steps:27})
   await p.keyboard.down('w');await p.waitForTimeout(2240);await p.keyboard.up('w')
   const dest=await log('finish')
   assert(dest.zone.includes('2026'))
   const summary=await p.evaluate(()=>{
     cancelAnimationFrame(window.job)
     const gl=document.querySelector('canvas').getContext('webgl2')
     const ext=gl.getExtension('WEBGL_debug_renderer_info')
     const sorted=series.slice(1).sort((a,b)=>a[0]-b[0]),n=sorted.length
     const quantile=q=>Math.round(sorted[Math.min(n-1,Math.floor(q*n))][0]*100)/100
     return {renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),size:[gl.drawingBufferWidth,gl.drawingBufferHeight],n,elapsedMS:Math.round(sorted.reduce((s,a)=>s+a[0],0)),medianMS:quantile(.5),p95MS:quantile(.95),p99MS:quantile(.99),maxMS:quantile(1),over50:sorted.filter(entry=>entry[0]>50).map(entry=>[Math.round(entry[0]),entry[1]]),cars:[...new Set(series.map(entry=>entry[1]))].filter(Boolean)}
   })
   trials.push({side:turn?'left':'right',dest,...summary})
   console.log(JSON.stringify(trials.at(-1)))
 }
 fs.writeFileSync(new URL('../checks/traversal.json',import.meta.url),JSON.stringify(trials,null,2))
}finally{await browser.close()}
