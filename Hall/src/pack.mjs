// Browser payloads: flatten the neutral assembly, retain the PBR channels, add near-field AO.
// Decimation is limited to the distant cars. The current car keeps its entire triangle set.
import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import sharp from 'sharp'
import {MeshoptSimplifier as ms, MeshoptEncoder as me} from 'meshoptimizer'
import {list,root,read} from './geo.mjs'
import * as T from 'three'
await Promise.all([ms.ready,me.ready])
const work=process.env.HALL_WORK||root+'Hall/work'
const assets=root+'Hall/assets/'
sharp.cache(false)
const normalize=v=>Math.max(0,Math.min(255,Math.round(v*255)))
function glbBuilder(name,meta){
 const data=[], json={
 asset:{...meta.asset,version:'2.0',generator:'1996 Uno / Gallery · static exhibition'},scene:0,scenes:[{nodes:[0]}],
 nodes:[{mesh:0,name}],meshes:[{primitives:[]}],materials:[],textures:[],images:[],samplers:meta.samplers,
 buffers:[{}],bufferViews:[],accessors:[],extensionsUsed:(meta.extensionsUsed||[]).filter(k=>k!=='EXT_materials_bump')
 }
 let bytes=0
 const push=(array,stride)=>{
  const payload=Buffer.from(array.buffer,array.byteOffset,array.byteLength)
  const view={buffer:0,byteOffset:bytes,byteLength:payload.length}
  if(stride)view.byteStride=stride
  data.push(payload);bytes+=payload.length
  if(bytes%4){data.push(Buffer.alloc(4-bytes%4));bytes+=4-bytes%4}
  return json.bufferViews.push(view)-1
 }
 const attr=(array,type,componentType=5126,normalized=false,more={})=>{
  let size={VEC3:3,VEC4:4,VEC2:2,SCALAR:1}[type]
  const a={bufferView:push(array),componentType,count:array.length/size,type,...more}
  if(normalized)a.normalized=true
  return json.accessors.push(a)-1
 }
 function finish(){
  json.buffers[0].byteLength=bytes
  const body=Buffer.from(JSON.stringify(json)),n=(body.length+3)&~3
  const head=Buffer.alloc(n+28,32)
  for(const [k,v] of [[0,0x46546c67],[4,2],[8,head.length+bytes],[12,n],[16,0x4e4f534a],[20+n,bytes],[24+n,0x004e4942]])head.writeUInt32LE(v,k)
  body.copy(head,20)
  return Buffer.concat([head,...data])
 }
 return {json,push,attr,finish}
}
const ordered=(a,order,n,size)=>{
 const result=new a.constructor(n*size)
 for(let i=0;i<order.length;i++)if(order[i]<n)for(let k=0;k<size;k++)result[order[i]*size+k]=a[i*size+k]
 return result
}
function batch(entries,far,total,mat,ao){
 const vn=entries.reduce((n,o)=>n+o.geom.attributes.position.count,0)
 const ni=entries.reduce((n,o)=>n+(o.geom.index||o.geom.attributes.position).count,0)
 let idx=new Uint32Array(ni),pos=new Float32Array(vn*3),norm=new Float32Array(vn*3),color=new Uint8Array(vn*4)
 const uv=[]
 for(let k=0;k<3;k++)if(entries.some(o=>o.geom.attributes[k?'uv'+k:'uv']))uv[k]=new Float32Array(vn*2)
 let v=0,f=0
 for(const o of entries){
   const g=o.geom
   if(!g.attributes.normal)g.computeVertexNormals()
   const {position:p,normal:n,color:c}=g.attributes
   const src=g.index?.array
   if(src)for(let k=0;k<src.length;k++)idx[f++]=src[k]+v
   else for(let k=0;k<p.count;k++)idx[f++]=k+v
   for(let i=0;i<p.count;i++){
     pos[3*v]=p.getX(i);pos[3*v+1]=p.getY(i);pos[3*v+2]=p.getZ(i)
     norm[3*v]=n.getX(i);norm[3*v+1]=n.getY(i);norm[3*v+2]=n.getZ(i)
     const light=.29+.71*(ao[o.start+i]/255)
     color[4*v]=normalize((c?c.getX(i):1)*light)
     color[4*v+1]=normalize((c?c.getY(i):1)*light)
     color[4*v+2]=normalize((c?c.getZ(i):1)*light)
     color[4*v+3]=c?.itemSize===4?normalize(c.getW(i)):255
     for(let u=0;u<uv.length;u++){
       let tex=g.attributes[u?'uv'+u:'uv'];if(!tex)continue
       uv[u][2*v]=tex.getX(i);uv[u][2*v+1]=tex.getY(i)
     }
     v++
   }
 }
 if(far&&ni>300){
   const fraction=Math.max(.035,Math.min(.84,(total>440000?88500:64400)/total))
   const want=Math.min(ni,3*Math.max(42,Math.round(ni/3*fraction)))
   const protect=mat.alphaMode==='BLEND'||/decal|markings|sidewall|number/i.test(mat.name)
   const flags=protect?['Prune']:['Prune','Permissive']
   const [out]=ms.simplifyWithAttributes(idx,pos,3,norm,3,[.012,.012,.012],null,want,.042,flags)
   if(out.length)idx=out
 }
 const [order,count]=me.reorderMesh(idx,true,true)
 const p=ordered(pos,order,count,3),n=ordered(norm,order,count,3),col=ordered(color,order,count,4)
 if(far)for(let i=0;i<p.length;i++)p[i]=Math.round(p[i]*16000)/16000
 for(let i=0;i<n.length;i++)n[i]=Math.round(n[i]*1024)/1024
 const box=new T.Box3().setFromArray(p)
 return {p,n,col,u:uv.map(a=>ordered(a,order,count,2)),ix:count>65535?idx:new Uint16Array(idx),box}
}
async function pack(car,model,far){
 const {parts,meta,img}=model
 const ao=fs.readFileSync(work+'/'+car.key+'/ao')
 let v=0,total=0
 const groups=new Map()
 for(const o of parts){
    o.start=v;v+=o.geom.attributes.position.count;total+=(o.geom.index||o.geom.attributes.position).count/3
    if(!groups.has(o.mat))groups.set(o.mat,[])
    groups.get(o.mat).push(o)
 }
 if(v!==ao.length)throw Error(car.key+' · re-bake visibility before packing')
 const {json,push,attr,finish}=glbBuilder(car.key,meta)
 const textures=new Map(),images=new Map()
 let pixels=0,tri=0
 async function processTexture(ref,name,slot){
    if(!ref)return
    const i=ref.index
    if(!textures.has(i)){
       const spec={...meta.textures[i]},src=spec.source
       if(!images.has(src)){
         const primary=slot==='baseColorTexture'
         const brand=/disruptobull|racing blue|race transfers|body|wccar|nose|marking|decal|sidewall|tyre|stick|number|paint|silver|deck|monocoque|flank|carbon1|ink|letter|liver|detail|rubber/i.test(name)
         const size=far?(primary?(brand?640:320):128):(primary?(brand?3072:2048):1024)
         const input=img(src)
         const out=await sharp(input,{limitInputPixels:false}).resize({width:size,height:size,fit:'inside',withoutEnlargement:true}).webp({quality:far?86:96,effort:2,smartSubsample:true,alphaQuality:100}).toBuffer({resolveWithObject:true})
         const info=out.info
         pixels+=info.width*info.height
         images.set(src,json.images.push({bufferView:push(out.data),mimeType:'image/webp',name:meta.images[src].name||'Paint'})-1)
       }
       spec.source=images.get(src)
       textures.set(i,json.textures.push(spec)-1)
    }
    ref.index=textures.get(i)
 }
 for(const [mid,entries] of groups){
   const mat=structuredClone(meta.materials[mid])
   if(mat.extensions){
     // Convert emissive lamps but avoid transmission buffers on integrated GPUs.
     delete mat.extensions.EXT_materials_bump
     if(mat.extensions.KHR_materials_transmission){
         delete mat.extensions.KHR_materials_transmission
         mat.pbrMetallicRoughness.baseColorFactor=[.67,.75,.84,.32];mat.alphaMode='BLEND'
     }
     if(far)delete mat.extensions
   }
   if(far){
     delete mat.normalTexture;delete mat.occlusionTexture
   }
   for(const section of [mat,mat.pbrMetallicRoughness,...Object.values(mat.extensions||{})]){
     for(const [slot,value] of Object.entries(section||{}))if(slot.endsWith('Texture'))await processTexture(value,mat.name,slot)
   }
   const {p,n,col,u,ix,box}=batch(entries,far,total,mat,ao)
   tri+=ix.length/3
   const attrs={POSITION:attr(p,'VEC3',5126,false,{min:box.min.toArray(),max:box.max.toArray()}),NORMAL:attr(n,'VEC3'),COLOR_0:attr(col,'VEC4',5121,true)}
   u.forEach((a,k)=>{attrs['TEXCOORD_'+k]=attr(a,'VEC2')})
   json.meshes[0].primitives.push({attributes:attrs,indices:attr(ix,'SCALAR',ix.BYTES_PER_ELEMENT===2?5123:5125),material:json.materials.push(mat)-1})
 }
 const buf=finish(),name=car.key+(far?'-hall':'-detail')
 const zipped=gzipSync(buf,{level:4})
 fs.writeFileSync(assets+name+'.part','window.__vdExhibit("'+name+'","'+zipped.toString('base64')+'");')
 fs.renameSync(assets+name+'.part',assets+name+'.js')
 console.log(name,tri,groups.size,(pixels/1e6).toFixed(1)+'Mpx',(zipped.length/1048576).toFixed(2)+'MB')
 return {triangles:tri,pixels,bytes:zipped.length}
}
const result=process.argv[2]&&fs.existsSync(root+'Hall/checks/payloads.json')?JSON.parse(fs.readFileSync(root+'Hall/checks/payloads.json')):{}
for(const c of list){
 if(process.argv[2]&&!process.argv.slice(2).includes(c.key))continue
 const model=await read(c)
 result[c.key]={hall:await pack(c,model,true),detail:await pack(c,model,false)}
}
fs.writeFileSync(root+'Hall/checks/payloads.json',JSON.stringify(result,null,2))
