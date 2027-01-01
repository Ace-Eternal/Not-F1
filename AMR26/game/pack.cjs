// 2026-12-26 · Codex。沿用 R26 的多档索引，完整保留 AMR26 的节点、双 UV 和形变。
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const zlib=require('node:zlib')
const base=path.resolve(__dirname,'..')
const modules={paths:[path.join(base,'../Hall/src')]}
const sharp=require(require.resolve('sharp',modules))
const {MeshoptSimplifier}=require(require.resolve('meshoptimizer',modules))
const bytes=fs.readFileSync(path.join(base,'AMR26.glb'))
assert.equal(bytes.toString('ascii',0,4),'glTF')
const head=bytes.readUInt32LE(12)
const gltf=JSON.parse(bytes.toString('utf8',20,20+head))
const binary=bytes.subarray(28+head)
function slice(d){
  return binary.subarray(d.byteOffset||0,(d.byteOffset||0)+d.byteLength)
}
const types={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}
function stream(index){
  const a=gltf.accessors[index],view=gltf.bufferViews[a.bufferView]
  assert(!view.byteStride&&!a.sparse)
  const Type=types[a.componentType]
  return new Type(binary.buffer,binary.byteOffset+(view.byteOffset||0)+(a.byteOffset||0),a.count*({VEC3:3,SCALAR:1,VEC2:2}[a.type]))
}
async function build(){
  await MeshoptSimplifier.ready
  const buffers=gltf.bufferViews.map(slice)
  const triangles=[0,0,0]
  for(const mesh of gltf.meshes){
    // 双镜和多材质按键是 GLTFLoader 拆分的子网格，近景和远景共享原始拓扑。
    if(mesh.primitives.length>1){
      const total=mesh.primitives.reduce((sum,p)=>sum+gltf.accessors[p.indices].count/3,0)
      for(let l=0;l<3;l++)triangles[l]+=total
      continue
    }
    const p=mesh.primitives[0],indices=stream(p.indices)
    const {POSITION,NORMAL,TEXCOORD_0}=p.attributes
    const material=gltf.materials[p.material]
    const fixed=!!p.targets||material.alphaMode==='BLEND'||indices.length<390||/mirror_|LCD_|LED_|FLAG_/.test(material.name)
    const positions=stream(POSITION),normals=stream(NORMAL),n=positions.length/3
    const uv=TEXCOORD_0===undefined?null:stream(TEXCOORD_0)
    const attributes=new Float32Array(5*n)
    for(let i=0;i<n;i++){
      attributes.set(normals.subarray(i*3,i*3+3),5*i)
      if(uv)attributes.set(uv.subarray(i*2,i*2+2),5*i+3)
    }
    const levels=[]
    for(const [ratio,error] of [[.1,.0045],[.38,.00115]]){
      let id=p.indices
      const cockpit=mesh.name.startsWith('steering_wheel')
      if(!fixed&&!(cockpit&&ratio>.2)){
        const [simple]=MeshoptSimplifier.simplifyWithAttributes(Uint32Array.from(indices),positions,3,
          attributes,5,[.002,.002,.002,.0002,.0002],null,
          3*Math.max(36,Math.round(indices.length*ratio/3)),error,['ErrorAbsolute','Prune'])
        if(simple.length<indices.length&&simple.length>=3){
          const data=Buffer.from(indices.constructor.from(simple).buffer)
          const vi=gltf.bufferViews.length
          buffers.push(data)
          gltf.bufferViews.push({buffer:0,byteLength:data.length,target:34963})
          id=gltf.accessors.length
          gltf.accessors.push({bufferView:vi,componentType:gltf.accessors[p.indices].componentType,count:simple.length,type:'SCALAR'})
        }
      }
      levels.push(id)
    }
    levels.push(p.indices)
    levels.forEach((index,i)=>triangles[i]+=gltf.accessors[index].count/3)
    mesh.extras={...mesh.extras,amrLevels:levels}
  }
  // 清漆通道、色板、贴花和微法线保持无损。胎壁法线降采样，保留原 4K 胎标。
  for(const [i,image] of gltf.images.entries()){
    const index=image.bufferView
    const data=buffers[index]
    const tex=sharp(data)
    const lossless=/Lacquer|Silverstone|Mica|Shanghai|Fernando|decals|Twill|Resin/.test(image.name)
    if(data.length<60000)continue
    if(image.name==='Normal.dds')tex.resize(2048,2048)
    const encoded=await tex.webp({quality:/[Nn]orm|steering|_n$|_NM/.test(image.name)?95:90,lossless,alphaQuality:100,effort:4}).toBuffer()
    if(encoded.length>=data.length)continue
    buffers[index]=encoded
    image.mimeType='image/webp'
    for(const texture of gltf.textures)if(texture.source===i){
      texture.extensions={...texture.extensions,EXT_texture_webp:{source:i}}
      delete texture.source
    }
  }
  for(const list of ['extensionsUsed','extensionsRequired']){
    gltf[list]=[...new Set([...(gltf[list]||[]),'EXT_texture_webp'])]
  }
  const blocks=[]
  let size=0
  for(const [i,data] of buffers.entries()){
    const pad=(4-data.length%4)%4
    Object.assign(gltf.bufferViews[i],{byteOffset:size,byteLength:data.length})
    blocks.push(data,Buffer.alloc(pad))
    size+=data.length+pad
  }
  gltf.buffers[0].byteLength=size
  gltf.asset.extras={...gltf.asset.extras,triangles}
  const json=Buffer.from(JSON.stringify(gltf))
  const count=(json.length+3)&~3
  const header=Buffer.alloc(20),tail=Buffer.alloc(8)
  header.write('glTF')
  header.writeUInt32LE(2,4)
  header.writeUInt32LE(28+count+size,8)
  header.writeUInt32LE(count,12)
  header.write('JSON',16)
  tail.writeUInt32LE(size,0)
  tail.write('BIN',4)
  const raw=Buffer.concat([header,json,Buffer.alloc(count-json.length,32),tail,...blocks])
  const packed=zlib.gzipSync(raw,{level:6})
  const output='// Dave Love (Tyler_Dave), CC BY 4.0 · AMR26 #14 · Vale Dourado · Garage/CREDITS.md\nwindow.__vdCarData("aston_martin_amr26_14","'+packed.toString('base64')+'");\n'
  assert(triangles[0]<triangles[1]&&triangles[1]<triangles[2]&&triangles[2]===438500)
  assert(raw.equals(zlib.gunzipSync(packed)))
  const name=path.join(base,'work/aston_martin_amr26_14.js')
  fs.writeFileSync(name,output)
  console.log({nodes:gltf.nodes.length,meshes:gltf.meshes.length,materials:gltf.materials.length,maps:gltf.images.length,triangles,raw:raw.length,gzip:packed.length,file:Buffer.byteLength(output)})
}
build().catch(e=>{console.error(e);process.exitCode=1})
