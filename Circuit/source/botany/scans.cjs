/* Offline build only. No HTTP or node dependency is needed to play the game. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),hash=require('node:crypto');
const {execFileSync}=require('node:child_process');
const sharp=require('sharp');
const root=path.resolve(__dirname,'../..'),dest=path.join(root,'textures');
const cache=path.resolve(process.argv[2]||'./.forest-cache');
const assets=require('./assets.json');
const raw=(width,height,channels=4)=>({raw:{width,height,channels}});
const file=n=>path.join(cache,n);
function obtain(){
 fs.mkdirSync(cache,{recursive:true});
 for(const {files} of Object.values(assets))for(const [id,d] of Object.entries(files)){
   const digest=p=>hash.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
   if(fs.existsSync(file(id))&&digest(file(id))===d.sha256)continue;
   console.log('Reading',id);
   const scratch=file(id+'.part');
   execFileSync('curl',['-fsSL','--retry','3','-A','ValeDourado-offline-art/2.0',d.url,'-o',scratch]);
   if(digest(scratch)!==d.sha256)throw Error('File contents differ from CC0 manifest: '+id);
   fs.renameSync(scratch,file(id));
 }
}
function seed(s){
 const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296};
 return (a=0,b=1)=>a+rnd()*(b-a)
}
async function scan(name){
 const src=assets[name].files;
 const map=(re)=>Object.keys(src).find(k=>re.test(k));
 const read=async(p,ch=3)=>{
   const im=sharp(file(p));
   if(ch===1)im.greyscale();
   const {data,info}=await im.raw().toBuffer({resolveWithObject:true});
   if(info.channels!==ch||info.width!==1024||info.height!==1024)throw Error('Unexpected scan layout: '+p);
   return data
 };
 const alpha=map(/alpha\.jpg/i);
 return {color:await read(map(/_(diff|Diffuse)\.jpg/)),normal:await read(map(/_nor_gl\.jpg/)),alpha:alpha?await read(alpha,1):null}
}
async function encode(tag,pixels,w,h,channels,quality,resize){
 let img=sharp(pixels,raw(w,h,channels));
 if(resize)img=img.resize(resize,resize);
 const result=await img.webp({quality,alphaQuality:96,effort:5,smartSubsample:true}).toFile(path.join(dest,tag+'.webp'));
 console.log(tag,result.width,result.height,Math.round(result.size/1024)+' KiB')
}
// WebGL mip generation filters unassociated colour. Dilation keeps the green
// colour or normal of a neighbouring leaf instead of leaking transparent black.
function bleed(pixels,w,h,normal,iterations=6){
 const tagged=new Uint8Array(w*h);
 for(let i=0;i<w*h;i++)if(pixels[4*i+3]>17)tagged[i]=1;
 for(let step=1;step<=iterations;step++){
   for(let y=1;y<h-1;y++)for(let i=w*y+1;i<w*y+w-1;i++){
     if(tagged[i])continue;
     for(const u of [i-1,i+1,i-w,i+w]){
       if(!tagged[u]||tagged[u]>step)continue;
       tagged[i]=step+1;
       for(let c=0;c<3;c++){
         pixels[i*4+c]=pixels[u*4+c];
         if(normal)normal[i*3+c]=normal[u*3+c]
       }
       break
     }
   }
 }
}
async function surfaces(){
 const table={bark_brown_02:'bark',pine_bark:'barkPine',palm_bark:'barkPalm',eucalyptus_bark:'barkGum',fern_02:'ferns',tree_stump_01:'heartwood',forest_leaves_03:'humus',mossy_rock:'lichen'};
 for(const [name,tag] of Object.entries(table)){
   const {color,alpha,normal}=await scan(name);
   let rgba=null;
   if(alpha){
     rgba=Buffer.alloc(4*1024*1024);
     for(let i=0;i<alpha.length;i++){
       for(let c=0;c<3;c++)rgba[i*4+c]=color[i*3+c];
       rgba[i*4+3]=alpha[i]<13?0:alpha[i]
     }
     bleed(rgba,1024,1024,normal)
   }
   const resize=tag==='barkPalm'?512:undefined;
   await encode(tag,rgba||color,1024,1024,rgba?4:3,88,resize);
   await encode(tag+'N',normal,1024,1024,3,88,resize)
 }
}
module.exports={root,dest,file,cache,obtain,scan,encode,raw,bleed,seed,surfaces};
if(require.main===module){obtain();surfaces().catch(e=>{console.error(e);process.exitCode=1})}
