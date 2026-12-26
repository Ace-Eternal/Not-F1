/* Measure the optical path in an isolated copy of the real renderer. The
   silver plate has no artwork. Recolour the red pigment and then the white
   lettering on the existing flap texture in GPU memory only, without moving
   the camera. Restrict the measurement to the visible plate silhouette. */
'use strict';
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const [x,y,w,h]=JSON.parse(readFileSync(require('node:path').join(__dirname,'../textures/layout.json'))).Front;
function instrument(x,y,w,h){
 options.hud=options.sound=options.music=false;
 if(!state.mp421||!options.studio)throw Error('MP4-21 wing camera required');
 const T=THREE,ink=mclaren.images.Markings,original=ink.image;
 const sheet=document.createElement('canvas'),view=document.createElement('canvas');
 sheet.width=original.width;sheet.height=original.height;
 const brush=sheet.getContext('2d',{willReadFrequently:true}),ctx=view.getContext('2d',{willReadFrequently:true});
 view.width=canvas.width;view.height=canvas.height;
 const repaint=(region)=>{
   brush.drawImage(original,0,0);
   if(region){
     const color=brush.getImageData(x,y,w,h),c=color.data;
     for(let i=0;i<c.length;i+=4){
       if(region==='letters'?c[i+1]>130:c[i]>177&&c[i+1]<80){
         c[i]=9;c[i+1]=255;c[i+2]=47;
       }
     }
     brush.putImageData(color,x,y);
   }
   ink.image=region?sheet:original;ink.needsUpdate=true;
 };
 function framePixels(){
   paint(0);
   ctx.drawImage(canvas,0,0);
   return ctx.getImageData(0,0,canvas.width,canvas.height).data
 }
 window.vdTool=()=>{
   window.wingYaw=0;
   framePixels();
   const plate=car.root.getObjectByName('Chassis · WingMirror');
   const silver=plate.material;
   if(silver.map||silver.metalness<.99||silver.roughness>.1)throw Error('Plate must be unpainted metal');
   // Perturb the live intermediate foil in isolation. The game draws the
   // foil from the chassis palette, which is also used for traced hits.
   const palette=car.root.getObjectByName('Chassis · Palette').material.map;
   const index=mclaren.data.plain.indexOf('Signal')*4;
   if(index<0)throw Error('Missing intermediate wing paint');
   const red=palette.image.data.slice(index,index+4);
   const changeFoil=flag=>{
      palette.image.data.set(flag?[6,254,37,255]:red,index);
      palette.needsUpdate=true;
   };
   const marker=new T.MeshBasicMaterial({color:0x00ff00,side:T.DoubleSide,toneMapped:false});
   const counts=[];
   try{
     for(const azimuth of [0,.197,-.197]){
       window.wingYaw=azimuth;
       plate.material=marker;
       const mask=framePixels();
       plate.material=silver;
       const plain=framePixels();
       repaint('letters');const letters=framePixels();
       repaint('paint');const paintColour=framePixels();
       repaint(null);
       changeFoil(true);const foil=framePixels();
       changeFoil(false);const reset=framePixels();
       const sides=[0,1].map(()=>({pixels:0,letters:0,paint:0,middle:0,noise:0}));
       for(let i=0;i<mask.length;i+=4){
         if(mask[i+1]<185||mask[i]>60||mask[i+2]>60)continue;
         const x=((i/4)%view.width)/view.width;
         const y=Math.floor(i/4/view.width)/view.height;
         if(Math.abs(x-.5)<.24||Math.abs(x-.5)>.413||y<.235||y>.47)continue;
         const half=sides[x<.5?0:1];
         const diff=image=>Math.abs(image[i]-plain[i])+Math.abs(image[i+1]-plain[i+1])+Math.abs(image[i+2]-plain[i+2]);
         half.pixels++;
         if(diff(letters)>80)half.letters++;
         if(diff(paintColour)>80)half.paint++;
         if(diff(foil)>100&&foil[i+1]>plain[i+1]+55&&plain[i]>plain[i+1]+32)half.middle++;
         if(diff(reset)>80)half.noise++
       }
       counts.push({azimuth,sides})
     }
   }finally{
     plate.material=silver;marker.dispose();repaint(null);changeFoil(false);window.wingYaw=0;
   }
   return counts
 };
}
withGame({width:1800,height:1080,hash:'#mp421-wing',modify:src=>{
 const fs=require('node:fs');
 if(process.env.MP421_TEMP_PAGE)src=fs.readFileSync(process.env.MP421_TEMP_PAGE,'utf8');
 src=edit(src,'let [a,b,f,x,y,z]=p;','let [a,b,f,x,y,z]=p;a+=window.wingYaw||0;');
 return edit(src,'tick(0);','('+instrument.toString()+')('+[x,y,w,h].join(',')+');')
}},async page=>{
 await page.waitForFunction(()=>typeof window.vdTool==='function');
 const report=await page.evaluate(()=>window.vdTool());
 console.log(JSON.stringify(report,null,1));
 for(let side=0;side<2;side++){
   const front=report[0].sides[side];
   assert(front.pixels>1000&&front.letters>50&&front.paint>240);
   assert(front.noise<front.letters*.06);
   assert(front.middle>300,'No visible intermediate-flap reflection');
   const middle=report.slice(1).map(r=>r.sides[side].middle);
   assert(Math.max(...middle)-Math.min(...middle)>.16*front.middle);
   assert(report.every(r=>r.sides[side].noise<10));
   const others=report.slice(1).map(r=>r.sides[side].letters);
   assert(Math.max(...others)-Math.min(...others)>.15*front.letters);
 }
 console.log('Both chrome plates independently reflect the middle blade, the printed blade and its lettering. Response changes with angle.')
}).catch(e=>{console.error(e);process.exitCode=1});
