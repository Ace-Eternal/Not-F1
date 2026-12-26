// 2026-12-26 · Codex。直接打开磁盘上的启动页，不给游戏注入测试接口。
const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const top=path.resolve(__dirname,'../..'),folder=path.join(top,'MAC26/previews');
const entry=path.resolve(process.argv[2]||path.join(top,'Play/MAC26.html'));
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
 try{
  const errors=[],p=await b.newPage({viewport:{width:1920,height:1080},offline:true});
  p.setDefaultTimeout(150000);
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(-210))});
  p.on('console',m=>{if(m.type()==='error'||m.text().includes('INVALID_'))errors.push(m.text().slice(-370))});
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  p.on('requestfailed',r=>{if(r.url().startsWith('file:'))errors.push(r.url().split('/').at(-1))});
  const pause=ms=>p.waitForTimeout(ms),press=k=>p.keyboard.press(k),body=()=>p.locator('body').innerText();
  async function shot(k,delay=1250){
    await pause(delay);
    const config={type:'jpeg',quality:97};
    if(!process.env.TEST_ONLY)config.path=path.join(folder,'Game'+k+'.jpg');
    const bytes=await p.screenshot(config);
    assert(bytes.length>35000,k+' 画面内容过少');
    console.log(k,bytes.length,(await body()).replace(/\s+/g,' ').slice(-135))
  }
  await p.goto(pathToFileURL(entry).href,{waitUntil:'commit'});
  await p.waitForURL(/index\.html#mac26-studio$/);
  await p.waitForFunction(()=>!document.querySelector('#vd-loading')&&document.body.innerText.includes('MAC-26')&&document.body.innerText.includes('TRACK LIGHT'));
  await shot('Studio',1600);assert.match(await body(),/MAC-26\s+11/);
  await press('l');await shot('Grid');assert.match(await body(),/STUDIO LIGHT/);
  await press('g');await p.keyboard.down('Shift');await shot('Front');await press('g');await shot('Wing');await p.keyboard.up('Shift');
  await press('p');await press('c');await shot('Cockpit',1700);
  for(const [key,name] of [['z','Dash'],['q','MirrorL'],['e','MirrorR']]){
    await p.keyboard.down(key);await shot(name);await p.keyboard.up(key);await pause(530)
  }
  await press('b');await shot('Box');assert.deepEqual(errors,[]);
  console.log('ENTRY OK')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
