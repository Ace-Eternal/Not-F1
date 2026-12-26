const {chromium}=require('playwright'),path=require('path');
(async()=>{let b=await chromium.launch({executablePath:process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell',args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']});try{
const p=await b.newPage({viewport:{width:960,height:540},offline:true});
p.on('pageerror',e=>console.log('ERROR',e.stack.slice(0,450)));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,250))});
await p.goto('file://'+path.resolve('index.html')+'#w17-inspect',{timeout:90000});
for(let name of ['w17','mac26','w14','e20','sf26','rb22','veloce']){
 if(name!=='w17')await p.keyboard.press('v');
 await p.waitForTimeout(1800);
 console.log(name,await p.evaluate(()=>document.body.innerText.slice(-190)));
 await p.screenshot({path:'/tmp/garage-'+name+'.jpg'});
}
}finally{await b.close()}})()
