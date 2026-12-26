/* Offline renderer benchmark. Use the actual camera and reflection scheduler.
   Warm both views, then include completed GPU work in each measured interval.
   VD_GAME may be the path of a standalone reference build. */
'use strict';
const {edit,withGame}=require('./browser.cjs');
const fs=require('node:fs');
const width=+(process.env.VD_WIDTH||1440),count=+(process.env.VD_FRAMES||60);
const list=x=>x.split(',').map(Number);
const stations=list(process.env.VD_STATIONS||'232,560,680,1170,1221,2180,2700');
const quality=list(process.env.VD_QUALITY||'2'),views=list(process.env.VD_VIEW||'1,0');
function measure(){
 options.watch=true;options.hud=options.sound=options.music=false;
 const gl=renderer.getContext(),pixel=new Uint8Array(4);
 renderer.info.autoReset=false;
 const bootError=gl.getError();if(bootError)console.warn('WebGL at startup',bootError);
 const complete=()=>{
   gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
   const error=gl.getError();if(error||gl.isContextLost())throw Error('WebGL error '+error)
 };
 const advance=()=>{
   renderer.info.reset();
   dynamics.step(1/120,held);dynamics.step(1/120,held);clock+=1/60;
   paint(1/60)
 };
 window.vdTool=([s,q,v,n])=>{
   startProLap();options.view=v;quality=q;film.resize(q);snap=true;
   let i=0;
   while((!state.timing||state.s<s)&&i++<15500)dynamics.step(1/120,held);
   if(i>=15500)throw Error('Missed benchmark station');
   clock=i/120;
   for(let k=0;k<9;k++)advance();
   complete();
   let calls=0,triangles=0;
   const begin=performance.now();
   for(let k=0;k<n;k++){
     advance();
     calls+=renderer.info.render.calls;triangles+=renderer.info.render.triangles;
   }
   complete();
   const elapsed=performance.now()-begin;
   return {q,v,s,n,bootError,width:canvas.width,height:canvas.height,ms:+(elapsed/n).toFixed(2),
     fps:+(1000*n/elapsed).toFixed(1),calls:Math.round(calls/n),triangles:Math.round(triangles/n)}
 }
}
withGame({width,height:Math.round(width*9/16),hash:'#'+(process.env.VD_CAR||'w11'),modify:s=>{
 if(process.env.VD_GAME)s=fs.readFileSync(process.env.VD_GAME,'utf8');
 return edit(s,'tick(0);','('+measure.toString()+')()')
}},async page=>{
 for(const q of quality)for(const v of views)for(const s of stations)console.log(JSON.stringify(await page.evaluate(arg=>vdTool(arg),[s,q,v,count])))
}).catch(err=>{console.error(err);process.exitCode=1})
