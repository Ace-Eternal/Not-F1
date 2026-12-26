/* Measure the game's unmodified animation loop and 120 Hz physics. Use the
   demo driver with the HUD on and sound muted, or hold W for pit practice.
   Run tests sequentially on one GPU. VD_GAME can select a saved older build. */
'use strict';
const {withGame,edit}=require('./browser.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict');
const env=process.env,width=Number(env.VD_WIDTH||1512),height=Number(env.VD_HEIGHT||945);
const dpr=Number(env.VD_DPR||2),car=env.VD_CAR||'rb20';
const views=(env.VD_VIEW||'0,1,2').split(',').map(Number);
const pit=env.VD_PIT==='1',laps=Number(env.VD_LAPS||1);
function observe(){
 const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 window.vdTool={
   device:{renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
     browser:navigator.userAgent,css:[innerWidth,innerHeight],dpr:devicePixelRatio,length:trackLength},
   run({car,view,pit,laps}){
     if(!carKeys.includes(car))throw Error('Unknown car '+car);
     mountCar(carKeys.indexOf(car));
     options.watch=!pit;options.sound=options.music=options.paused=false;
     options.view=view;options.hud=true;clearInput();
     if(pit){
       dynamics=carPhysics();state=dynamics.state;dynamics.pitRequest();held.add('KeyW')
     }else startProLap();
     acc=lastTime=0;snap=dirty=true;
     const intervals=[],label=document.querySelector('#vd97 .graphics span');
     let previous,previousFrame,begin;
     return new Promise((resolve,reject)=>{
       function sample(t){
         if(previous===undefined)begin=t;
         else{
           if(quality!==2||label.textContent!=='FINE')return reject(Error('Left FINE'));
           if(frame!==previousFrame+1||document.hidden)return reject(Error('Interrupted animation loop'));
           const w=film.viewport?.z||canvas.width,h=film.viewport?.w||canvas.height;
           intervals.push([+(t-previous).toFixed(3),+state.s.toFixed(3),state.timing?state.lap:0,
             w,h,typeof fineLoad==='number'?fineLoad:0]);
         }
         previous=t;previousFrame=frame;
         if(pit?state.pit.stops>0&&state.s>185&&state.s<500:state.lap>laps){
           clearInput();
           return resolve({intervals,output:[canvas.width,canvas.height],time:state.lastLap,
             stops:state.pit.stops,error:gl.getError(),lost:gl.isContextLost()})
         }
         if(t-begin>180000*laps)return reject(Error('Incomplete drive at '+state.s));
         requestAnimationFrame(sample)
       }
       requestAnimationFrame(sample)
     })
   }
 }
}
const rounded=value=>+value.toFixed(2);
function stats(rows){
 const dt=rows.map(row=>row[0]).sort((a,b)=>a-b),n=dt.length;
 const span=dt.reduce((sum,t)=>sum+t,0);
 const at=q=>dt[Math.ceil(n*q)-1];
 let elapsed=0,first=0,min=Infinity,atMetre=null;
 // Shortest run of complete frame intervals ending at each frame that
 // covers a second. Retain the actual time, including stalls and overshoot.
 for(let i=0;i<n;i++){
   elapsed+=rows[i][0];
   while(elapsed-rows[first][0]>=1000)elapsed-=rows[first++][0];
   if(elapsed<1000)continue;
   const rate=1000*(i-first+1)/elapsed;
   if(rate<min){min=rate;atMetre=rows[i][1]}
 }
 return {frames:n,fps:rounded(n*1000/span),low1s:n&&isFinite(min)?rounded(min):null,
   endMetre:atMetre,p95ms:at(.95),p99ms:at(.99),maxMs:dt[n-1],over24ms:dt.filter(t=>t>24).length}
}
async function run(){
 assert(views.every(v=>Number.isInteger(v)&&v>=0&&v<=3)&&Number.isInteger(laps)&&laps>0);
 assert(['f97','veloce','serra','w11','rb20','mp421'].includes(car));
 assert(!views.includes(3)||['veloce','serra'].includes(car),'No bonnet camera on this car');
 const runs=[];
 await withGame({width,height,deviceScaleFactor:dpr,hash:'#'+car,
   init:`localStorage.setItem('vale-dourado.1997.graphics','fine');
         localStorage.setItem('vale-dourado.1997.garage',${JSON.stringify(car)});`,
   modify:src=>edit(env.VD_GAME?fs.readFileSync(env.VD_GAME,'utf8'):src,'tick(0);',
     '('+observe.toString()+')();tick(0);')},async page=>{
   await page.waitForFunction(()=>window.vdTool?.run&&!document.getElementById('vd-loading'));
   const device=await page.evaluate(()=>vdTool.device);
   console.log(JSON.stringify(device));
   for(const view of views){
     const result=await page.evaluate(args=>vdTool.run(args),{car,view,pit,laps});
     const {intervals,output,time,stops,error,lost}=result;
     assert(!lost&&!error&&intervals.length>1);
     assert(pit?stops===1:time>0);
     const timed=pit?intervals:intervals.filter(row=>row[2]&&row[2]<=laps);
     const sizes={};
     for(const row of timed){
       const key=row[3]+'x'+row[4];sizes[key]=(sizes[key]||0)+1
     }
     const sections=[];
     if(!pit)for(let m=0;m<device.length;m+=100){
       const part=timed.filter(row=>row[1]>=m&&row[1]<m+100);
       assert(part.length,'Missing station '+m);sections.push([m,stats(part).fps])
     }
     const report={car,view,pit,output,time,stops,fromGrid:stats(intervals),measured:stats(timed),
       fullPercent:rounded(100*(sizes[output.join('x')]||0)/timed.length),sizes,sections};
     console.log(JSON.stringify(report));
     runs.push({...report,intervals});
     if(env.VD_LOG)fs.writeFileSync(env.VD_LOG,JSON.stringify({device,
       columns:['ms','station','lap','sceneWidth','sceneHeight','load'],runs}))
   }
 });
 if(env.VD_MIN_FPS)for(const r of runs){
   assert(r.fromGrid.low1s>=Number(env.VD_MIN_FPS),r.car+' view '+r.view+' low '+r.fromGrid.low1s+' at '+r.fromGrid.endMetre+' m')
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});
