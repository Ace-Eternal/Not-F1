/* 60 Hz deterministic capture, two real physics steps per frame. Record the
   original engine, transmission, tyres and environment with music disabled against the same simulation clock, then mux once. */
'use strict';
const run=require('./rigtest.cjs');
function edit(src,tag,replacement){
 const i=src.indexOf(tag);
 if(i<0||src.indexOf(tag,i+1)>=0)throw Error('No unique slot for '+tag);
 return src.slice(0,i)+replacement+src.slice(i+tag.length)
}
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict');
const {once}=require('node:events'),{spawn,execFileSync}=require('node:child_process');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'VD-recording-'));
const fps=60,film=path.join(dir,'game.mp4'),audioTrack=path.join(dir,'sound.s16le');
const sample=+process.env.VD_SECONDS||0;
process.env.WIDTH=String(+(process.env.WIDTH||1920));process.env.HEIGHT=String(+process.env.WIDTH*9/16);
const output=process.argv[2]||path.resolve(__dirname,'../previews/SF26-Onboard.mp4');
function capture(){
 const fps=60;
 options.inspect=false;options.watch=true;options.view=1;
 options.music=false;options.sound=true;options.hud=false;
 startProLap();quality=2;film.resize(quality);
 clock=0;snap=true;paint(0);
 let frameIndex=0,onGrid=172,endTime=0;
 window.vdClock=0;audio.start();
 let pcm,filmed=false;
 function record(){
   clock=window.vdClock=frameIndex/fps;
   if(frameIndex===11)held.add('KeyZ');
   if(frameIndex===86)held.delete('KeyZ');
   if(frameIndex===103)held.add('KeyQ');
   if(frameIndex===126)held.delete('KeyQ');
   if(frameIndex>=onGrid){
     dynamics.step(1/120,held);dynamics.step(1/120,held)
   }
   paint(1/fps);
   if(state.lap===2&&!endTime)endTime=frameIndex+85;
   if(state.impact>.05||state.surface!=='road'||!state.sf26||car.helmet.visible||!car.ready||renderer.getContext().isContextLost())throw Error('Frame invalid at '+state.s);
   frameIndex++;
   return {data:canvas.toDataURL('image/jpeg',.978).split(',')[1],s:state.s,speed:state.speed*3.6,lap:state.lap,time:state.lastLap,
     gear:state.gear,drs:state.drs,energy:state.energy,steer:state.steer,wet:state.wet,done:endTime&&frameIndex>=endTime};
 }
 async function soundtrack(){
   if(filmed)throw Error('Already encoded');
   filmed=true;
   const mix=await window.offlineMix.startRendering(),n=Math.round(frameIndex*mix.sampleRate/fps);
   pcm=new Int16Array(n*2);
   let peak=0,power=0;
   for(let channel=0;channel<2;channel++){
     const x=mix.getChannelData(channel);
     for(let i=0;i<n;i++){
       const value=x[i]*Math.min(1,i/5400,(n-i)/19200);
       peak=Math.max(peak,Math.abs(value));power+=value*value;
       pcm[2*i+channel]=Math.round(Math.max(-1,Math.min(1,value))*32767);
     }
   }
   return {peak,rms:Math.sqrt(power/(n*2)),bytes:pcm.byteLength}
 }
 function block(i,n){
    const bytes=new Uint8Array(pcm.buffer,i,Math.min(n,pcm.byteLength-i));
    if(bytes.toBase64)return bytes.toBase64();
    let s='';for(let i=0;i<bytes.length;i+=32768)s+=String.fromCharCode(...bytes.subarray(i,i+32768));
    return btoa(s)
 }
 return {record,soundtrack,block}
}
async function start(){
 const ffmpeg=process.env.FFMPEG||'ffmpeg';
 const modify=src=>{
    const offline=edit(src,"ac=new Audio({latencyHint:'interactive'});","ac=window.offlineMix=new OfflineAudioContext(2,48000*"+(sample?Math.ceil(sample)+1:80)+",48000);");
    const schedule=edit(offline.replaceAll("if(ac.state!=='running') ac.resume().catch(()=>{});",""),"const t=ac.currentTime;","const t=window.vdClock;");
    return edit(schedule,'tick(0);','window.vdTool=('+capture.toString()+')();');
 };
 await run('film','sf26-cockpit',async ({p})=>{
   await p.waitForFunction(()=>!!window.vdTool);
   const enc=spawn(ffmpeg,['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
      '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','5','-preset','medium','-crf','17',
      '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',film],{stdio:['pipe','inherit','inherit']});
   const finish=once(enc,'close');
   let i=0,frame,peak=0;const trace=[];
   try{
     do{
       frame=await p.evaluate(()=>vdTool.record());
       const packed=Buffer.from(frame.data,'base64');
       if(!enc.stdin.write(packed))await once(enc.stdin,'drain');
       if(!(i%6)){const {data,...row}=frame;trace.push([i,row])}
       if(!(i%300))console.log('Frames',i,'lap',frame.lap,'distance',frame.s.toFixed(2),'speed',Math.round(frame.speed));
       peak=Math.max(peak,frame.speed);
       i++;
     }while(!frame.done&&i<fps*(sample||77));
     if(!sample)assert(frame.done&&frame.lap===2&&frame.time>40&&peak>273);
   }finally{enc.stdin.end()}
   assert.equal((await finish)[0],0);
   console.log('Total',i,'frames, peak',peak.toFixed(1),'lap',Number(frame.time||0).toFixed(3));
   const sound=await p.evaluate(()=>vdTool.soundtrack());console.log('Audio',sound);
   assert(sound.rms>.001&&sound.peak<=1.04&&sound.bytes===i*48000/fps*4);
   if(!sample)fs.writeFileSync('checks/film.json',JSON.stringify({frames:i,fps,lapTime:frame.time,peakKmh:peak,audio:sound,trace}));
   const fd=fs.openSync(audioTrack,'w');
   try{
     const size=1024*1024;
     for(let pos=0;pos<sound.bytes;pos+=size){
       const s=await p.evaluate(([offset,size])=>vdTool.block(offset,size),[pos,size]);
       fs.writeSync(fd,Buffer.from(s,'base64'));
     }
   }finally{fs.closeSync(fd)}
 },modify);
 fs.mkdirSync(path.dirname(output),{recursive:true});
 execFileSync(ffmpeg,['-nostdin','-loglevel','error','-y','-i',film,'-f','s16le','-ar','48000','-ac','2','-i',audioTrack,
    '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',output],{stdio:'inherit'});
 console.log('Saved',output);fs.rmSync(dir,{recursive:true,force:true})
}
start().catch(e=>{console.error(e,'Working directory',dir);process.exitCode=1});
