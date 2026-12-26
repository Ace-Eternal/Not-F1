/* Compile a portable, typed vertex stream for the game and its Blender exporter.
   Run: node Circuit/source/botany/compile.cjs /path/to/cache  */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {MeshoptSimplifier:optimizer}=require('meshoptimizer');
const {file,root,obtain,surfaces}=require('./scans.cjs');
const {sprigs}=require('./sprigs.cjs');
const {grow,tessellate,species}=require('./growth.cjs');
const {viewtiles}=require('./viewtiles.cjs');
function understory(name,part,budget){
 const doc=JSON.parse(fs.readFileSync(file(name+'.gltf'),'utf8'));
 const binary=fs.readFileSync(file(name+'.bin'));
 const read=i=>{
   const info=doc.accessors[i],v=doc.bufferViews[info.bufferView];
   const T={5126:Float32Array,5125:Uint32Array,5123:Uint16Array}[info.componentType];
   assert(!v.byteStride&&T);
   return new T(binary.buffer,binary.byteOffset+(v.byteOffset||0)+(info.byteOffset||0),info.count*({SCALAR:1,VEC3:3,VEC2:2})[info.type])
 };
 const mesh=doc.meshes[part].primitives[0],attr=mesh.attributes;
 const raw=Uint32Array.from(read(mesh.indices)),P=read(attr.POSITION),N=read(attr.NORMAL),st=read(attr.TEXCOORD_0);
 const attrs=new Float32Array(P.length/3*5);
 for(let j=0;j<P.length/3;j++){
    attrs.set(N.subarray(j*3,j*3+3),5*j);
    attrs.set(st.subarray(j*2,j*2+2),5*j+3)
 }
 const fern=name==='fern_02';
 const [index]=optimizer.simplifyWithAttributes(raw,P,3,attrs,5,[.023,.023,.023,.25,.25],null,budget*3,fern?.078:.041);
 const [mapping,size]=optimizer.compactMesh(index);
 const position=new Float32Array(size*3),normal=new Float32Array(size*3),color=new Float32Array(size*3),uv=new Float32Array(size*2);
 for(let i=0;i<mapping.length;i++){
   const j=mapping[i];if(j===4294967295)continue;
   position.set(P.subarray(3*i,3*i+3),j*3);
   const a=N[3*i],b=N[3*i+1]+(fern?.44:0),c=N[3*i+2],len=Math.hypot(a,b,c);
   normal.set([a/len,b/len,c/len],j*3);
   uv.set([st[2*i],1-st[2*i+1]],2*j);
   const h=P[3*i+1];
   const lum=fern?.37+Math.min(1.06,h*3.08):.68+Math.min(.22,h*.55);
   color.set(fern?[.91*lum,1.1*lum,lum]:[lum,lum,lum],j*3)
 }
 return {position,normal,uv,color,index,split:0}
}
function bundle(definitions){
 const bytes=[],details=[];
 let offset=0;
 function encode({position,normal,uv,color,index,split}){
    const n=position.length/3,t=index.length;
    assert(n<65536&&t%3===0&&n===normal.length/3&&n===color.length/3&&n===uv.length/2);
    const points=new Int16Array(3*n),normals=new Int8Array(3*n),tint=new Uint8Array(3*n),tex=new Int16Array(2*n);
    for(let j=0;j<3*n;j++){
       assert(Number.isFinite(position[j])&&Math.abs(position[j])<1.638);
       assert(Number.isFinite(normal[j])&&Math.abs(normal[j])<1.0001);
       assert(Number.isFinite(color[j])&&color[j]>=0&&color[j]<2.55);
       points[j]=Math.round(position[j]*20000);
       normals[j]=Math.round(normal[j]*127);
       tint[j]=Math.round(color[j]*100)
    }
    for(let j=0;j<2*n;j++){
       assert(Number.isFinite(uv[j])&&Math.abs(uv[j])<32);
       tex[j]=Math.round(uv[j]*1024)
    }
    // Give non-tiled leaf UVs additional precision. There may be more than
    // fifteen wraps on the grain of the tallest trees.
    const barkCount=split>0?(split<t?index[split]:n):0;
    for(let j=2*barkCount;j<2*n;j++){
       assert(Math.abs(uv[j])<1.101);
       tex[j]=Math.round(uv[j]*29000)
    }
    assert(index.every(i=>i>=0&&i<n));
    const desc={offset,n,t,split,barkCount};
    for(let a of [points,normals,tint,tex,Uint16Array.from(index)]){
      bytes.push(Buffer.from(a.buffer));offset+=a.byteLength
    }
    return desc
 }
 for(const {name,kind,bark,levels} of definitions){
   details.push({name,kind,bark,levels:levels.map(encode)});
   console.log(name,levels.map(g=>g.index.length/3).join(' / '))
 }
 const header=Buffer.from(JSON.stringify({version:2,details}));
 const start=Buffer.alloc(4);start.writeUInt32LE(header.length);
 const packed=Buffer.concat([start,header,Buffer.alloc(header.length%2),...bytes]);
 fs.writeFileSync(path.join(root,'models/woodland.bin'),packed);
 console.log('Packed',packed.length,'bytes')
}
async function compile(){
 obtain();await optimizer.ready;
 if(!process.argv.includes('--geometry')){
    await surfaces();
    await sprigs()
 }
 const trees=species.map((kind,id)=>{
   const tree=grow(id);
   return {name:tree.name,kind,bark:tree.bark,levels:[tessellate(tree,true),tessellate(tree,false)]}
 });
 const herbs=[0,1,2,3].map(i=>({name:'Fern '+(1+i),kind:7,bark:'ferns',
    levels:[understory('fern_02',i,492),understory('fern_02',i,115)]}));
 const stump={name:'Stump',kind:8,bark:'heartwood',levels:[understory('tree_stump_01',0,3594),understory('tree_stump_01',0,648)]};
 bundle([...trees,...herbs,stump]);
 await viewtiles(trees)
}
compile().catch(e=>{console.error(e);process.exitCode=1})
