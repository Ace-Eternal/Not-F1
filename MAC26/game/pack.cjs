// 三档索引共用顶点和烘焙遮蔽，保留车号、贴花和仪表的完整三角形。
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
   const v=read(j+'.v'),f=read(j+'.f'),xyz=new Float32Array(v.buffer,v.byteOffset,8*n);
   const inds=new Uint32Array(f.buffer,f.byteOffset,f.length/4),m=data.materials[mat],name=m.name;
   const min=Array(5).fill(Infinity),max=Array(5).fill(-Infinity),axes=[0,1,2,6,7];
   const attr=new Float32Array(n*5);
   for(let k=0;k<n;k++)for(let a=0;a<5;a++){
     const val=xyz[k*8+axes[a]];min[a]=Math.min(min[a],val);max[a]=Math.max(max[a],val);
     attr[k*5+a]=xyz[k*8+a+3];
   }
   const span=max.map((q,i)=>q-min[i]||1);
   const out=Buffer.alloc(n*17);
   const q=new Uint16Array(out.buffer,out.byteOffset,5*n),norm=new Int16Array(out.buffer,out.byteOffset+n*10,n*3)
   for(let k=0;k<n;k++){
     for(let a=0;a<5;a++)q[a*n+k]=Math.round((xyz[k*8+axes[a]]-min[a])*65535/span[a]);
     for(let a=0;a<3;a++)norm[k*3+a]=Math.round(xyz[k*8+a+3]*32767);
     out[n*16+k]=ao[base+k];
   }
   base+=n;
   const pos=store(out),levels=[],large=n>65535;
   const detailed=name==='Red diode'||parent==='Rack'||parent==='AeroButton'||name.startsWith('gm_cadillac_number')||parent.startsWith('Rev')||m.alphaMode==='BLEND'||tag!=='';
   const full=store(large?inds:Uint16Array.from(inds));
   for(let l=0;l<3;l++){
     if(l===2||detailed||inds.length<480){
       levels.push(full);counts[l]+=inds.length/3;continue;
     }
     const ratio=l?.31:.085,err=l?.00125:.005;
     // 小而分散的灯珠和连接件易被 Prune 整批移除。空批次保留独立曲面再简化。
     const simplify=flags=>S.simplifyWithAttributes(inds,xyz,8,attr,5,[.002,.002,.002,.0002,.0002],null,
       3*Math.max(32,Math.round(inds.length*ratio/3)),err,flags)[0];
     let simp=simplify(['ErrorAbsolute','Prune']);
     if(!simp.length)simp=simplify(['ErrorAbsolute']);
     if(!simp.length)simp=inds;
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
 fs.writeFileSync(dest+'.tmp','// Cadillac MAC-26 11 · Dave Love SketchFab / CC BY 4.0 · Not-F1 改编。详见 MAC26/CREDITS.md\nwindow.__vdCarData("'+file+'","'+packed.toString('base64')+'");\n');
 fs.renameSync(dest+'.tmp',dest);
 fs.writeFileSync(path.join(__dirname,'groups.json'),JSON.stringify(data.groups,null,2)+'\n');
 const stats={triangles:counts,draws:data.parts.length,bytes:packed.length,textures:data.count,locked:data.parts.filter(p=>data.materials[p[1]].name.match(/decals|number_11/)).map(p=>[p[0],data.materials[p[1]].name,p[7].map(a=>a[1])])};
 if(!stats.locked.every(p=>new Set(p[2]).size===1))throw Error('贴花或车号降级');
 fs.writeFileSync(path.join(__dirname,'../checks/lod.json'),JSON.stringify(stats,null,2));
 console.log(file,counts,packed.length,'bytes',data.parts.length,'draws')
}
S.ready.then(()=>pack('cadillac_mac26_detail'))
