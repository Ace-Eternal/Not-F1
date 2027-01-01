// Validate the local, file:// driver gallery, including all 18 wheel positions.
// NODE_PATH="$PWD/RB14/game/node_modules" node RB14/source/crew/check_gallery.cjs
'use strict';
const path=require("node:path"),fs=require("node:fs"),assert=require("node:assert/strict");
const {pathToFileURL,fileURLToPath}=require("node:url");
const {chromium}=require("playwright");
const base=path.resolve(__dirname,"../../crew");
const dir=path.join(base,"checks");
const url=pathToFileURL(path.join(base,"index.html")).href;
const smoke=process.env.SMOKE==="1";
const result={gallery:"RB14 crew",network:false,layouts:[],errors:[],views:[],annotations:[]};
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:["--disable-gpu"]});
 try{
  const page=await b.newPage({offline:true,viewport:{width:1512,height:1010},deviceScaleFactor:1});
  page.on("pageerror",e=>result.errors.push(e.message));
  page.on("requestfailed",r=>result.errors.push(r.url()));
  page.on("request",r=>{if(/^https?:/.test(r.url()))result.network=true});
  await page.goto(url);
  const layouts=[[1512,1010],[1280,720],[932,744],[768,1024],[393,852],[320,690]];
  const decode=async id=>{
   const d=await page.locator("#"+id+" > img").evaluate(async img=>{
    await img.decode();
    return {url:img.currentSrc,alt:img.alt,width:img.naturalWidth,height:img.naturalHeight,href:img.parentElement.href}
   });
   assert.ok(d.alt);
   assert.equal(d.href,d.url);
   if(!smoke)assert.equal(d.width,1920,d.url);
   return path.basename(fileURLToPath(d.url))
  };
  const screenshot=async name=>{
   const file=path.join(base,smoke?"study":"checks",name+".jpg");
   await page.screenshot({path:file,type:"jpeg",quality:94})
  };
  for(const [w,h] of layouts){
   await page.setViewportSize({width:w,height:h});
   await page.evaluate(()=>window.scrollTo(0,0));
   await decode("wheelView");
   const width=await page.evaluate(()=>document.documentElement.scrollWidth);
   assert.ok(width<=w,"horizontal overflow at "+w+"px: "+width);
   await page.selectOption("#choosePart","7");
   await page.locator("#wheelView").scrollIntoViewIfNeeded();
   const error=await page.evaluate(()=>{
    const marker=document.querySelector("#reticle i").getBoundingClientRect();
    const img=document.querySelector("#wheelView img");
    const r=img.getBoundingClientRect();
    const scale=Math.min(r.width/img.naturalWidth,r.height/img.naturalHeight);
    const x=r.x+r.width*.5+(400*2-960)*scale;
    const y=r.y+r.height*.5+(393*2-671.5)*scale;
    return Math.hypot(marker.x+marker.width*.5-x,marker.y+marker.height*.5-y)
   });
   assert.ok(error<1.5,"wheel annotation offset "+error+" at "+w+"px");
   result.layouts.push({width:w,height:h,document_width:width,marker_error_px:+error.toFixed(3)});
   if(w===1512||w===393){
    await page.locator("article").nth(2).evaluate(e=>e.scrollIntoView({block:"start"}));
    await screenshot("panel-"+w);
    await page.evaluate(()=>window.scrollTo(0,0));
    await screenshot("helmets-"+w)
   }
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.selectOption("#choosePart","");
  for(let k=0;k<18;k++){
   await page.click("#nextPart");
   assert.equal(await page.inputValue("#choosePart"),String(k));
   const n=await page.locator("#reticle i").count();
   assert.equal(n,k===2||k===6?2:1);
   const caption=await page.locator("#partCaption").innerText();
   result.annotations.push({position:k+1,caption,markers:n})
  }
  await page.click("#nextPart");
  assert.equal(await page.inputValue("#choosePart"),"0");
  await page.click("#prevPart");
  assert.equal(await page.inputValue("#choosePart"),"17");
  for(const car of ["RB14D","RB14"]){
   await page.click('[data-id="'+car+'"]');
   await page.waitForFunction(k=>document.querySelector('[data-id="'+k+'"]').getAttribute("aria-pressed")==="true",car);
   if(!smoke){
    const other=car==="RB14"?"RB14D":"RB14";
    for(const target of [other,car]){
     await page.click("#alternate");
     await page.waitForFunction(k=>document.querySelector('[data-id="'+k+'"]').getAttribute("aria-pressed")==="true",target)
    }
   }
   assert.equal(await page.locator("#blend").getAttribute("href"),"../"+car+".blend");
   assert.equal(await page.locator("#drive").getAttribute("href"),"../../index.html#"+car.toLowerCase()+"-cockpit");
   for(const section of ["head","driver","wheel","gear"]){
    const buttons=page.locator("#"+section+"Choices button");
    const count=await buttons.count();
    for(let i=0;i<(smoke?1:count);i++){
     await buttons.nth(i).click();
     assert.equal(await buttons.nth(i).getAttribute("aria-pressed"),"true");
     const id=section==="head"?(car==="RB14"?"race":"camo"):section+"View";
     const file=await decode(id);
     assert.ok(file.startsWith(car+"-"));
     result.views.push(file);
     if(section==="wheel"){
      assert.equal(await page.locator("#instrumentData").isVisible(),i===0);
      assert.equal(await page.locator("#motionCompare").isVisible(),i>=5);
      if(i>=5){
       await page.locator("#ghost img").evaluate(img=>img.decode());
       assert.equal(await page.locator("#ghost img").getAttribute("src"),"checks/"+car+"-Release.png");
       await page.locator("#stroke").fill("50");
       assert.ok((await page.locator("#ghost").getAttribute("style")).includes("50%"));
       if(i===6&&car==="RB14D"){
        await page.locator("article").nth(2).evaluate(e=>e.scrollIntoView({block:"start"}));
        await screenshot("paddle-compare");
       }
       await page.locator("#stroke").fill("100");
       await page.locator("#stroke").fill("0");
       result.comparisons=(result.comparisons||0)+1
      }
     }
    }
   }
  }
  await page.click("#backTop");
  assert.ok(await page.evaluate(()=>window.scrollY<2));
  for(const href of await page.locator("a").evaluateAll(nodes=>nodes.map(a=>a.href))){
   if(href.startsWith("file:"))assert.ok(fs.existsSync(fileURLToPath(href)),href)
  }
  if(!smoke){
   assert.equal(new Set(result.views).size,58);
   assert.deepEqual(result.views.sort(),fs.readdirSync(dir).filter(f=>/^RB14D?-.+\.png$/.test(f)).sort())
  }
  assert.equal(result.network,false);
  assert.deepEqual(result.errors,[]);
  fs.writeFileSync(path.join(base,smoke?"study":"checks","gallery.json"),JSON.stringify(result,null,2)+"\n");
  console.log("Driver gallery verified",result.views.length,"views,",result.layouts.length,"layouts,",result.annotations.length,"annotations.")
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

