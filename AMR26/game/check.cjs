// 2026-12-26 · Codex。核对游戏实际数据的材质、双 UV、形变和各档索引。
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const zlib=require('node:zlib')
const base=path.resolve(__dirname,'..'),root=path.dirname(base)
const validator=require(require.resolve('gltf-validator',{paths:[root+'/W17/game']}))
function unpack(buffer){
  assert.equal(buffer.toString('ascii',0,4),'glTF')
  assert.equal(buffer.readUInt32LE(8),buffer.length)
  const n=buffer.readUInt32LE(12)
  const meta=JSON.parse(buffer.toString('utf8',20,20+n))
  const block=i=>{
    const b=meta.bufferViews[i]
    const start=28+n+(b.byteOffset||0)
    return buffer.subarray(start,start+b.byteLength)
  }
  return {meta,block,view:i=>block(meta.accessors[i].bufferView)}
}
async function run(){
  const js=fs.readFileSync(path.join(root,'Garage/data/aston_martin_amr26_14.js'),'utf8')
  const start='window.__vdCarData("aston_martin_amr26_14","'
  assert(js.includes(start))
  const raw=zlib.gunzipSync(Buffer.from(js.slice(js.indexOf(start)+start.length,js.lastIndexOf('"')),'base64'))
  const original=unpack(fs.readFileSync(path.join(base,'AMR26.glb')))
  const {meta,block,view}=unpack(raw)
  for(const k of ['nodes','scenes','materials','samplers'])assert.deepEqual(meta[k],original.meta[k],k)
  for(const [i,a] of original.meta.accessors.entries()){
    assert.deepEqual(meta.accessors[i],a)
    // 稀疏形变可用隐式全零底层，索引与增量分别位于独立缓冲区。
    for(const entry of [a,a.sparse?.indices,a.sparse?.values]){
      if(entry?.bufferView!==undefined)assert(block(entry.bufferView).equals(original.block(entry.bufferView)),'顶点或索引发生变化 '+i)
    }
  }
  for(const [i,t] of meta.textures.entries()){
    assert.equal(t.source??t.extensions.EXT_texture_webp.source,original.meta.textures[i].source)
    assert.equal(t.sampler,original.meta.textures[i].sampler)
  }
  const counts=[0,0,0]
  for(const [i,m] of meta.meshes.entries()){
    assert.deepEqual(m.primitives,original.meta.meshes[i].primitives)
    assert.deepEqual(m.extras?.targetNames,original.meta.meshes[i].extras?.targetNames)
    for(const p of m.primitives){
      const levels=m.extras?.amrLevels||Array(3).fill(p.indices)
      assert.equal(levels[2],p.indices)
      for(const [level,id] of levels.entries()){
        const a=meta.accessors[id],b=view(id)
        const Index=a.componentType===5123?Uint16Array:Uint32Array
        const ix=new Index(b.buffer,b.byteOffset,a.count)
        const limit=meta.accessors[p.attributes.POSITION].count
        assert(ix.length%3===0&&ix.every(v=>v<limit))
        counts[level]+=ix.length/3
      }
    }
  }
  assert.deepEqual(counts,meta.asset.extras.triangles)
  console.log('节点、材质、采样器、纹理关联、顶点、UV、形变、完整三角面索引一致',meta.nodes.length,meta.materials.length,meta.images.length,original.meta.accessors.length,counts)
  const {issues}=await validator.validateBytes(new Uint8Array(raw),{maxIssues:5000})
  const codes={}
  for(const m of issues.messages)codes[m.code]=(codes[m.code]||0)+1
  console.log('游戏 GLB',issues.numErrors,'errors',issues.numWarnings,'warnings',codes)
  for(const issue of issues.messages.filter(m=>m.severity<=1).slice(0,3))console.log(issue)
  assert.equal(issues.numErrors,0)
  const page=fs.readFileSync(path.join(root,'index.html'))
  assert.equal(page.includes('window.amrTest='),false)
  assert.equal(page.includes('window.amrEvent ='),false)
  for(const name of ['vehicle.js','pilot.js'])assert(page.includes(fs.readFileSync(path.join(__dirname,name),'utf8').trim()),name)
  assert(page.includes(fs.readFileSync(path.join(root,'Garage/source/cars.js'),'utf8').trim()))
  const install=fs.readFileSync(path.join(root,'Play/AMR26.html'),'utf8')
  assert(install.includes('index.html#amr26'))
  console.log('PASS')
}
run().catch(e=>{console.error(e);process.exitCode=1})
