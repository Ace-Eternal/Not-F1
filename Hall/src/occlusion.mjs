import {root,list,read} from './geo.mjs'
import fs from 'node:fs'
const work=process.env.HALL_WORK||root+'Hall/work'
for(const c of list){
 if(process.argv[2]&&!process.argv.slice(2).includes(c.key))continue
 const {parts}=await read(c)
 const dir=work+'/'+c.key
 fs.mkdirSync(dir,{recursive:true})
 const v=fs.openSync(dir+'/vertices','w'),f=fs.openSync(dir+'/faces','w')
 let offset=0
 for(const {geom,name} of parts){
   if(!geom.attributes.normal)geom.computeVertexNormals()
   const {position:p,normal:n}=geom.attributes
   const a=new Float32Array(p.count*6)
   for(let i=0;i<p.count;i++){
     a.set([p.getX(i),p.getY(i),p.getZ(i),n.getX(i),n.getY(i),n.getZ(i)],6*i)
   }
   fs.writeSync(v,a)
   if(!/glass|canopy|windscreen|decals|stickers|_number_|numbers/i.test(name)){
     const indices=geom.index?Uint32Array.from(geom.index.array,x=>x+offset):Uint32Array.from({length:p.count},(_,k)=>k+offset)
     fs.writeSync(f,indices)
   }
   offset+=p.count
 }
 fs.closeSync(v);fs.closeSync(f)
 console.log(c.key,offset)
}
