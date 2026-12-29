// Joint-local RGB / UV streams and three independently addressable triangle
// lists. Identical data goes into a common file and is issued to WebGL once.
'use strict';
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const {createHash}=require('node:crypto'),assert=require('node:assert/strict');
const {MeshoptSimplifier:S}=require('meshoptimizer');
const dir=path.resolve(process.argv[2]||path.join(__dirname,'../work/game'));
const keys=['rb14_33','rb14_03'],common='rb14_shared';
const resources=new Map();
const digest=b=>createHash('sha256').update(b).digest('hex');
function keep(data,key){
 const bytes=Buffer.from(data.buffer,data.byteOffset,data.byteLength);
 const id=digest(bytes);
 let ref=resources.get(id);
 if(!ref)resources.set(id,ref={id,bytes,owners:new Set(),address:[]});
 ref.owners.add(key);
 return ref.address
}
// Solid fasteners, rotors, valve caps and other small parts of a single
// moving joint can use one draw. Encode their PBR palette index in the
// otherwise unused UV field. Coated, emissive and textured materials keep
// dedicated shaders, as do the deforming cuffs and removable shrouds.
function grouped(data,read,ao){
 const palette=data.materials.push({name:'RB14 · hardware',extras:{rb14Palette:true},
    pbrMetallicRoughness:{roughnessFactor:1,metallicFactor:0}})-1;
 const batches=new Map();
 let vertex=0;
 for(const [j,[node,mat,tag,n]] of data.parts.entries()){
   const m=data.materials[mat],p=m.pbrMetallicRoughness,ext=m.extensions||{};
   const eligible=!tag&&!m.alphaMode&&!m.emissiveFactor&&!m.normalTexture&&!m.occlusionTexture&&
     !p.baseColorTexture&&!p.metallicRoughnessTexture&&!ext.KHR_materials_sheen&&
     (ext.KHR_materials_specular?.specularFactor??1)===1&&
     (ext.KHR_materials_clearcoat?.clearcoatFactor??0)<=.18&&
     /^(Spin|King|Carrier|Chassis|Rack|RearFlap|Pedal|Paddle|DRSPaddle|Ankle|Clutch|SeatFrame|Link|Pilot)/.test(node);
   const id=eligible?palette:mat,key=node+'|'+id+'|'+tag;
   let b=batches.get(key);
   if(!b)batches.set(key,b={node,mat:id,tag,n:0,vertices:[],faces:[],shade:[]});
   const v=read(j+'.v'),f=read(j+'.f');
   if(eligible){
     const a=new Float32Array(v.buffer,v.byteOffset,n*8);
     for(let i=0;i<n;i++){a[i*8+6]=mat;a[i*8+7]=0}
   }
   if(b.n){
     const ix=new Uint32Array(f.buffer,f.byteOffset,f.length/4);
     for(let i=0;i<ix.length;i++)ix[i]+=b.n
   }
   b.vertices.push(v);b.faces.push(f);b.shade.push(ao.subarray(vertex,vertex+n));
   b.n+=n;vertex+=n
 }
 assert.equal(vertex,ao.length);
 return [...batches.values()]
}
function pack(key){
 const read=name=>fs.readFileSync(path.join(dir,key,name));
 const data=JSON.parse(read('parts.json')),ao=read('ao');
 data.maps=Array.from({length:data.count},(_,i)=>keep(read(i+'.webp'),key));
 const triangles=[0,0,0];
 let vertex=0;
 data.unmerged=data.parts.length;
 data.parts=grouped(data,read,ao).map(({node,mat,tag,n,vertices,faces,shade})=>{
   const v=Buffer.concat(vertices),f=Buffer.concat(faces),m=data.materials[mat],palette=!!m.extras?.rb14Palette;
   const xyz=new Float32Array(v.buffer,v.byteOffset,n*8),indices=new Uint32Array(f.buffer,f.byteOffset,f.length/4);
   const large=n>65535;
   const min=Array(5).fill(Infinity),max=Array(5).fill(-Infinity),axes=[0,1,2,6,7];
   const attr=new Float32Array(n*5);
   for(let k=0;k<n;k++)for(let a=0;a<5;a++){
     const value=xyz[k*8+axes[a]];
     min[a]=Math.min(min[a],value);max[a]=Math.max(max[a],value);
     attr[k*5+a]=xyz[k*8+a+3]
   }
   const span=max.map((x,j)=>x-min[j]||1);
   const pos=new Uint16Array(n*3),uv=new Uint16Array(n*2),normal=new Int16Array(n*3);
   for(let k=0;k<n;k++){
     for(let a=0;a<5;a++){
       const value=Math.round((xyz[k*8+axes[a]]-min[a])*65535/span[a]);
       if(a<3)pos[a*n+k]=value;else uv[(a-3)*n+k]=value
     }
     for(let a=0;a<3;a++)normal[k*3+a]=Math.round(Math.max(-1,Math.min(1,xyz[k*8+3+a]))*32767)
   }
   const streams=[keep(pos,key),keep(uv,key),keep(normal,key),keep(Buffer.concat(shade),key)];
   vertex+=n;
   const skin=/^(Racing blue|Disruptobull|Race transfers|Race number)/i.test(m.name);
   const tyre=/^(Sidewall|Slick)$/.test(m.name);
   const protectedPart=tag!==''||m.alphaMode==='BLEND'||m.alphaMode==='MASK'||indices.length<480;
   const levels=[];
   for(let i=0;i<3;i++){
     let result=indices;
     if(i<2&&!protectedPart){
       const ratio=i===1?(skin?.67:tyre?.38:.31):(skin?.26:tyre?.13:.073);
       const error=i===1?(skin?.00092:tyre?.00072:.00125):(skin?.0031:tyre?.0023:.005);
       const flags=['ErrorAbsolute','Prune'];
       if(!palette&&!skin&&!tyre&&i===0)flags.push('Permissive');
       const [reduced]=S.simplifyWithAttributes(indices,xyz,8,attr,5,
         [.002,.002,.002,palette?.06:skin?.006:.0002,skin?.006:.0002],null,
         3*Math.max(32,Math.round(indices.length*ratio/3)),error,flags);
       if(reduced.length>=36)result=reduced
     }
     if(palette){
       for(let k=0;k<result.length;k+=3){
         const material=xyz[8*result[k]+6];
         if(xyz[8*result[k+1]+6]!==material||xyz[8*result[k+2]+6]!==material)
           throw Error('Mixed palette on '+node+' LOD '+i)
       }
     }
     triangles[i]+=result.length/3;
     levels.push(keep(large?result:Uint16Array.from(result),key))
   }
   return [node,mat,tag,n,min,span,streams,levels]
 });
 assert.equal(vertex,ao.length);
 data.triangles=triangles;
 data.vertexCount=vertex;
 return data
}
function write(key,signature,meta={}){
 const selected=[...resources.values()].filter(r=>key===common?r.owners.size===2:r.owners.size===1&&r.owners.has(key));
 const chunks=[];
 let start=0;
 for(const ref of selected){
   const count=ref.bytes.length,pad=(4-count%4)%4;
   ref.address.push(key===common?0:1,start,count);
   chunks.push(ref.bytes,Buffer.alloc(pad));
   start+=count+pad
 }
 const header=Buffer.from(JSON.stringify({format:1,key,signature,...meta}));
 const prefix=Buffer.alloc(4);
 prefix.writeUInt32LE(header.length);
 const binary=Buffer.concat([prefix,header,Buffer.alloc((4-header.length%4)%4),...chunks]);
 const packed=zlib.gzipSync(binary,{level:7});
 const payload=Buffer.from('// Red Bull RB14 (2018) · Dave Love SketchFab / CC BY 4.0 · 1996uno adaptation · see RB14/CREDITS.md\n'+
    'window.__vdCarData("'+key+'","'+packed.toString('base64')+'");\n');
 const dst=path.join(dir,key+'.js');
 fs.writeFileSync(dst+'.tmp',payload);
 fs.renameSync(dst+'.tmp',dst);
 return {key,signature,streams:selected.length,payloadBytes:payload.length,packedBytes:packed.length,
   rawBytes:binary.length,sha256:digest(payload)}
}
S.ready.then(()=>{
 const cars=keys.map(pack);
 const shared=[...resources.values()].filter(r=>r.owners.size===2);
 const signature=digest(shared.map(r=>r.id).join('')).slice(0,24);
 const bundle=write(common,signature),models={};
 const maps=new Set();
 let jointTextureBytes=0;
 for(const data of cars){
   const stats=JSON.parse(fs.readFileSync(path.join(dir,data.key,'maps.json')));
   const item=write(data.key,signature,data);
   let mipBytes=0;
   for(let j=0;j<data.maps.length;j++){
     const id=data.maps[j];
     mipBytes+=stats[j].mipBytes;
     if(!maps.has(id)){jointTextureBytes+=stats[j].mipBytes;maps.add(id)}
   }
   Object.assign(item,{source:data.source,triangles:data.triangles,vertices:data.vertexCount,bounds:data.bounds,
     batches:data.parts.length,unmerged:data.unmerged,materials:new Set(data.parts.map(a=>a[1])).size,groups:Object.keys(data.groups).length,
     linkages:Object.keys(data.links).length,images:stats.length,aoRays:data.rays,mipBytes,
     inclSharedBytes:bundle.payloadBytes+item.payloadBytes,
     sharedPositionBatches:data.parts.filter(p=>p[6][0][0]===0).length,
     sharedImages:data.maps.filter(a=>a[0]===0).length});
   models[data.key]=item;
   console.log(item.key,item.triangles.join('/'),'triangles',item.batches,'draw batches',item.sharedPositionBatches,'shared');
 }
 const total=bundle.payloadBytes+Object.values(models).reduce((n,item)=>n+item.payloadBytes,0);
 const report={models,bundle,total,jointTextureBytes};
 fs.writeFileSync(path.join(dir,'packing.json'),JSON.stringify(report,null,2)+'\n');
 console.log('Shared',bundle.payloadBytes,'bytes. Combined',total,'bytes.',(jointTextureBytes/1048576).toFixed(1),'MiB RGBA8 with mipmaps')
}).catch(error=>{console.error(error);process.exitCode=1})
