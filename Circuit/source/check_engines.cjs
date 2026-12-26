/* Render the offline game's own Web Audio graph. Only the clock and output
   device are replaced. Pass an output directory to keep the three previews. */
'use strict';
const {withGame,edit}=require('./browser.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const output=process.argv[2],cars=['W11','RB20','MP421'];

function capture(){
  const fps=60,rate=48000,seconds=10;
  window.vdTool=async name=>{
    const v8=name==='MP421';
    const d=makePhysics(true,true,false,name==='W11',name==='RB20',v8);
    const game=makeAudio(),ctx=window.offlineMix;
    const settings={music:false,sound:true,paused:false,view:1};
    const s=d.state,gas=new Set(['KeyW']),brake=new Set(['KeyS']),none=new Set();
    let maxRPM=0,up=0,down=0,prev=1;
    game.start();
    for(let frame=0;frame<seconds*fps;frame++){
      const t=window.vdClock=frame/fps;
      const input=t<1?none:t<7?gas:t<7.7?none:brake;
      d.step(1/120,input);d.step(1/120,input);
      if(s.surface!=='road'||s.impact>.01)throw Error('Left straight at '+t);
      camera.position.set(s.x,s.y+1,s.z);
      camera.updateMatrixWorld();
      game.update(s,t,settings);
      maxRPM=Math.max(maxRPM,s.rpm);
      up+=+(s.gear>prev);down+=+(s.gear<prev);prev=s.gear;
    }
    // Stationary shaft-speed holds at the same vehicle speed. Verify the
    // firing order in the actual mix, plus the M and Esc envelopes.
    const holds=v8?[8700,13800,18300]:[7600,9500,12200];
    const steady={...s,gear:2,throttle:1,brake:0,shifting:0,speed:0,slip:0,wheelspin:0};
    for(let i=0;i<7*fps;i++){
      const t=window.vdClock=seconds+i/fps;
      steady.rpm=holds[Math.min(2,Math.floor(i/fps))];
      settings.sound=i<3*fps||i>=4*fps;
      settings.paused=i>=5*fps&&i<6*fps;
      game.update(steady,t,settings);
    }
    const mix=await ctx.startRendering(),x=mix.getChannelData(0);
    const rms=a=>Math.sqrt(a.reduce((sum,v)=>sum+v*v,0)/a.length);
    const tones=holds.map((rpm,j)=>{
      const expected=rpm*(v8?8:6)/120;
      const segment=x.subarray((seconds+j+.45)*rate,(seconds+j+.95)*rate);
      function energy(f){
        let re=0,im=0;
        for(let i=0;i<segment.length;i++){
          const w=2*Math.PI*i*f/rate;
          re+=segment[i]*Math.cos(w);im+=segment[i]*Math.sin(w);
        }
        return Math.hypot(re,im)/segment.length
      }
      const values=Array.from({length:17},(_,i)=>energy(expected+i-8));
      return {expected,offset:values.indexOf(Math.max(...values))-8,amp:values[8]}
    });
    const pcm=new Int16Array(seconds*rate*2);
    let peak=0;
    for(let c=0;c<2;c++){
      const data=mix.getChannelData(c);
      for(let i=0;i<seconds*rate;i++){
        const v=data[i];
        peak=Math.max(peak,Math.abs(v));
        pcm[i*2+c]=Math.round(v*32767*Math.min(1,i/1200,(seconds*rate-i)/9600));
      }
    }
    return {maxRPM,up,down,peak,tones,rms:rms(x.subarray(0,seconds*rate)),
      muted:rms(x.subarray(13.6*rate,14*rate)),unmuted:rms(x.subarray(14.6*rate,15*rate)),
      paused:rms(x.subarray(15.6*rate,16*rate)),resumed:rms(x.subarray(16.6*rate)),
      wav:new Uint8Array(pcm.buffer).toBase64()};
  }
}

withGame({width:800,height:450,modify:src=>{
  let code=edit(src,"ac=new Audio({latencyHint:'interactive'});",
                    "ac=window.offlineMix=new OfflineAudioContext(2,48000*17,48000);");
  code=edit(code,"if(ac.state!=='running') ac.resume().catch(()=>{});","");
  code=edit(code,"const t=ac.currentTime;","const t=window.vdClock;");
  return edit(code,'tick(0);','('+capture.toString()+')();');
}},async page=>{
  await page.waitForFunction(()=>!!window.vdTool);
  if(output)fs.mkdirSync(output,{recursive:true});
  for(const name of cars){
    const {wav,...m}=await page.evaluate(name=>vdTool(name),name);
    console.log(name,m);
    assert(m.up>=3&&m.down>=3&&m.maxRPM>(name==='MP421'?18000:12000));
    assert(m.rms>.045&&m.rms<.32&&m.peak<1&&m.muted<.0001&&m.paused<.0001);
    assert(m.unmuted>.045&&m.resumed>.045);
    assert(m.tones.every(t=>Math.abs(t.offset)<=1&&t.amp>.012),'Firing tone missing or off pitch');
    if(output)execFileSync(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','s16le','-ar','48000',
        '-ac','2','-i','pipe:0',path.join(output,name+'.wav')],{input:Buffer.from(wav,'base64')});
  }
}).catch(e=>{console.error(e);process.exitCode=1});
