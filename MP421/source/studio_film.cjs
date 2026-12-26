/* The public studio, with the inspection camera driven along a closed rail.
   The first frame uses exactly the same 3:2 gate as the front shortcut. */
'use strict';
const {withGame,root,edit}=require('../../Circuit/source/browser.cjs');
const {once}=require('node:events'),{spawn}=require('node:child_process');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const middle=process.argv.includes('--middle'),wing=middle||process.argv.includes('--wing');
const dir=path.join(root,'MP421/previews'),fps=30,count=(middle?12:20)*fps;
const file=path.join(dir,middle?'MP421-middle.mp4':wing?'MP421-wing.mp4':'MP421-studio.mp4'),sample=process.argv.includes('--sample');

function director(wing,middle){
 if(!state.mp421||!options.studio||!options.inspect)throw Error('Expected the MP4-21 studio');
 options.hud=options.music=options.sound=false;
 const centre=[-.0035,.1914,18.520443,.0025,.495,-1.86683,5.85];
 // Azimuth from head-on, elevation, field of view, target and eye distance.
 // All points are measured in the car frame, with a real perspective lens.
 const rail=[centre,
  [.51,.184,21.70,0,.458,-1.022,6.47],
  [.96,.221,24.88,0,.448,-.699,7.4],
  [.88,.293,23.69,-.077,.358,-1.804,4.906],
  [.508,.36,20.9,-.032,.325,-2.228,3.25],
  [0,.322,17.71,0,.288,-2.222,4.45],
  [-.508,.211,19.15,.019,.323,-2.203,3.51],
  [-.916,.164,22.03,.063,.376,-1.544,5.31],
  [-.994,.143,24.21,0,.425,-.612,7.89],
  [-.519,.178,21.31,0,.462,-1.02,6.68],centre];
 // Six shots on the same interactive car. Change the real direction
 // of view on each side until the type moves across the reflection.
 const wingShots=[
   [[-.117,.303,10.82,0,.251,-2.419,5.07],[-.0065,.2547,9.91,0,.259,-2.428,5.355]],
   [[-.014,.220,8.31,-.484,.355,-2.389,1.546],[-.751,.326,10.6,-.498,.334,-2.397,1.55]],
   [[-.904,.105,14.8,.292,.295,-2.397,1.52],[-.447,.241,13.14,.278,.279,-2.424,1.78]],
   [[.751,.326,10.6,.498,.334,-2.397,1.55],[.014,.220,8.31,.484,.355,-2.389,1.546]],
   [[1.297,.199,12.53,-.54,.311,-2.409,1.572],[.679,.424,12.56,-.532,.319,-2.425,1.572]],
   [[-.0065,.2547,9.91,0,.259,-2.428,5.355],[-.117,.303,10.82,0,.251,-2.419,5.07]]
 ];
 window.vdTool=(t)=>{
   const k=Math.min(.999999,Math.max(0,(t-.034)/.932));
   const f=(rail.length-1)*k,j=Math.floor(f),q=f-j;
   const curve=rail[j].map((v,i)=>{
     const a=j?rail[j-1][i]:rail[1][i],b=rail[j+1][i],c=(rail[j+2]||rail[j])[i];
     return v+.5*q*((b-a)+q*(2*a-5*v+4*b-c+q*(3*(v-b)+c-a)));
   });
   if(middle){
     // Orbit each physical seam and return to the frontal view. At the
     // end of each sweep the silver wall reflects the nose and studio.
     const side=t<.5?-1:1;
     const k=.5-.5*Math.cos(4*Math.PI*t);
     curve.splice(0,7,side*(.022+.596*k),.231+.110*k,7.76+2.06*k,
                  side*(.526-.008*k),.282+.019*k,-2.492+.022*k,1.566,1.49);
   }else if(wing){
     const cuts=[0,4,8,12,16,18.45,20];
     const time=Math.min(19.99999,20*t);
     const shot=cuts.findIndex(end=>end>time)-1,[from,to]=wingShots[shot];
     const progress=(time-cuts[shot])/(cuts[shot+1]-cuts[shot]);
     const blend=.5-.5*Math.cos(progress*Math.PI);
     for(let i=0;i<7;i++)curve[i]=from[i]+(to[i]-from[i])*blend;
     curve[7]=1.77;
   }
   curve[0]+=Math.PI;window.railPose=curve;
   clock+=1/30;paint(1/30);
   return canvas.toDataURL('image/jpeg',.994).split(',')[1]
 }
}
withGame({hash:middle?'#mp421-wing-middle-right':wing?'#mp421-wing':'#mp421-studio',
 width:wing?(sample?960:1920):(sample?900:1800),
 height:wing?(sample?540:1080):(sample?600:1200),modify:s=>{
 s=edit(s,'let [a,b,f,x,y,z]=p;','let [a,b,f,x,y,z]=window.railPose||p;lensCut=true;');
 s=edit(s,'const dist=5.85;','const dist=window.railPose?.[6]??5.85;');
 if(wing)s=edit(s,'const wingLens=state.mp421?wingLenses[part-wingBase]:null;','const wingLens=window.railPose||wingLenses[part-wingBase];');
 return edit(s,'tick(0);','('+director.toString()+')('+wing+','+middle+');')
}},async page=>{
 const frame=async t=>Buffer.from(await page.evaluate(t=>window.vdTool(t),t),'base64');
 await frame(0);await frame(0);
 if(sample){
   for(let i=0;i<=20;i++)fs.writeFileSync(path.join(process.env.WORK,'key'+i+'.jpg'),await frame(wing?i/20:.034+.932*i/20));
   return
 }
 const tmp=file.replace('.mp4','.writing.mp4');
 const ffmpeg=spawn(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
  '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','15',
  '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',tmp],{stdio:['pipe','inherit','inherit']});
 const stopped=once(ffmpeg,'close');
 try{
   for(let i=0;i<count;i++){
     if(!ffmpeg.stdin.write(await frame(i/count)))await once(ffmpeg.stdin,'drain');
     if(i%120===0)console.log('Studio',i)
   }
 }finally{ffmpeg.stdin.end()}
 assert.equal((await stopped)[0],0);fs.renameSync(tmp,file);
 console.log('Saved',count,'frames')
}).catch(e=>{console.error(e);process.exitCode=1})
