// Load the actual hierarchy in glTF space, without allocating image resources in Node.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import list from './collection.json' with { type:'json' }
export {list}
export const root=fileURLToPath(new URL('../../',import.meta.url))
export function loadGLB(file){
 const data=fs.readFileSync(root+file),end=20+data.readUInt32LE(12)
 const meta=JSON.parse(data.subarray(20,end)),buf=data.subarray(end+8)
 function img(i){
   const v=meta.bufferViews[meta.images[i].bufferView]
   return buf.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength)
 }
 return {meta,buf,img}
}
export async function read(car){
 const {meta,buf,img}=loadGLB(car.file), gltf=structuredClone(meta)
 const {materials}=gltf
 gltf.materials=materials.map((_,i)=>({name:'m'+i}))
 delete gltf.images;delete gltf.textures
 const l=new GLTFLoader()
 const str=JSON.stringify(gltf),size=(str.length*4+3)
 const head=Buffer.from(str),n=(head.length+3)&~3
 const data=Buffer.alloc(28+n+buf.length,32)
 for(const [k,v] of [[0,0x46546c67],[4,2],[8,data.length],[12,n],[16,0x4e4f534a],[20+n,buf.length],[24+n,0x004e4942]]) data.writeUInt32LE(v,k)
 head.copy(data,20);buf.copy(data,28+n)
 const {scene}=await l.parseAsync(data.buffer,'')
 scene.rotation.y=car.file.startsWith('Garage/')?0:Math.PI
 scene.scale.setScalar(car.scale||1)
 scene.updateMatrixWorld(true)
 const box=new T.Box3(),parts=[]
 scene.traverse(o=>{
   if(!o.isMesh)return
   const mat=Number(o.material.name.slice(1)),name=materials[mat].name||''
   if(/blur/i.test(name))return
   for(let a=o;a;a=a.parent)if(['Pilot','Gloves'].includes(a.userData.name))return
   const geom=o.geometry.clone().applyMatrix4(o.matrixWorld)
   if(o.matrixWorld.determinant()<0){
     if(!geom.index)geom.setIndex(Array.from({length:geom.attributes.position.count},(_,i)=>i))
     const idx=geom.index.array;for(let i=0;i<idx.length;i+=3)[idx[i],idx[i+1]]=[idx[i+1],idx[i]]
   }
   geom.computeBoundingBox()
   box.union(geom.boundingBox);parts.push({mat,name,geom})
 })
 const shift=box.getCenter(new T.Vector3()).negate();shift.y=-box.min.y
 for(const p of parts)p.geom.translate(...shift)
 return {parts,shift,span:box.getSize(new T.Vector3()),meta,img}
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
 const report=process.argv[2]?JSON.parse(fs.readFileSync(root+'Hall/checks/geometry.json')):{}
 for(const car of list){
    if(process.argv[2]&&!process.argv.slice(2).includes(car.key))continue
    let {parts,shift,span}=await read(car)
    const format=v=>v.toArray().map(n=>+n.toFixed(5))
    report[car.key]={shift:format(shift),span:format(span),triangles:parts.reduce((a,p)=>a+(p.geom.index?.count||p.geom.attributes.position.count)/3,0)}
    console.log(car.key,report[car.key])
 }
 fs.writeFileSync(root+'Hall/checks/geometry.json',JSON.stringify(report,null,2))
}
