// Codex · 2026-12-26。三个精度共享同一顶点流，完整保留 44、贴花与仪表。
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const {MeshoptSimplifier:S}=require('meshoptimizer');
function pack(file){
 const dir=path.resolve(process.argv[2],file),read=f=>fs.readFileSync(path.join(dir,f));
 const data=JSON.parse(read('parts.json')),ao=read('ao'),chunks=[];
 let cursor=0,base=0;
 function store(b){
   const n=b.byteLength,at=cursor,pad=(4-n%4)%4;
   chunks.push(Buffer.from(b.buffer,b.byteOffset,n),Buffer.alloc(pad));cursor+=n+pad;
   return [at,n];
 }
 const counts=[0,0,0];
 data.maps=Array.from({length:data.count},(_,i)=>store(read(i+'.webp')));
 data.parts=data.parts.map(([parent,mat,tag,n],j)=>{
   const v=read(j+'.v'),f=read(j+'.f'),xyz=new Float32Array(v.buffer,v.byteOffset,10*n);
   const inds=new Uint32Array(f.buffer,f.byteOffset,f.length/4),m=data.materials[mat],name=m.name;
   const min=Array(7).fill(Infinity),max=Array(7).fill(-Infinity),axes=[0,1,2,6,7,8,9];
   const attr=new Float32Array(n*7);
   for(let k=0;k<n;k++)for(let a=0;a<7;a++){
     const val=xyz[k*10+axes[a]];min[a]=Math.min(min[a],val);max[a]=Math.max(max[a],val);
     attr[k*7+a]=xyz[k*10+a+3];
   }
   const span=max.map((q,i)=>q-min[i]||1);
   const out=Buffer.alloc(n*21);
   const q=new Uint16Array(out.buffer,out.byteOffset,7*n),norm=new Int16Array(out.buffer,out.byteOffset+n*14,n*3)
   for(let k=0;k<n;k++){
     for(let a=0;a<7;a++)q[a*n+k]=Math.round((xyz[k*10+axes[a]]-min[a])*65535/span[a]);
     for(let a=0;a<3;a++)norm[k*3+a]=Math.round(xyz[k*10+a+3]*32767);
     out[n*20+k]=ao[base+k];
   }
   base+=n;
   const pos=store(out),levels=[],large=n>65535;
   const detailed=parent==='Rack'||parent.startsWith('Rev')||m.alphaMode==='BLEND'||['LCD','LED','Mirror L','Mirror R'].includes(tag)||name==='BODY_01'&&parent==='RearFlap';
   const full=store(large?inds:Uint16Array.from(inds));
   for(let l=0;l<3;l++){
     if(l===2||detailed||inds.length<480){
       levels.push(full);counts[l]+=inds.length/3;continue;
     }
     const ratio=l?.31:.085,err=l?.00125:.005;
     const [simp]=S.simplifyWithAttributes(inds,xyz,10,attr,7,[.002,.002,.002,.00025,.00025,.00001,.00001],null,
       3*Math.max(32,Math.round(inds.length*ratio/3)),err,['ErrorAbsolute','Prune']);
     levels.push(simp.length===inds.length?full:store(large?simp:Uint16Array.from(simp)));counts[l]+=simp.length/3;
   }
   return [parent,mat,tag,n,min,span,pos,levels];
 });
 if(base!==ao.length)throw Error('AO mismatch');
 data.triangles=counts;
 const meta=Buffer.from(JSON.stringify(data)),prefix=Buffer.alloc(4);
 prefix.writeUInt32LE(meta.length);
 const binary=Buffer.concat([prefix,meta,Buffer.alloc((4-meta.length%4)%4),...chunks]);
 const packed=zlib.gzipSync(binary,{level:6});
 const dest=path.join(__dirname,'../work',file+'.js');
 fs.writeFileSync(dest+'.tmp','// W14 • 44 / VTX / adapted for Not-F1 / CC BY-NC-SA 4.0 / W14/CREDITS.md\nwindow.__vdCarData("'+file+'","'+packed.toString('base64')+'");\n');
 fs.renameSync(dest+'.tmp',dest);
 const details={id:file,triangles:counts,vertices:base,bytes:packed.length,batches:data.parts.length,maps:data.maps.length,groups:Object.keys(data.groups).length};
 if(!(counts[2]>counts[1]&&counts[1]>counts[0]))throw Error('Incorrect detail levels');
 fs.writeFileSync(path.join(__dirname,'../checks/packed.json'),JSON.stringify(details,null,2));
 console.log(details)
}
S.ready.then(()=>{for(const key of ['mercedes_w14_detail'])pack(key)})
