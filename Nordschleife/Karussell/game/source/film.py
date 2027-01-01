"""Record the installed SF-26 running normal physics with scripted keys and in-game engine sound.
The capture clock is a multiple of 120 Hz so 8-Hz input and 60-Hz output coincide exactly.
"""
from pathlib import Path
import json,subprocess,base64,sys
import numpy as np
from fleet import browser,page,ready,pageurl,sync_playwright,WORK,GAME,ROOT
FPS=60
DURATION=27
HZ=120
OUT=ROOT/'Play'/'Karussell-Drive.mp4'
MOVIE=WORK/'run.mp4'
AUDIO=WORK/'engine.pcm'
SETUP="""
if (location.protocol==='file:'){
 for (const [k,v] of Object.entries({camera:0,quality:2,audio:1,braking:0,guide:0,turn:1})) localStorage.setItem('not-f1.karussell.'+k,v);
}
const raf=window.requestAnimationFrame;
let callback,secs=0;
window.requestAnimationFrame=cb=>cb.name==='tick'?(callback=cb,1):raf(cb);
window.advance=i=>{
  secs=i/120;
  const t=1e7+1000*secs;
  if(i===0)performance.now=()=>1e7+1000*secs;
  callback(t);
};
window.AudioContext=function(){
 const ctx=window.trackAudio=new OfflineAudioContext(2,48000*27,48000);
 Object.defineProperty(ctx,'currentTime',{get(){return secs}});
 ctx.resume=async()=>null;
 return ctx;
};
window.pcm=async()=>{
 const b=await trackAudio.startRendering();
 const l=b.getChannelData(0),r=b.getChannelData(1),samples=new Int16Array(b.length*2);
 for(let i=0;i<b.length;i++){
   samples[2*i]=Math.max(-32767,Math.min(32767,l[i]*32767));
   samples[2*i+1]=Math.max(-32767,Math.min(32767,r[i]*32767));
 }
 let out='',u=new Uint8Array(samples.buffer);
 for(let i=0;i<u.length;i+=24576)out+=btoa(String.fromCharCode(...u.subarray(i,i+24576)));
 return out;
};
"""
def record(b,smoke=False):
    p,errors=page(b,1920,1080)
    p.add_init_script(SETUP)
    p.goto(pageurl+'#sf26-chase')
    ready(p)
    events=json.loads((WORK/'sf26-input.json').read_text())
    assert p.evaluate('trackAudio.sampleRate')==48000
    shots={2:'Start',10.25:'Cockpit',13.25:'Karussell',15.75:'Aerial',17.75:'Exit',23.5:'Straight'}
    # Camera cuts use the regular view key. No teleportation or access to vehicle state.
    commands={4:'c',10.5:'ccc',14.5:'ccc',17:'cc',21.5:'ccc'}
    last=set()
    enc=None
    if not smoke:
        enc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',str(FPS),'-vcodec','mjpeg','-i','-','-c:v','libx264','-threads','5','-crf','18','-pix_fmt','yuv420p','-preset','medium','-maxrate','28M','-bufsize','48M','-an',str(MOVIE)],stdin=subprocess.PIPE)
    try:
        for tick in range(HZ*DURATION):
            is_frame=tick%(HZ//FPS)==0
            event=tick%15==0
            if not is_frame and not event:continue
            t=tick/HZ
            for key in commands.get(t,''):p.keyboard.press(key)
            p.evaluate('i=>advance(i)',tick)
            if event:
                n=tick//15
                keys=set(k[-1].lower() for k in events[n]) if n<len(events) else set()
                for k in last-keys:p.keyboard.up(k)
                for k in keys-last:p.keyboard.down(k)
                last=keys
            if is_frame and not smoke:
                enc.stdin.write(p.screenshot(type='jpeg',quality=95))
            if t in shots:
                dst=WORK if smoke else GAME/'checks'
                p.screenshot(path=dst/(shots[t]+'.jpg'),quality=97)
            if tick%(HZ*3)==0:
                print('seconds',t,p.evaluate("['elapsed','speed','remaining','bank','material','camName'].map(k=>document.getElementById(k).innerText)"),flush=True)
            assert not errors,errors
    finally:
        if enc:
            enc.stdin.close()
            if enc.wait():raise RuntimeError('Video encoding failed')
    assert '个人最佳' in p.locator('#panelBody').inner_text()
    print('timing',p.locator('#resultTime').inner_text(),flush=True)
    pcm=base64.b64decode(p.evaluate('pcm()'))
    a=np.frombuffer(pcm,dtype='<i2')/32768.
    assert len(a)==48000*2*DURATION
    rms=float(np.sqrt(np.mean(a*a)))
    print('volume',rms,np.max(abs(a)), 'errors',errors,flush=True)
    assert .001<rms<.8 and not errors
    p.close()
    if not smoke:
        AUDIO.write_bytes(pcm)
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(MOVIE),'-f','s16le','-ar','48000','-ac','2','-i',str(AUDIO),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(WORK/'play.mp4')],check=True)
        (WORK/'play.mp4').replace(OUT)
        print(OUT,OUT.stat().st_size)
if __name__=='__main__':
    subprocess.run(['node',str(GAME/'source/keyboard.cjs')],check=True,stdout=-1)
    with sync_playwright() as pw:
        b=browser(pw)
        record(b,'--smoke' in sys.argv)
        b.close()
