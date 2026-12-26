/* Extract the reproducible neutral pose directly from the offline Three.js
   scene, including UV transforms, material maps and baked vertex visibility. */
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const fs=require('node:fs'),path=require('node:path');
const exporter=require('esbuild').buildSync({
  entryPoints:[require.resolve('three/examples/jsm/exporters/GLTFExporter.js')],
  bundle:true,format:'iife',globalName:'Exporter',platform:'browser',write:false
}).outputFiles[0].text;
function prepare(){
  alignCar(0);
  car.root.position.set(0,0,0);car.root.rotation.set(0,0,0);
  car.update(.016,state,1);
  car.root.updateMatrixWorld(true);
  car.root.traverse(obj=>{
    if(!obj.isMesh)return;
    const m=obj.material;
    if(m.transparent&&m.isMeshBasicMaterial)obj.visible=false;
    if(m.transparent&&m.isMeshPhysicalMaterial){
      m.opacity=.23;m.name='Canopy / smoked laminate';m.metalness=.06
    }
    if(m.isMeshBasicMaterial&&m.map?.image?.width===768)obj.name='Telemetry LCD';
    if(!m.name)m.name=obj.name||obj.parent.name;
    if(m.normalMap&&obj.geometry.index){
      // Retain the tangent frame on the woven panels and gloves, even
      // at polar UVs where a triangle has no usable longitudinal span.
      const g=obj.geometry;
      g.computeTangents();
      const tangents=g.getAttribute('tangent'),normals=g.getAttribute('normal');
      const n=new THREE.Vector3(),v=new THREE.Vector3();
      for(let k=0;k<tangents.count;k++){
        n.fromBufferAttribute(normals,k);v.fromBufferAttribute(tangents,k);
        v.addScaledVector(n,-n.dot(v));
        if(!(v.lengthSq()>.000001)){
          if(Math.abs(n.y)<.85)v.set(0,1,0);else v.set(1,0,0);
          v.addScaledVector(n,-n.dot(v))
        }
        v.normalize();
        tangents.setXYZW(k,v.x,v.y,v.z,tangents.getW(k)<0?-1:1)
      }
    }
    // Shared screen captures are render targets. Use the physical recess
    // in the portable model, never an invalid or stale GPU attachment.
    if(m.map?.isRenderTargetTexture)m.map=null
  });
  window.vdTool=car.root
}
withGame({width:1080,height:720,hash:'#x01',modify:s=>edit(s,'tick(0);','('+prepare.toString()+')()')},async p=>{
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
 fs.writeFileSync(path.join(__dirname,'../UNO-X01.glb'),glb);
}).catch(e=>{console.error(e);process.exitCode=1});
