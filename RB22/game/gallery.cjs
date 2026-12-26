const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({executablePath:process.env.VD_CHROMIUM});
try{
 const p=await browser.newPage({offline:true,viewport:{width:1360,height:920}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));p.on('requestfailed',r=>errors.push(r.url()));
 const open=async file=>p.goto(pathToFileURL(path.resolve(file)).href);
 await open('index.html');await p.screenshot({path:'work/page.png',fullPage:true});
 let count=0;
 for(let mode=0;mode<3;mode++){
 await p.locator('.modes button').nth(mode).click();
 const choices=p.locator('#views button');
 for(let i=0;i<await choices.count();i++){
  await choices.nth(i).click();
  const shape=await p.evaluate(async()=>{const imgs=Array.from(document.images).filter(i=>!i.hidden);await Promise.all(imgs.map(i=>i.decode()));return imgs.map(i=>[i.naturalWidth,i.naturalHeight])});
  if(mode===1){assert.deepEqual(shape[0],shape[1]);if(i===0){
    const r=await p.locator('#canvas').boundingBox();await p.mouse.move(r.x+r.width/2,r.y+130);await p.mouse.down();await p.mouse.move(r.x+r.width*.28,r.y+150);await p.mouse.up();
    assert.equal(await p.locator('#canvas').getAttribute('aria-valuenow'),'28');await p.screenshot({path:'work/compare.png',fullPage:true})}}
  count+=shape.length;
 }
 }
 console.log('Loaded',count,'images');
 await p.setViewportSize({width:390,height:844});await p.locator('.modes button').first().click();await p.waitForTimeout(250);
 assert.equal(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),true);
 await p.screenshot({path:'work/small.png',fullPage:true});
 await open('../Garage/index.html');assert.equal(await p.locator('article').count(),8);
 assert.equal(await p.locator('[href="../RB22/index.html"]').count(),1);console.log('errors',errors);assert.deepEqual(errors,[]);
}finally{await browser.close()}})()
