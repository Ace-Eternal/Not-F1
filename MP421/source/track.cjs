// Use the exact game lighting, surfaces and driver pose. Only the lens is
// detached. The same relative camera lets us compare chrome across the lap.
'use strict';
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const path=require('node:path'),fs=require('node:fs');
function director(){
  options.hud=options.sound=options.music=false;
  let lap=false;
  window.vdTool=({stop,station,eye,aim,width})=>{
    if(stop&&!state.pit.practice)dynamics.pitRequest();
    if(!stop&&!lap){options.watch=true;startProLap();lap=true}
    const keys=new Set(['KeyW']);
    for(let i=0;i<9200;i++){
      if(stop?state.pit.service>=stop:(state.timing&&state.s>=station))break;
      dynamics.step(1/120,keys);clock+=1/120
    }
    if(state.impact||state.surface!=='road'||stop&&!state.pit.service)throw Error('Unexpected state');
    window.lensOverride=()=>{
      const place=q=>new THREE.Vector3(...q).applyQuaternion(car.root.quaternion).add(car.root.position);
      camera.position.copy(place(eye));camera.up.set(0,1,0).applyQuaternion(car.root.quaternion);
      const focus=place(aim);camera.lookAt(focus);
      camera.fov=360/Math.PI*Math.atan(.5*width/camera.aspect/camera.position.distanceTo(focus));
      camera.updateProjectionMatrix();camera.updateMatrixWorld();
    };
    snap=true;paint(1/120);paint(0);
    return {image:canvas.toDataURL('image/jpeg',.98).split(',')[1],at:state.s,speed:state.speed*3.6}
  }
}
const low={eye:[-5.25,1.43,-6.42],aim:[.02,.406,-.712],width:5.13};
const right={eye:[6.35,1.72,-5.48],aim:[0,.416,-.642],width:5.43};
const list=[
 {stop:1.32,eye:[-4.91,2.34,-5.9],aim:[0,.591,-.456],width:8.42,name:'service'},
 {stop:2.12,eye:[-3.22,1.43,-5.82],aim:[0,.64,-.91],width:6.95,name:'crew'},
 {station:4,...low,name:'straight'},
 {station:468,...low,name:'oak'},
 {station:1018,...low,name:'sun'},
 {station:1202,...right,name:'hill'},
 {station:1310,...low,name:'canopy'},
 {station:1410,...low,name:'bridge'},
 {station:1827,...right,name:'cloud'},
];
const dest=process.argv[2]||path.resolve(__dirname,'../previews');
fs.mkdirSync(dest,{recursive:true});
withGame({hash:'#mp421',width:2400,height:1350,modify:src=>{
 src=edit(src,'else placeCamera(state,options.view,dt,snap);','else window.lensOverride();');
 src=edit(src,'const parked=options.inspect||!state.started;','const parked=true;');
 src=edit(src,'setDetail(level);','setDetail(2);');
 return edit(src,'tick(0);','('+director.toString()+')()')
}},async p=>{
 await p.waitForFunction(()=>typeof window.vdTool==='function');
 for(const item of list){
    const {image,at,speed}=await p.evaluate(o=>vdTool(o),item);
    fs.writeFileSync(path.join(dest,item.name+'.jpg'),Buffer.from(image,'base64'));
    console.log(item.name,Math.round(at),Math.round(speed))
 }
}).catch(e=>{console.error(e);process.exitCode=1})
