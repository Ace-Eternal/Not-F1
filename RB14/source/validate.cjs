const fs=require('node:fs'),path=require('node:path'),v=require('../game/node_modules/gltf-validator')
;(async()=>{
for(const key of ['RB14','RB14D']){
 const root=path.resolve(__dirname,'..'),dir=path.resolve(root,process.argv[2]||'.'),bytes=fs.readFileSync(path.join(dir,key+'.glb'))
 const doc=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)))
 const rep=await v.validateBytes(bytes,{maxIssues:100000}),issues=rep.issues,byCode={}
 for(const it of issues.messages){
  byCode[it.code]??={count:0,first:it};byCode[it.code].count++
 }
 const details={key,triangles:doc.meshes.reduce((n,m)=>n+m.primitives.reduce((s,p)=>s+doc.accessors[p.indices].count/3,0),0),nodes:doc.nodes.length,materials:doc.materials.length,textures:doc.images.length,errors:issues.numErrors,warnings:issues.numWarnings,byCode}
 fs.writeFileSync(path.join(process.argv[2]?dir:root+'/checks',key+'-validation.json'),JSON.stringify(details,null,2))
 console.log(key,details.triangles,details.errors,details.warnings,Object.keys(byCode))
 if(issues.numErrors)process.exitCode=1
}
})().catch(e=>{console.error(e);process.exit(1)})
