/* A moving close inspection of the game car, at the grid and under the studio lights.
   No compositing. Each frame is taken from a local instance of the game. */
'use strict';
const {withGame,edit,root}=require('../../Circuit/source/browser.cjs');
const {spawn}=require('node:child_process'),{once}=require('node:events');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const proof=process.argv.includes('--proof');
const dest=process.env.RB20_FILM_DIR||(proof?
  fs.mkdtempSync(path.join(require('node:os').tmpdir(),'RB20-Wing-')):path.join(root,'RB20/previews'));
const fps=30,aspect=2.4;
const pi=Math.PI;
// Each key stores yaw offset from head-on, pitch, focus point, distance
// and horizontal field at that distance, in the model's metre units.
const shots=[
 {frames:120,from:[-.222,.302, .028,.31,-2.78,4.30,2.24],to:[.138,.338,-.017,.314,-2.78,4.03,2.197]},
 {frames:252,from:[-.281,.407,.632,.183,-2.705,2.08,1.109],
  via:[.026,.308,0,.137,-2.808,2.34,1.15],to:[-.449,.373,-.621,.187,-2.695,2.34,1.305]},
 {frames:111,track:true,from:[-.34,.382,.078,.291,-2.751,3.73,2.256],to:[.202,.318,-.061,.312,-2.786,4.12,2.202]},
 {frames:135,from:[.777,.269,0,.25,-.718,6.03,5.996],to:[1.105,.315,0,.304,-.53,6.55,6.325]}
];
const frameCount=shots.reduce((s,c)=>s+c.frames,0);
function lens(shot,i){
  const u=i/(shot.frames-1),t=u-(shot.via ? .455 : .716)*Math.sin(u*2*pi)/(2*pi);
  // A quadratic crosses the middle of the nose with continuous velocity.
  const [yaw,b,x,y,z,d,w]=shot.from.map((v,k)=>{
    const end=shot.to[k],arc=shot.via?4*(shot.via[k]-.5*(v+end)):0;
    return v+(end-v)*t+arc*t*(1-t);
  });
  const f=360/pi*Math.atan(w/(2*d*aspect));
  assert(f>5&&f<113);
  return [pi+yaw,b,f,x,y,z,d];
}
function setup(){
  if(!state.rb20||!options.inspect)throw Error('Front inspection view required');
  options.sound=options.music=options.hud=false;
  window.vdTool=([coords,track,samples])=>{
    window.rbLens=coords;options.studio=!track;clock+=1/30;snap=true;paint(1/30);
    // The same subpixel exposure sequence used when the player rests
    // the camera. Complete it before moving the camera again.
    if(!track)for(let j=1;j<samples;j++)rb20Studio();
    return canvas.toDataURL('image/jpeg',.995).split(',')[1];
  }
}
async function run(){
  fs.mkdirSync(dest,{recursive:true});
  const width=proof?1152:2160,height=width/aspect;
  const video=path.join(dest,'RB20-FrontWing.mp4'),temp=video+'.'+process.pid+'.tmp.mp4';
  try{
    await withGame({width,height,hash:'#rb20-front',modify:s=>{
      s=edit(s,'let [a,b,f,x,y,z]=p;','let [a,b,f,x,y,z]=window.rbLens;');
      s=edit(s,'aim.set(v.x+x,v.y+y+lensLift,v.z+z);','lensDistance=window.rbLens[6];lensGate=1;aim.set(v.x+x,v.y+y,v.z+z);');
      return edit(s,'tick(0);','('+setup.toString()+')();');
    }},async page=>{
      const take=async (shot,i)=>Buffer.from(await page.evaluate(args=>vdTool(args),
        [lens(shot,i),!!shot.track,proof?5:13]),'base64');
      const encoder=proof?null:spawn(process.env.FFMPEG||'ffmpeg',[
        '-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4',
        '-preset','slow','-crf','14','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-movflags','+faststart',temp],{stdio:['pipe','inherit','inherit']});
      const ended=encoder&&once(encoder,'close');
      let count=0;
      try{
        for(const [k,shot] of shots.entries()){
          if(!k||shot.track||shots[k-1].track)await take(shot,0);
          const size=proof?(shot.via?9:3):shot.frames;
          const indices=Array.from({length:size},(_,i)=>Math.round(i*(shot.frames-1)/(size-1)));
          for(const [j,i] of indices.entries()){
            const buf=await take(shot,i);
            if(proof)fs.writeFileSync(path.join(dest,'lens-'+k+'-'+j+'.jpg'),buf);
            else if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain');
            if(i%45===0)console.log('Camera',k+1,'frame',i,'of',shot.frames);
            count++;
          }
        }
      }finally{
        if(encoder){encoder.stdin.end();assert.equal((await ended)[0],0)}
      }
      assert.equal(count,proof?shots.reduce((n,s)=>n+(s.via?9:3),0):frameCount);
      console.log('Recorded',count,'frames',width,'x',height);
    });
    if(!proof)fs.renameSync(temp,video);
    console.log(proof?dest:video);
  }finally{fs.rmSync(temp,{force:true})}
}
run().catch(e=>{console.error(e);process.exitCode=1});
