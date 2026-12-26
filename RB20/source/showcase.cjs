/* Capture the actual WebGL game with a deterministic camera orbit. */
'use strict';
const {edit,withGame,root}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict'),{once}=require('node:events'),{spawn}=require('node:child_process');
const path=require('node:path'),fs=require('node:fs');
const out=path.join(root,'RB20/previews');
function recorder(){
  if(!state.rb20)throw Error('RB20 expected');
  inspection.toggle(); options.hud=false;
  window.vdTool=(i,n)=>{
    const a=-2.3+2*Math.PI*i/n;
    const c=Math.cos(a),s=Math.sin(a);
    // Tighten the lens for the narrow nose-on and tail-on silhouettes.
    window.rbPose=[a,.158+.165*c*c+.031*Math.sin(2*a+.18),
      22.8+8.56*Math.sqrt(s*s+.042),0,.394-.021*c*c,-.366+.622*c];
    const keys=new Set(c>.724?['ShiftLeft']:[]);
    for(let j=0;j<4;j++)dynamics.step(1/120,keys);
    clock+=1/30;snap=true;paint(1/30);
    return canvas.toDataURL('image/jpeg',.986).split(',')[1]
  }
}
async function run(){
  fs.mkdirSync(out,{recursive:true});
  if(!process.argv.includes('--stills'))await withGame({hash:'#rb20',width:1920,height:1080,modify:s=>{
    s=edit(s,'let [a,b,f,x,y,z]=p;','let [a,b,f,x,y,z]=window.rbPose;');
    s=edit(s,'const dist=5.85;','const dist=7.23;');
    return edit(s,'tick(0);','('+recorder.toString()+')();')
  }},async page=>{
    const encoder=spawn(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0',
     '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16',
     '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',path.join(out,'RB20-360.mp4')],{stdio:['pipe','inherit','inherit']})
    const stop=once(encoder,'close')
    try{
      for(let i=-2;i<480;i++){
        const buf=Buffer.from(await page.evaluate(i=>vdTool(i,480),i),'base64');
        if(i<0)continue;
        if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
        if(i%120===0)console.log('Orbit',i)
      }
    }finally{encoder.stdin.end()}
    assert.equal((await stop)[0],0)
  })
  if(process.argv.includes('--orbit'))return;
  // Unedited screenshots from the interactive, network-disabled page.
  await withGame({hash:'#rb20-front',width:2560,height:910},async page=>{
    const still=async name=>{
      // Let the framing settle, then retain enough frames to integrate
      // every subpixel position even on a laptop sharing its GPU.
      await page.waitForTimeout(1430);
      await page.evaluate(()=>new Promise(done=>{
        let frames=16;
        function next(){if(--frames<=0)done();else requestAnimationFrame(next)}
        requestAnimationFrame(next)
      }));
      await page.screenshot({path:path.join(out,name+'.jpg'),type:'jpeg',quality:99});
      console.log('Game lens',name)
    };
    const press=k=>page.keyboard.press(k);
    await page.waitForSelector('#vd97 .inspectStudio[aria-pressed="true"]');
    await press('h');await still('wing-studio');
    await press('l');await still('wing-track');
    await press('l');await press('c');
    await page.setViewportSize({width:2432,height:1304});
    await still('launch-game');await press('c');
    await page.setViewportSize({width:2200,height:1416});
    await still('launch-front')
  });
  if(process.argv.includes('--front'))return;
  // Capture the normal camera and interactive HUD without instrumenting the game.
  await withGame({hash:'#rb20',width:1920,height:1080},async page=>{
    const shot=async(name,ms=1150)=>{
      await page.waitForTimeout(ms)
      await page.screenshot({path:path.join(out,name+'.jpg'),type:'jpeg',quality:97})
    }
    const press=k=>page.keyboard.press(k)
    await shot('grid',1700);await press('p');await shot('inspect')
    await press('h');await shot('in-game')
    for(let i=1;i<=13;i++){
      await press('c')
      const name=({1:'side',4:'wheel',5:'pod',6:'cover',7:'controls',8:'wing',11:'nose',12:'diffuser'})[i]
      if(i===8||i===9)await page.locator('#vd97 .demoDRS').evaluate(el=>el.click())
      if(name)await shot(name,1150)
    }
    await press('p');await press('c');await shot('cockpit');await press('o');await shot('racing',6100)
  })
}
run().catch(e=>{console.error(e);process.exitCode=1})
