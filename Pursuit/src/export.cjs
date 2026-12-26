/* Extract the reproducible neutral pose directly from the offline Three.js
   scene, including UV transforms, material maps and baked vertex visibility. */
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const fs=require('node:fs'),path=require('node:path');
const exporter=require('esbuild').buildSync({
  entryPoints:[require.resolve('three/examples/jsm/exporters/GLTFExporter.js')],
  bundle:true,format:'iife',globalName:'Exporter',platform:'browser',write:false
}).outputFiles[0].text;

const key=process.argv[2]
function prepare(){
 alignCar(0);
 car.root.position.set(0,0,0);car.root.rotation.set(0,0,0);car.update(.002,state,0);
 car.body.rotation.set(0,0,0);car.body.position.y=0;
 car.root.name='Hero';
 car.root.updateMatrixWorld(true);
 car.root.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of [].concat(o.material)){
    if(m.map?.isRenderTargetTexture)m.map=null;
    if(m.transparent&&m.isMeshPhysicalMaterial&&m.opacity<.7)m.name='Window glass';
    if(m.transparent&&m.opacity<.075)o.visible=false;
    if(!m.name)m.name=(m.type+' '+m.color?.getHexString());
  }
 })
 window.vdTool=car.root
}
withGame({width:1080,height:720,hash:'#'+key,modify:s=>edit(edit(s,'let selection=initialCar>=0?initialCar:3;', 'let selection='+['f97','veloce','serra'].indexOf(key)+';'),'tick(0);','('+prepare.toString()+')()')},async p=>{
 await p.waitForFunction(()=>!!window.vdTool);
 await p.addScriptTag({content:exporter});
 const total=await p.evaluate(async()=>{
   const blob=await new Exporter.GLTFExporter().parseAsync(vdTool,{binary:true,onlyVisible:true,trs:true,maxTextureSize:2048});
   window.binary=new Uint8Array(blob);return binary.length
 });
 const pieces=[];
 for(let i=0;i<total;i+=1024*1024){
   pieces.push(Buffer.from(await p.evaluate(i=>{
     let str='';
     for(let j=i;j<Math.min(binary.length,i+1024*1024);j+=32768)
       str+=String.fromCharCode(...binary.subarray(j,j+32768));
     return btoa(str)
   },i),'base64'))
 }
 const glb=Buffer.concat(pieces);
 if(glb.length!==total||glb.readUInt32LE(8)!==total||glb.readUInt32LE(0)!==0x46546c67)throw Error('Invalid GLB');
 const meta=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)));
 console.log({total,meshes:meta.meshes.length,images:meta.images.length});
 fs.writeFileSync(path.join(__dirname,'../assets/'+key+'.glb'),glb);
}).catch(e=>{console.error(e);process.exitCode=1});
