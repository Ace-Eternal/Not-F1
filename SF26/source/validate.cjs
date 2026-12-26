const fs=require('node:fs'),validator=require('gltf-validator')
async function check() {
for(const car of ['SF26']){
 const data=fs.readFileSync(car+'.glb');
 const report=await validator.validateBytes(new Uint8Array(data),{maxIssues:100000});
 const issues=report.issues,summary={};
 for(const m of issues.messages)if(!summary[m.code])summary[m.code]=[1,m.pointer,m.message];else summary[m.code][0]++;
 console.log(car,issues.numErrors,'errors',issues.numWarnings,'warnings',summary)
 fs.writeFileSync('work/'+car+'.validation.json',JSON.stringify(report))
 if(issues.numErrors||issues.numWarnings)process.exitCode=1
}}
check()
