import {chromium} from 'playwright'
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
const b=await chromium.launch({executablePath:process.env.CHROMIUM||undefined,args:['--enable-unsafe-swiftshader','--use-angle=metal','--ignore-gpu-blocklist']})
const result=[]
try{
 for(const [route,action] of [['../../Play/Hall.html','redirect'],['../../Garage/index.html','link'],['../../index.html#w11','pause']]){
  const p=await b.newPage({offline:true,viewport:{width:1360,height:765}})
  p.on('pageerror',e=>console.log(route,e.message))
  await p.goto(new URL(route,import.meta.url).href,{timeout:120000})
  let hall=p
  if(action==='pause'){
    await p.waitForSelector('#vd97 .sheet',{state:'attached',timeout:90000})
    await p.waitForTimeout(1800)
    await p.keyboard.press('Escape');await p.waitForTimeout(340)
    if(process.env.TEST_OUT)await p.screenshot({path:process.env.TEST_OUT+'/Pause.jpg'})
    console.log(await p.locator('.hallDoor').evaluate(a=>{const b=a.getBoundingClientRect();return [a.href,document.elementsFromPoint(b.x+b.width/2,b.y+b.height/2).map(e=>e.nodeName+' '+e.className)]}))
    ;[hall]=await Promise.all([p.context().waitForEvent('page',{timeout:32000}),p.locator('.hallDoor').click({timeout:5200})])
  }else if(action==='link'){
    if(process.env.TEST_OUT)await p.screenshot({path:process.env.TEST_OUT+'/Garage.jpg'})
    await p.locator('.hallDoor').click()
  }
  await hall.waitForSelector('body.walk canvas[data-exhibits="14"]',{timeout:45000})
  assert(hall.url().includes('/Hall/index.html'))
  result.push({route,action,walk:true});console.log('OK',route)
  if(hall!==p)await hall.close()
  await p.close()
 }
}finally{await b.close()}
fs.writeFileSync(new URL('../checks/entries.json',import.meta.url),JSON.stringify(result,null,2))
