import {chromium} from 'playwright'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
const h=fileURLToPath(new URL('../',import.meta.url))
fs.mkdirSync(h+'previews',{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist',...(process.platform==='darwin'?['--use-angle=metal']:[])]})
try{
 const p=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1,offline:true})
 const snap=async name=>{
  await p.waitForTimeout(360)
  await p.screenshot({path:h+'previews/'+name+'.jpg',quality:97})
  console.log(name)
 }
 const quality=key=>p.waitForFunction(k=>document.querySelector('#world').dataset.hd===k,key,{timeout:30000})
 await p.goto(new URL('../index.html',import.meta.url).href)
 await quality('x01');await snap('Walk')
 await p.keyboard.press('g');await snap('Guide')
 await p.locator('[data-car-no="8"]').click();await quality('r26');await snap('Berlin')
 await p.keyboard.press('m');await snap('Collection');await p.keyboard.press('Escape')
 await p.keyboard.press('2');await quality('mp421')
 await p.keyboard.press('h');await snap('Heritage')
 await p.keyboard.press('h');await p.keyboard.press('m');await p.locator('[data-car="3"]').click()
 await p.keyboard.press('e');await quality('w11');await snap('Orbit')
}finally{await browser.close()}
