// 2026-12-26 · Codex。独立解包，核对三档面数、贴图、运动层级和顶点量化误差。
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const base=path.resolve(__dirname,'..'),id='cadillac_mac26_detail';
const source=path.resolve(process.argv[2]||path.join(base,'../Garage/data',id+'.js'));
const code=fs.readFileSync(source,'utf8'),mark='window.__vdCarData("'+id+'","';
const start=code.indexOf(mark);
assert(start>=0 && start===code.lastIndexOf(mark));
const payload=Buffer.from(code.slice(start+mark.length,code.lastIndexOf('");')),'base64');
const buf=zlib.gunzipSync(payload),size=buf.readUInt32LE(),origin=(size+7)&~3;
const data=JSON.parse(buf.subarray(4,4+size)),report=require('../checks/lod.json'),geo=require('../checks/geometry.json');
assert.equal(report.bytes,payload.length);
assert.equal(data.count,geo.images);
assert.equal(data.maps.length,data.count);
assert.deepEqual(data.groups,require('./groups.json'));
assert.equal(data.parts.length,report.draws);
const section=([at,n])=>{
  assert(at>=0 && at%4===0 && n>0 && origin+at+n<=buf.length);
  return buf.subarray(origin+at,origin+at+n);
};
function webp(slice){
 const b=section(slice);
 assert.equal(b.toString('ascii',0,4),'RIFF');
 assert.equal(b.toString('ascii',8,12),'WEBP');
 assert.equal(b.length,b.readUInt32LE(4)+8);
 const label=b.toString('ascii',12,16);
 if(label==='VP8X')return [b.readUIntLE(24,3)+1,b.readUIntLE(27,3)+1];
 if(label==='VP8L'){const v=b.readUInt32LE(21);return [(v&16383)+1,(v>>>14&16383)+1]}
 assert.equal(label,'VP8 ');return [b.readUInt16LE(26)&16383,b.readUInt16LE(28)&16383];
}
const sizes=data.maps.map(webp),dims={};
for(const mat of data.materials){
 const texture=mat.pbrMetallicRoughness.baseColorTexture;
 if(texture)dims[mat.name]=sizes[data.images[texture.index]];
 assert(!/red[ _-]?bull|rb22|number_03/i.test(mat.name),mat.name);
}
for(const name of ['gm_cadillac_paint_02','gm_cadillac_decals_03','Sidewall'])assert.deepEqual(dims[name],[4096,4096]);
assert.deepEqual(dims.gm_cadillac_number_11_06,[512,512]);
for(const t of ['FL','FR','RL','RR']){
 assert.equal(data.groups['Spin'+t][0],'Camber'+t);
 assert.equal(data.groups['Carrier'+t][0],'Spin'+t);
 assert.equal(data.groups['Fairing'+t][0],'King'+t);
 assert.equal(data.groups['Camber'+t][0],'King'+t);
 const pos=['King','Camber','Spin','Carrier'].map(n=>data.groups[n+t][1]).reduce((p,a)=>a.map((v,i)=>v+p[i]));
 // 外倾后轮心高与标称半径不同。对照已验收的最低接地点与 Blender 的中立轮心。
 const {ground_m,neutral}=require('../checks/blend.json').wheels[t];
 assert(Math.abs(ground_m)<1e-6);
 const expected=[neutral[0],neutral[2],-neutral[1]-.0959995];
 for(let j=0;j<3;j++)assert(Math.abs(pos[j]-expected[j])<1e-6,t+': '+pos);
}
for(const key of ['FrontFlapL','FrontFlapR','RearFlap'])assert.equal(data.groups[key][0],'Chassis');
const sums=[0,0,0],tags=new Set(),locked=[],cache=path.join(base,'work',id);
let vertices=0,minimum=255,maximum=0,maxPosition=0,maxUV=0,filmUV=0,unpacked=0;
for(const [j,[node,mat,tag,n,min,span,pos,levels]] of data.parts.entries()){
 const name=data.materials[mat].name,film=/gm_cadillac_(decals|paint|number_11)/.test(name);
 assert(data.groups[node]);assert.equal(pos[1],n*17);assert.equal(levels.length,3);
 if(tag)tags.add(tag);
 if(/decals|number_11/.test(name)||tag||(name==='Red diode'&&node==='Chassis')){
   assert.deepEqual(levels[0],levels[2]);assert.deepEqual(levels[1],levels[2]);
   locked.push([node,name,tag]);
 }
 if(name==='Slick'||name==='Sidewall')assert.match(node,/^Carrier[FR][LR]$/);
 const Type=n>65535?Uint32Array:Uint16Array;
 for(const [l,range] of levels.entries()){
   const bytes=section(range),idx=new Type(bytes.buffer,bytes.byteOffset,bytes.length/Type.BYTES_PER_ELEMENT);
   assert.equal(idx.length%3,0);
   for(const x of idx)if(x>=n)assert.fail('索引越界 '+j);
   sums[l]+=idx.length/3;
 }
 const v=section(pos),q=new Uint16Array(v.buffer,v.byteOffset,n*5);
 for(let i=16*n;i<v.length;i++){minimum=Math.min(minimum,v[i]);maximum=Math.max(maximum,v[i])}
 vertices+=n;
 // 离线包无需中间顶点缓存。构建目录下直接与未压缩浮点数据作差。
 const file=path.join(cache,j+'.v');
 if(!fs.existsSync(file))continue;
 const v0=fs.readFileSync(file),raw=new Float32Array(v0.buffer,v0.byteOffset,n*8);
 assert.equal(raw.byteLength,v0.length);
 for(let a=0;a<5;a++)for(let i=0;i<n;i++){
   const value=Math.fround(min[a]+q[n*a+i]*span[a]/65535);
   const d=Math.abs(value-raw[i*8+(a<3?a:a+3)]);
   if(a<3)maxPosition=Math.max(d,maxPosition);
   else{maxUV=Math.max(d,maxUV);if(film)filmUV=Math.max(filmUV,d)}
 }
 unpacked++;
}
assert.equal(unpacked?unpacked:report.draws,report.draws);
assert.deepEqual(sums,report.triangles);assert.deepEqual(sums,data.triangles);assert.equal(sums[2],geo.triangles);
assert(sums[0]<sums[1]&&sums[1]<sums[2]);assert(minimum>0&&minimum<maximum);
assert(maxPosition<.00005&&filmUV<.00003);assert.deepEqual([...tags].sort(),['LCD','Mirror L','Mirror R']);
assert(locked.some(([node,n])=>node==='RearFlap'&&n==='gm_cadillac_decals_03'));
const stats={vertices,triangles:sums,draws:report.draws,images:data.count,ao:[minimum,maximum],locked,dimensions:dims};
if(unpacked)Object.assign(stats,{maxPosition,maxUV,filmUV});
console.log('UNIT',JSON.stringify(stats));
if(unpacked)fs.writeFileSync(path.join(base,'checks/asset.json'),JSON.stringify(stats,null,2)+'\n');
console.log('UNIT OK');
