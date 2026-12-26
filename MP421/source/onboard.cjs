/* Offline capture. One complete lap of the actual game, no video effects. */
'use strict';
const {edit,withGame,root}=require('../../Circuit/source/browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {once}=require('node:events'),{spawn}=require('node:child_process');
function pilot(){
 options.sound=options.music=options.hud=false;options.view=1;options.watch=true;
 startProLap();clock=0;snap=true;
 const keys=new Set();
 let end=0;
 window.vdTool=i=>{
   if(i===6)keys.add('KeyQ');
   if(i===18)keys.delete('KeyQ');
   for(let j=0;j<4;j++){
     if(i>=40)dynamics.step(1/120,keys);
     clock+=1/120;
   }
   if(state.impact>.01||state.surface!=='road')throw Error('Track departure at '+state.s);
   if(!end&&state.lap===2)end=i+38;
   paint(1/30);
   return {image:canvas.toDataURL('image/jpeg',.978).split(',')[1],
     speed:state.speed*3.6,s:state.s,gear:state.gear,lap:state.lastLap,done:end&&i>=end}
 }
}
withGame({width:1920,height:1080,hash:'#mp421-cockpit',modify:src=>edit(src,'tick(0);','('+pilot.toString()+')();')},async p=>{
 await p.waitForFunction(()=>typeof window.vdTool==='function');
 const enc=spawn(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0',
  '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16',
  '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',path.join(root,'MP421/previews/MP421-onboard.writing.mp4')],{stdio:['pipe','inherit','inherit']});
 const stopped=once(enc,'close');
 let peak=0,gear=0,lap=0;
 try{
    for(let i=0;i<2400;i++){
       const row=await p.evaluate(i=>window.vdTool(i),i);
       if(!enc.stdin.write(Buffer.from(row.image,'base64')))await once(enc.stdin,'drain');
       if(i%150===0)console.log(i,Math.round(row.s),row.gear,Math.round(row.speed));
       peak=Math.max(peak,row.speed);gear=Math.max(gear,row.gear);
       if(row.done){lap=row.lap;break}
    }
 }finally{enc.stdin.end()}
 assert.equal(await stopped.then(q=>q[0]),0);
 // The standing start is slower than the rolling laps in check.cjs.
 assert(Math.abs(lap-65.304)<.03&&Math.abs(peak-286.16)<.3&&gear===7);
 fs.renameSync(path.join(root,'MP421/previews/MP421-onboard.writing.mp4'),path.join(root,'MP421/previews/MP421-onboard.mp4'));
 console.log({peak,gear,lap})
}).catch(e=>{console.error(e);process.exitCode=1});
