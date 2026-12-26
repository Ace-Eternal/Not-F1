'use strict';
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.W11_CHROMIUM||undefined});
 try{
  const tab=await browser.newPage({viewport:{width:1440,height:900},offline:true});
  const bad=[];
  tab.on('pageerror',e=>bad.push(e.message));
  tab.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')bad.push(r.url())});
  await tab.goto(pathToFileURL(path.resolve(__dirname,'../livery.html')).href);
  const wait=()=>tab.waitForFunction(()=>document.querySelector('#art')?.naturalWidth>0&&!document.querySelector('#stage.busy'));
  await wait();
  const counts=await tab.evaluate(()=>pages.map(m=>m[2].length));
  assert.deepEqual(counts,[10,35,12,9,17]);
  if(process.env.WORK)await tab.screenshot({path:path.join(process.env.WORK,'gallery.jpg')});
  let views=0;
  for(const [i,n] of counts.entries()){
   for(let j=0;j<n;j++){
    for(let k=0;k<(i===2?(j<6?5:3):1);k++){
     const name=await tab.evaluate(async ([i,j,k])=>{
       show(i,j,k);await new Promise(r=>requestAnimationFrame(r));if(i===4)await alt.decode();try{await art.decode()}catch(e){throw Error(art.src+' '+i+' '+j+' '+k+' '+e.message)}return art.src;
     },[i,j,k]);
     await wait();
     assert(name.includes(i===2?'/textures/':'/previews/'));views++
    }
   }
  }
  await tab.evaluate(()=>show(4,0,0));await wait();
  await tab.locator('#handle').fill('38');
  assert.equal(await tab.locator('#handle').inputValue(),'38');
  if(process.env.WORK)await tab.screenshot({path:path.join(process.env.WORK,'compare.jpg')});
  for(const width of [1366,1024,931,844,390,320]){
    await tab.setViewportSize({width,height:780});await tab.waitForTimeout(150);
    const result=await tab.evaluate(()=>[document.documentElement.scrollWidth,document.querySelector('#stage').clientWidth]);
    assert(result[0]<=width+1&&result[1]>=240,'Layout '+width+': '+result);
  }
  // Test the actual local launcher, including its fragment and image sizes.
  await tab.goto(pathToFileURL(path.resolve(__dirname,'../compare.html')).href);
  await tab.waitForURL(/livery\.html#4-0-0$/);
  await wait();
  await tab.locator('#altArt').evaluate(el=>el.decode());
  const compare=async()=>tab.evaluate(()=>{
    const a=art.getBoundingClientRect(),b=alt.getBoundingClientRect();
    return [art.naturalWidth,alt.naturalWidth,Math.abs(a.width-b.width),Math.abs(a.height-b.height),
            Math.abs(a.left-b.left),Math.abs(a.top-b.top)];
  });
  for(const width of [320,1366]){
    await tab.setViewportSize({width,height:760});
    await tab.waitForTimeout(160);
    for(const id of ['one','fit']){
      await tab.locator('#'+id).click();
      const [w,v,...delta]=await compare();
      assert(w===1800&&v===900&&delta.every(d=>d<.25),[w,v,...delta].join(', '));
    }
  }
  const stage=await tab.locator('#stage').boundingBox();
  await tab.mouse.move(stage.x+.5*stage.width,stage.y+.5*stage.height);
  await tab.mouse.down();
  await tab.mouse.move(stage.x+.82*stage.width,stage.y+.49*stage.height,{steps:7});
  await tab.mouse.up();
  assert.equal(await tab.locator('#handle').inputValue(),'82');
  assert((await tab.locator('.play').getAttribute('href')).endsWith('MP421-Front.html'));
  await tab.locator('#one').click();
  const before=await tab.locator('#art').boundingBox();
  for(const [id,x] of [['second','0'],['first','100'],['first','50']]){
    await tab.locator('#'+id).click();
    assert.equal(await tab.locator('#handle').inputValue(),x);
    assert.equal(await tab.locator('#division').isVisible(),x==='50');
    assert.deepEqual(await tab.locator('#art').boundingBox(),before);
  }
  await tab.goto(pathToFileURL(path.resolve(__dirname,'../wing.html')).href);
  await tab.waitForURL(/livery\.html#4-6-0$/);
  await wait();
  assert((await tab.locator('.play').getAttribute('href')).endsWith('MP421-Wing.html'));
  await tab.locator('#altArt').evaluate(el=>el.decode());
  assert.deepEqual(await tab.evaluate(()=>[art.naturalWidth,art.naturalHeight,alt.naturalWidth,alt.naturalHeight]),[1156,344,1156,344]);
  for(let i=6;i<=8;i++){
    if(i>6)await tab.keyboard.press('ArrowRight');
    await wait();await tab.locator('#altArt').evaluate(el=>el.decode());
    if(i===6)continue;
    const expected=i===7?'MP421-Middle.html':'MP421.html#mp421-wing-middle-left';
    assert((await tab.locator('.play').getAttribute('href')).endsWith(expected));
    const aligned=await tab.evaluate(()=>{
      const [x,y]=pages[mode][2][part][6],s=stage.getBoundingClientRect();
      return [part,zoom,Math.abs(x*zoom+left-s.width/2),Math.abs(y*zoom+topY-s.height/2)]
    });
    assert(aligned[0]===i&&aligned[1]>.68&&aligned[2]<2&&aligned[3]<2,aligned.join(','));
    if(process.env.WORK)await tab.screenshot({path:path.join(process.env.WORK,'wing-compare-'+i+'.jpg')})
  }
  for(const [i,tag] of ['','right','left','gap','inner','outer','middle-right','middle-left'].entries()){
    await tab.keyboard.press('ArrowRight');await wait();
    await tab.locator('#altArt').evaluate(el=>el.decode());
    const info=await tab.evaluate(()=>[part,art.naturalWidth,art.naturalHeight,alt.naturalWidth,alt.naturalHeight]);
    assert.deepEqual(info,[i+9,2000,1125,2000,1125]);
    const expected=tag==='middle-right'?'MP421-Middle.html':tag?'MP421.html#mp421-wing-'+tag:'MP421-Wing.html';
    assert((await tab.locator('.play').getAttribute('href')).endsWith(expected));
  }
  assert.deepEqual(bad,[]);
  console.log(views,'gallery views decoded, including all roughness and metallic channels.')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
