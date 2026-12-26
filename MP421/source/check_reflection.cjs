// Run on a temporary copy. Feed black instead of a local light probe in
// one frame with exactly the same car, camera, sun, track and exposure.
'use strict';
const {edit,withGame}=require('../../Circuit/source/browser.cjs');
const assert=require('node:assert/strict');
function inspect(){
 options.sound=options.hud=false;options.inspect=true;
 inspection.reset();snap=true;paint(1/30);
 const {stand,moving,roadLight}=window.chromeTest;
 const hdrCube=roadLight.value;
 const reader=document.createElement('canvas');reader.width=canvas.width;reader.height=canvas.height;
 const ctx=reader.getContext('2d',{willReadFrequently:true});
 const shot=()=>{
   paint(0);ctx.drawImage(canvas,0,0);
   return ctx.getImageData(0,0,canvas.width,canvas.height).data
 };
 const map=new THREE.WebGLCubeRenderTarget(4);
 map.clear(renderer,true,true,true);
 const a=shot();
 roadLight.value=map.texture;
 const b=shot();
 roadLight.value=hdrCube;
 const c=shot();
 let changed=0,noise=0,contrast=0;
 for(let i=0;i<a.length;i+=4){
   const err=(x,y)=>Math.abs(x[i]-y[i])+Math.abs(x[i+1]-y[i+1])+Math.abs(x[i+2]-y[i+2]);
   const l=err(a,b);
   if(l>45){changed++;contrast+=l/3}
   if(err(a,c)>45)noise++;
 }
 map.dispose();
 const visible=[];
 car.root.traverse(o=>{
    if(!o.isMesh||!o.material.name.startsWith('03 · '))return;
    if(o.material.customProgramCacheKey()!=='MP4-21 track reflection')return;
    visible.push([o.material.name,o.geometry.attributes.normal.array.BYTES_PER_ELEMENT])
 });
 inspection.toggle();options.watch=true;options.view=0;startProLap();
 const samples=[];
 for(let j=0;j<7;j++){
   for(let i=0;i<105;i++)dynamics.step(1/120,held);
   clock+=105/120;paint(1/30);samples.push(moving.lens.position.toArray())
 }
 window.vdTool={changed,contrast:contrast/changed,noise,total:a.length/4,stand:stand.map.width,live:moving.map.width,
    onGrid:hdrCube===stand.map.texture,moving:roadLight.value===moving.map.texture,visible,samples};
}
withGame({hash:'#mp421',width:1440,height:810,modify:s=>{
 s=edit(s,'return {capture,bind,studio,trim};','window.chromeTest={stand,moving,roadLight};return {capture,bind,studio,trim};');
 return edit(s,'tick(0);','('+inspect.toString()+')()')
}},async p=>{
 await p.waitForFunction(()=>!!window.vdTool);
 const r=await p.evaluate(()=>window.vdTool);
 console.log(r);
 assert(r.onGrid&&r.moving&&r.stand===512&&r.live===128);
 assert(r.changed/r.total>.03&&r.changed>r.noise*8&&r.contrast>20);
 for(const key of ['Body_L','Body_R','Nose','Deck_L','Deck_R','Silver','Markings'])
   assert(r.visible.some(([name,size])=>name==='03 · '+key&&size===2),key);
 assert(r.samples.at(-1)[2]<r.samples[0][2]-60);
}).catch(e=>{console.error(e);process.exitCode=1});
