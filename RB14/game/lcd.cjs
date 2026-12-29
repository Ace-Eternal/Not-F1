// Use the same panel design in the editable car as in the browser.
const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright');
const out=path.resolve(__dirname,'../work/game');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM});
 try{
  const page=await b.newPage({offline:true});
  await page.addScriptTag({path:path.join(__dirname,'display.js')});
  for(const n of ['03','33']){
   const url=await page.evaluate(n=>{
     const c=document.createElement('canvas');c.width=1024;c.height=580;
     paintRB14Panel(c.getContext('2d'),n==='03'?'rb14d':'rb14',
       {lap:1,lapTime:0,gear:1,started:false,drs:0,speed:0,rpm:3800,energy:4,boost:0,harvest:0});
     return c.toDataURL()
   },n);
   fs.mkdirSync(out,{recursive:true});
   fs.writeFileSync(path.join(out,'lcd-'+n+'.png'),Buffer.from(url.split(',')[1],'base64'))
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
