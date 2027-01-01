/* Real RAF solo laps at FINE quality. Keep the user's option and scene
 * machinery untouched; the game's O key starts its built-in pro driver. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {edit,withGame}=require('../../Circuit/source/browser.cjs');
const {stats,rounded}=require('../../Circuit/source/frame_stats.cjs');
const key=process.env.VD_CAR||'rb14d',view=Number(process.env.VD_VIEW||1);
function observe(){
 const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 options.sound=true;options.music=false;
 const rows=[],started=performance.now(),label=document.querySelector('#vd97 .graphics span');
 let prior,frameBefore,resolve,reject,seen=0;
 let tickStamp,callbackLagMs,tickMs;
 const tick0=tick;
 tick=function(t){
   const entry=performance.now();tick0(t);
   tickStamp=t;tickMs=performance.now()-entry;callbackLagMs=entry-t
 };
 const done=new Promise((ok,fail)=>{resolve=ok;reject=fail});
 window.vdTool={done,device:{renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
   browser:navigator.userAgent,css:[innerWidth,innerHeight],dpr:devicePixelRatio},start(){
    renderer.info.autoReset=false;renderer.info.reset();
    requestAnimationFrame(read)
 }};
 function read(t){
   if(tickStamp!==t||document.hidden||gl.isContextLost()||quality!==2||label.textContent!=='FINE')
      return reject(Error('Interrupted active solo sample'));
   if(performance.now()-started>240000)return reject(Error('No completed solo lap in four minutes'));
   if(!options.watch||!state.started)return requestAnimationFrame(read);
   if(prior!=null){
      if(frame!==frameBefore+1)return reject(Error('Missed rendered frame'));
      rows.push([+(t-prior).toFixed(3),+state.s.toFixed(2),state.timing?'lap':'start',
       film.viewport.z,film.viewport.w,fineLoad,options.view,carKeys[selection],
       +(performance.now()-started).toFixed(2),1,renderer.info.render.calls,renderer.info.render.triangles,
       renderer.info.programs.length,renderer.info.memory.geometries,renderer.info.memory.textures,
       +callbackLagMs.toFixed(3),+tickMs.toFixed(3)]);
      seen+=t-prior
   }
   renderer.info.reset();frameBefore=frame;prior=t;
   if(state.lap>1)return resolve({rows,output:[canvas.width,canvas.height],error:gl.getError(),
        phase:'complete',finish:[state.lastLap],field:[carKeys[selection]]});
   if(seen>150000)return reject(Error('Solo lap timed out'));
   requestAnimationFrame(read)
 }
}
(async()=>{
 assert(['rb14','rb14d'].includes(key)&&[0,1].includes(view));
 const start=Date.now();
 await withGame({width:Number(process.env.VD_WIDTH||1512),height:Number(process.env.VD_HEIGHT||945),
   deviceScaleFactor:Number(process.env.VD_DPR||2),hash:'#'+key+(view?'-cockpit':''),
   init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
   modify:s=>edit(s,'tick(0);','('+observe.toString()+')();tick(0);')},async p=>{
    await p.waitForFunction(()=>window.vdTool&&!document.getElementById('vd-loading'),null,{timeout:100000});
    const device=await p.evaluate(()=>vdTool.device),readyMs=Date.now()-start;
    await p.keyboard.press('o');
    await p.evaluate(()=>vdTool.start());
    const {rows,...info}=await p.evaluate(()=>vdTool.done);
    assert(!info.error&&info.finish[0]>0&&rows.length>1);
    assert(rows.every(row=>row[6]===view&&row[7]===key));
    const sizes={};for(const r of rows){const dim=r[3]+'x'+r[4];sizes[dim]=(sizes[dim]||0)+1}
    const avg=i=>Math.round(rows.reduce((a,r)=>a+r[i],0)/rows.length);
    const report={...info,readyMs,measured:stats(rows),sizes,calls:avg(10),triangles:avg(11),
       fullPercent:rounded(100*(sizes[info.output.join('x')]||0)/rows.length)};
    console.log(JSON.stringify({device,report}));
    fs.writeFileSync(process.env.VD_LOG,JSON.stringify({device,test:{type:'solo',view,sound:true},report,
     columns:['ms','station','phase','sceneWidth','sceneHeight','load','view','model','wallMs','seat','calls',
     'triangles','programs','geometries','textures','callbackLagMs','tickMs'],rows}))
   })
})().catch(e=>{console.error(e);process.exitCode=1})
