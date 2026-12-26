/* Capture the actual WebGL game with a deterministic camera orbit. */
'use strict';
const {edit,withGame,root}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict'),{once}=require('node:events'),{spawn}=require('node:child_process');
const path=require('node:path'),fs=require('node:fs');
const out=path.join(root,'MP421/previews');
function recorder(){
  if(!state.mp421)throw Error('MP421 expected');
  inspection.toggle(); options.hud=false;
  window.vdTool=(i,n)=>{
    const a=-2.3+2*Math.PI*i/n;
    const c=Math.cos(a),s=Math.sin(a);
    // Tighten the lens for the narrow nose-on and tail-on silhouettes.
    window.mcPose=[a,.158+.165*c*c+.031*Math.sin(2*a+.18),
      19.3+7.29*Math.sqrt(s*s+.042),0,.394-.021*c*c,-.324+.572*c];
    const keys=new Set();
    for(let j=0;j<4;j++)dynamics.step(1/120,keys);
    clock+=1/30;snap=i===-2;paint(1/30);
    return canvas.toDataURL('image/jpeg',.986).split(',')[1]
  }
}
async function run(){
  fs.mkdirSync(out,{recursive:true});
  if(!process.argv.includes('--stills'))await withGame({hash:'#mp421',width:1920,height:1080,modify:s=>{
    s=edit(s,'let [a,b,f,x,y,z]=p;','let [a,b,f,x,y,z]=window.mcPose;');
    s=edit(s,'const dist=5.85;','const dist=7.23;');
    return edit(s,'tick(0);','('+recorder.toString()+')();')
  }},async page=>{
    const encoder=spawn(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0',
     '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16',
     '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',path.join(out,'MP421-360.writing.mp4')],{stdio:['pipe','inherit','inherit']})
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
    fs.renameSync(path.join(out,'MP421-360.writing.mp4'),path.join(out,'MP421-360.mp4'))
  })
  if(process.argv.includes('--video'))return;
  // Capture the normal camera and interactive HUD without instrumenting the game.
  await withGame({hash:'#mp421',width:1920,height:1080},async page=>{
    const shot=async(name,ms=1150)=>{
      await page.waitForTimeout(ms)
      await page.screenshot({path:path.join(out,name+'.jpg'),type:'jpeg',quality:97})
    }
    const press=k=>page.keyboard.press(k)
    await shot('grid',1700);await press('p');await shot('inspect')
    await press('h');await shot('in-game')
    for(let i=1;i<=26;i++){
      await press('c')
      const name=({1:'side',2:'three-quarter',3:'bow',4:'wheel',5:'pod',6:'cover',7:'controls',8:'wing',11:'nose',12:'diffuser',9:'side-detail',10:'overhead',13:'starboard',14:'gills',15:'lance',24:'tyre',25:'tread',26:'rear-wheel'})[i]

      if(name)await shot(name,1150)
    }
    await press('p');await press('c');await shot('cockpit');await press('o');await shot('racing',6100)
  })
}
run().catch(e=>{console.error(e);process.exitCode=1})
