// Use the same 19 camera poses as the inspection buttons. Take every image
// after the last temporal studio sample. No materials or meshes are replaced.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const base=path.resolve(process.env.VD_ROOT||path.join(__dirname,'../..'));
const {edit,withGame}=require(path.join(base,'Circuit/source/browser.cjs'));
const out=path.resolve(process.env.VD_SHOTS||path.join(base,'RB14/previews/game'));
const poses={hero:0,left:1,quarter:2,front:3,rim:4,inlet:5,driver:6,dashboard:7,rear:8,flank:9,
 top:10,wing:11,tail:12,helmet:13,exhaust:14,tyre:15,brake:16,rearTyre:17,right:18};
function observer(){
 window.vdTool={
   frame:()=>frame,
   id:()=>car.key,
   show(i){
     if(!options.inspect)inspection.toggle();
     if(!options.inspect)throw Error('No studio');
     options.studio=true;
     inspection.rb14View(i);dirty=snap=true;
     return frame
   },
   model(){
     const gl=renderer.getContext();
     const rig=car.rig;
     return {key:car.key,source:rb14Assets.get(car.key).source,levels:car.counts,gl:gl.getError(),
       flap:rig.RearFlap.rotation.x,steer:rig.Rack.rotation.z,frame,service:car.servicing,mirror:!!car.mirrors,
       frontFlap:Object.keys(rig).some(n=>n.startsWith('FrontFlap'))}
   },
   common(){
     const a=rb14Assets.get('rb14'),b=rb14Assets.get('rb14d');
     const positions=new Set(a.parts.map(p=>p.lod[2].attributes.position));
     const materials=new Set(a.parts.map(p=>p.mat));
     const cargo=new Set(a.parts.map(p=>p.mat.map).filter(Boolean));
     const maps=new Set(b.parts.map(p=>p.mat.map).filter(Boolean));
     return {batches:b.parts.filter(p=>positions.has(p.lod[2].attributes.position)).length,
      sharedMaps:[...maps].filter(t=>cargo.has(t)).length,
      sharedMaterials:b.parts.filter(p=>materials.has(p.mat)).length,
      uniqueBody:b.parts.filter(p=>p.mat.name.startsWith('Disruptobull')&&p.mat.map&&!cargo.has(p.mat.map)).length}
   }
 }
}
async function main(){
 fs.mkdirSync(out,{recursive:true});
 const shots=(process.env.VD_POSES||'hero,left,right,quarter,front,rear,top,driver,helmet,dashboard,wing,tail,tyre,brake,inlet').split(',');
 const report=[];
 const first=process.env.VD_CAR||'rb14';
 await withGame({width:Number(process.env.VD_WIDTH||1920),height:Number(process.env.VD_HEIGHT||1080),
  hash:'#'+first+'-studio',init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
  modify:s=>edit(s,'tick(0);','('+observer.toString()+')();tick(0);')},async p=>{
   await p.waitForFunction(()=>window.vdTool&&vdTool.frame()>5);
   await p.keyboard.press('h');
   const settle=async i=>{
     const n=await p.evaluate(i=>vdTool.show(i),i);
     await p.waitForFunction(n=>vdTool.frame()>n+15,n,{timeout:30000})
   };
   for(const id of process.env.VD_CAR?[first]:['rb14','rb14d']){
     if(id!==first){
       await p.keyboard.press('v');
       await p.waitForFunction(id=>vdTool.id()===id,id,{timeout:40000})
     }
     const screenshot=n=>p.screenshot({path:path.join(out,id+'-'+n+'.jpg'),quality:97});
     for(const name of shots){
       assert(Object.hasOwn(poses,name));
       await settle(poses[name]);
       const state=await p.evaluate(()=>vdTool.model());
       assert(state.key===id&&state.gl===0&&!state.frontFlap&&state.mirror);
       assert.equal(state.service,name==='brake');
       report.push({name,...state});await screenshot(name);
       if(name==='tail'){
          await p.keyboard.down('Shift');
          await p.waitForFunction(()=>vdTool.model().flap>.624);
          await settle(poses.tail);await screenshot('drs');
          await p.keyboard.up('Shift');
          await p.waitForFunction(()=>vdTool.model().flap<.001)
       }
     }
     console.log(id,shots.length,'studio views')
   }
   if(!process.env.VD_CAR){
      const common=await p.evaluate(()=>vdTool.common());console.log(common);
      assert(common.batches>10&&common.sharedMaps>0&&common.sharedMaterials===0&&common.uniqueBody>0)
   }
 })
 if(process.env.VD_REPORT)fs.writeFileSync(process.env.VD_REPORT,JSON.stringify(report,null,2)+'\n')
}
main().catch(e=>{console.error(e);process.exitCode=1})
