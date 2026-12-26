/* Bake the actual stationary in-game geometry. The road, transparent
   windshield and spare wheels never enter the vehicle BVH. */
const {withGame,edit}=require('../../Circuit/source/browser.cjs');
const fs=require('node:fs'),path=require('node:path');
const dir=process.argv[2];
if(!dir)throw Error('Supply a temporary directory');
function dump(){
 alignCar(0);
 car.root.updateMatrixWorld(true);
 const V=THREE.Vector3,inv=new THREE.Matrix4().copy(car.root.matrixWorld).invert();
 const batches=[];
 let first=0;
 const out=new V();
 car.root.traverseVisible(obj=>{
   if(!obj.isMesh||obj.material.transparent||obj.material.alphaTest||obj.material.isMeshBasicMaterial)return;
   const geom=obj.geometry,pos=geom.getAttribute('position'),norm=geom.getAttribute('normal');
   const mat=new THREE.Matrix4().multiplyMatrices(inv,obj.matrixWorld);
   const nmat=new THREE.Matrix3().getNormalMatrix(mat);
   const data=new Float32Array(pos.count*6);
   for(let i=0;i<pos.count;i++){
     out.fromBufferAttribute(pos,i).applyMatrix4(mat).toArray(data,6*i);
     out.fromBufferAttribute(norm,i).applyNormalMatrix(nmat).toArray(data,6*i+3)
   }
   const faces=geom.index?Uint32Array.from(geom.index.array,v=>v+first):Uint32Array.from({length:pos.count},(_,i)=>i+first);
   first+=pos.count;
   batches.push({data,faces,name:obj.name,frame:obj.parent.name})
 });
 function encode(a){
   const bytes=new Uint8Array(a.buffer);
   let s='';for(let i=0;i<bytes.length;i+=32768)s+=String.fromCharCode(...bytes.subarray(i,i+32768));
   return btoa(s)
 }
 window.vdTool={
   manifest:batches.map(({name,frame,data})=>[frame,name,data.length/6]),
   segment(i){return [encode(batches[i].data),encode(batches[i].faces)]}
 }
}
withGame({width:800,height:520,hash:'#x01',modify:s=>edit(s,'tick(0);','('+dump.toString()+')()')},async p=>{
 await p.waitForFunction(()=>!!window.vdTool);
 const meta=await p.evaluate(()=>vdTool.manifest);
 fs.mkdirSync(dir,{recursive:true});
 fs.writeFileSync(path.join(dir,'meta.json'),JSON.stringify(meta));
 const files=['vertices','faces'].map(n=>fs.openSync(path.join(dir,n),'w'));
 for(let i=0;i<meta.length;i++){
   const parts=await p.evaluate(i=>vdTool.segment(i),i);
   parts.forEach((s,j)=>fs.writeFileSync(files[j],Buffer.from(s,'base64')))
 }
 files.forEach(f=>fs.closeSync(f));console.log('Captured',meta.length,'parts')
}).catch(e=>{console.error(e);process.exitCode=1});
