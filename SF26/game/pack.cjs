// Track-specific draw batches. Indices for the three distances share one vertex stream.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const {MeshoptSimplifier:S}=require('meshoptimizer');
function pack(file){
 const dir=path.resolve(process.argv[2],file),read=f=>fs.readFileSync(path.join(dir,f));
 const data=JSON.parse(read('parts.json')),ao=read('ao'),chunks=[];
 if(data.arms.poses.length!==1||data.arms.poses[0].length!==data.arms.count*2+1||
    !data.arms.poses[0].every(row=>row.length===12*data.arms.bones.length&&row.every(Number.isFinite)))throw Error('Incomplete SF26 arm rig');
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
   const printed=/^(sf25_decals|sf25_sw_decals|sf25_paints|numbers_|Identity|Roundel|VisorTape|Telemetry|sf25_wheel_hub)/.test(name);
   const detailed=parent==='Rack'||parent.startsWith('Rev')||m.alphaMode==='BLEND'||tag!==''||printed;
   // Preserve full precision on the 4K graphics. A 70-repeat UV span can
   // otherwise move a seam by four texels at a grazing camera angle.
   let exact=null;
   if(printed){
     const master=new Float32Array(2*n);
     for(let k=0;k<n;k++){master[k*2]=xyz[k*8+6];master[k*2+1]=xyz[k*8+7]}
     exact=store(master)
   }
   const full=store(large?inds:Uint16Array.from(inds));
   for(let l=0;l<3;l++){
     if(l===2||detailed||inds.length<480){
       levels.push(full);counts[l]+=inds.length/3;continue;
     }
     const ratio=l?.278:.059,err=l?.00136:.006;
     let [simp]=S.simplifyWithAttributes(inds,xyz,8,attr,5,[.002,.002,.002,.0002,.0002],null,
       3*Math.max(32,Math.round(inds.length*ratio/3)),err,['ErrorAbsolute','Prune']);
     // Very small disconnected components (notably the red LEDs) can
     // disappear in the pruning pass. Preserve at least one contour on
     // each element of any erased batch, including on the opponent car.
     if(simp.length===0||name==='Red diode'||name==='Red lens'){
       const [whole]=S.simplifyWithAttributes(inds,xyz,8,attr,5,[.002,.002,.002,.0002,.0002],null,
          3*Math.max(32,Math.round(inds.length*ratio/3)),err,['ErrorAbsolute']);
       simp=whole.length>0?whole:inds;
     }
     levels.push(simp.length===inds.length?full:store(large?simp:Uint16Array.from(simp)));counts[l]+=simp.length/3;
   }
   if(levels[0][1]>levels[1][1]){
     counts[0]-=(levels[0][1]-levels[1][1])/(large?12:6);
     levels[0]=levels[1]
   }
   return [parent,mat,tag,n,min,span,pos,levels,exact];
 });
 if(base!==ao.length)throw Error('AO mismatch');
 data.triangles=counts;
 const meta=Buffer.from(JSON.stringify(data)),prefix=Buffer.alloc(4);
 prefix.writeUInt32LE(meta.length);
 const binary=Buffer.concat([prefix,meta,Buffer.alloc((4-meta.length%4)%4),...chunks]);
 const packed=zlib.gzipSync(binary,{level:6});
 const dest=path.join(__dirname,'../work',file+'.js');
 fs.writeFileSync(dest+'.tmp','// SF-26 44 · Dave Love SketchFab / CC BY 4.0 · adapted for Vale Dourado. See SF26/CREDITS.md\nwindow.__vdCarData("'+file+'","'+packed.toString('base64')+'");\n');
 fs.renameSync(dest+'.tmp',dest);
 console.log(file,counts,packed.length,'bytes',data.parts.length,'draws')
}
S.ready.then(()=>{for(const key of ['ferrari_sf26_44'])pack(key)})
