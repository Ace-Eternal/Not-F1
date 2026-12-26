/* Trackside stills from the game scene. Follow the car at a fixed relative
   angle and integrate short exposures in linear light. Each subframe advances
   the chassis, tyre rotation, driver controls, shadows and road reflections. */
'use strict';
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const path=require('node:path'),fs=require('node:fs');
function plan(){
 options.watch=true;options.hud=false;options.view=0;startProLap();clock=0;
 const keys=new Set();
 const v=(x,y,z)=>new THREE.Vector3(x,y,z);
 const world=(x,y,z)=>v(x,y,z).applyQuaternion(car.root.quaternion).add(car.root.position);
 window.vdTool=({sec,eye,target,span,steps,shutter})=>{
  while(clock+1/240<sec){
   dynamics.step(1/120,keys);
   clock+=1/120;car.update(1/120,state,clock)
  }
  window.vdEye=()=>{
   camera.position.copy(world(...eye));
   camera.up.set(0,1,0);const point=world(...target);
   camera.lookAt(point);
   camera.fov=360/Math.PI*Math.atan(.5*span/camera.aspect/camera.position.distanceTo(point));
   camera.updateProjectionMatrix();camera.updateMatrixWorld()
  };
  const n=steps,dt=shutter/n;
  const out=document.createElement('canvas');out.width=canvas.width;out.height=canvas.height;
  const pen=out.getContext('2d',{alpha:false,willReadFrequently:true});
  const pixels=new Float32Array(canvas.width*canvas.height*4);
  const lin=Array.from({length:256},(_,k)=>Math.pow(k/255,2.2)/n);
  for(let i=0;i<n;i++){
    dynamics.step(dt,keys);clock+=dt;
    snap=i===0;paint(dt);
    pen.drawImage(canvas,0,0);
    const rgb=pen.getImageData(0,0,out.width,out.height);
    for(let j=0;j<pixels.length;j++){
      pixels[j]+=lin[rgb.data[j]];
      if(i===n-1)rgb.data[j]=Math.pow(pixels[j],1/2.2)*255
    }
    if(i===n-1)pen.putImageData(rgb,0,0)
  }
  return {photo:out.toDataURL('image/jpeg',.982).split(',')[1],kmh:Math.round(state.speed*3.6),gear:state.gear,s:Math.round(state.s),d:state.d.toFixed(1)}
 }
}
const close={eye:[-7.9,1.39,-8.95],target:[0,.436,-.78],span:6.55};
const side={eye:[-11,1.27,-3.78],target:[0,.41,-.613],span:6.95};
const aft={eye:[6.5,1.52,6.84],target:[0,.45,-.09],span:6.69};
const right={eye:[10.35,1.34,-5.06],target:[0,.429,-.529],span:6.85};
const shots=[
{...close,sec:10.2,name:'pass',span:6.33,steps:40,shutter:.0048},
{...side,sec:12,name:'water',span:6.81,steps:40,shutter:.0055},
{...side,sec:19.2,name:'profile-speed',span:6.66,steps:42,shutter:.0061},
{...close,sec:31.8,name:'bend',span:6.21,steps:36,shutter:.0095},
{...side,sec:33.6,name:'low',span:6.72,steps:40,shutter:.011},
{...aft,sec:35.4,name:'away',steps:35,shutter:.009},
{...right,sec:44.4,name:'right-speed',steps:36,shutter:.006},
{...aft,sec:49.8,name:'exit',span:6.33,steps:36,shutter:.0058},
{...close,sec:53.4,name:'green',span:6.4,steps:42,shutter:.0056}
];
const output=path.resolve(__dirname,'../previews');
fs.mkdirSync(output,{recursive:true});
withGame({width:2560,height:1440,hash:'#mp421',modify:s=>{
 s=edit(s,'const parked=options.inspect||!state.started;', 'const parked=true;');
 s=edit(s,'else placeCamera(state,options.view,dt,snap);','else window.vdEye();');
 return edit(s,'tick(0);','('+plan.toString()+')();')
}},async p=>{
 for(const item of shots){
   const data=await p.evaluate(arg=>vdTool(arg),{...item,span:item.span*.863});
   const image=data.photo;delete data.photo;
   fs.writeFileSync(path.join(output,item.name+'.jpg'),Buffer.from(image,'base64'));
   console.log(item.name,item.sec,JSON.stringify(data))
 }
}).catch(e=>{console.error(e);process.exitCode=1})
