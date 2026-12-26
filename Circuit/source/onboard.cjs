/* 60 Hz deterministic capture, two real physics steps per frame. Record the
   original Web Audio graph against the same simulation clock, then mux once. */
'use strict';
const {edit,withGame,root}=require('./browser.cjs');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict');
const {once}=require('node:events'),{spawn,execFileSync}=require('node:child_process');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'VD-recording-'));
const fps=60,film=path.join(dir,'game.mp4'),audioTrack=path.join(dir,'sound.s16le');
const sample=+process.env.VD_SECONDS||0,width=sample?1152:1920,height=width*9/16;
const pit=process.env.VD_PIT==='1',hands=!pit&&process.env.VD_HANDS==='1';
const rb20=pit||process.env.VD_CAR==='rb20';
const output=process.argv[2]||path.join(root,pit?'Circuit/previews/RB20-pit.mp4':rb20?(hands?'RB20/previews/hands.mp4':'RB20/previews/RB20-onboard.mp4'):hands?'W11/previews/hands.mp4':'Circuit/previews/W11-onboard.mp4');
function capture(hands,pit){
 const fps=60;
 options.inspect=false;options.watch=!hands&&!pit;options.view=pit?0:1;
 options.music=false;options.sound=true;options.hud=false;
 if(pit)dynamics.pitRequest();
 else if(!hands)startProLap();
 clock=0;snap=true;
 let frameIndex=0,onGrid=pit?48:102,endTime=0;
 window.vdClock=0;audio.start();
 let pcm,filmed=false;
 function record(){
   clock=window.vdClock=frameIndex/fps;
   if(pit){
     held.add('KeyW');
     // Direct cuts between the live chase, helmet and trackside cameras.
     // No change in simulation time, car pose or input across a cut.
     const t=relative(state.s),stop=state.pit.service;
     const view=t< -142?0:t< -65?1:t< -31?2:t<8?0:t<19?1:
          t<28?0:stop<1.59?2:stop<2.81?0:t<42?1:t<79?0:t<126?1:0;
     if(view!==options.view){options.view=view;snap=true}
     if(t>186&&!endTime)endTime=frameIndex+55
   }else if(hands){
     const input=(key,from,to)=>{if(clock>=from&&clock<to)held.add(key);else held.delete(key)};
     input('KeyZ',.62,8.96);
     input('KeyQ',1.6,3.32);
     input('KeyD',3.63,3.998);
     input('KeyE',4.82,7.173);
     input('ShiftLeft',5.72,6.65);
     input('KeyX',7.48,8.377);
     input('KeyW',9.47,14);
   }else{
     if(frameIndex===17)held.add('KeyQ');
     if(frameIndex===40)held.delete('KeyQ');
   }
   if(hands||frameIndex>=onGrid){
     dynamics.step(1/120,held);dynamics.step(1/120,held)
   }
   paint(1/fps);
   if(state.lap===2&&!endTime)endTime=frameIndex+65;
   if(state.impact>.05||state.surface!=='road')throw Error('Unexpected contact at '+state.s);
   frameIndex++;
   return {data:canvas.toDataURL('image/jpeg',.975).split(',')[1],s:state.s,speed:state.speed*3.6,lap:state.lap,time:state.lastLap,stops:state.pit.stops,done:hands?frameIndex>=13.4*fps:endTime&&frameIndex>=endTime};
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
 await withGame({width,height,hash:rb20?'#rb20-cockpit':'#cockpit',modify:src=>{
    const offline=edit(src,"ac=new Audio({latencyHint:'interactive'});","ac=window.offlineMix=new OfflineAudioContext(2,48000*"+(sample?Math.ceil(sample)+1:hands?15:78)+",48000);");
    const schedule=edit(offline.replaceAll("if(ac.state!=='running') ac.resume().catch(()=>{});",""),"const t=ac.currentTime;","const t=window.vdClock;");
    return edit(schedule,'tick(0);','window.vdTool=('+capture.toString()+')('+hands+','+pit+');');
 }},async p=>{
   await p.waitForFunction(()=>!!window.vdTool);
   const enc=spawn(ffmpeg,['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
      '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','5','-preset','fast','-crf','18',
      '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',film],{stdio:['pipe','inherit','inherit']});
   const finish=once(enc,'close');
   let i=0,frame,peak=0;
   try{
     do{
       frame=await p.evaluate(()=>vdTool.record());
       const packed=Buffer.from(frame.data,'base64');
       if(!enc.stdin.write(packed))await once(enc.stdin,'drain');
       if(!(i%300))console.log('Frames',i,'lap',frame.lap,'distance',frame.s.toFixed(2),'speed',Math.round(frame.speed));
       peak=Math.max(peak,frame.speed);
       i++;
     }while(!frame.done&&i<fps*(sample||77));
     if(!sample)assert(frame.done&&(pit?frame.stops===1&&frame.s>186:hands?peak>100:frame.lap===2&&frame.time>40));
   }finally{enc.stdin.end()}
   assert.equal((await finish)[0],0);
   console.log('Total',i,'frames, peak',peak.toFixed(1),'lap',Number(frame.time||0).toFixed(3));
   const sound=await p.evaluate(()=>vdTool.soundtrack());console.log('Audio',sound);
   assert(sound.rms>.001&&sound.peak<=1.04&&sound.bytes===i*48000/fps*4);
   const fd=fs.openSync(audioTrack,'w');
   try{
     const size=1024*1024;
     for(let pos=0;pos<sound.bytes;pos+=size){
       const s=await p.evaluate(([offset,size])=>vdTool.block(offset,size),[pos,size]);
       fs.writeSync(fd,Buffer.from(s,'base64'));
     }
   }finally{fs.closeSync(fd)}
 });
 fs.mkdirSync(path.dirname(output),{recursive:true});
 execFileSync(ffmpeg,['-nostdin','-loglevel','error','-y','-i',film,'-f','s16le','-ar','48000','-ac','2','-i',audioTrack,
    '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',output],{stdio:'inherit'});
 console.log('Saved',output);fs.rmSync(dir,{recursive:true,force:true})
}
start().catch(e=>{console.error(e,'Working directory',dir);process.exitCode=1});
