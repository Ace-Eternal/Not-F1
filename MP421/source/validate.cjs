const fs = require('node:fs'),path = require('node:path'),validator = require('gltf-validator');
validator.validateBytes(new Uint8Array(fs.readFileSync(path.resolve(__dirname,'../MP421.glb'))),{maxIssues:5000}).then(({issues})=>{
 const {numErrors,numWarnings,numInfos,messages}=issues;
 console.log({numErrors,numWarnings,numInfos})
 const seen = new Set()
 for(const issue of messages)if(!seen.has(issue.code)){
   seen.add(issue.code);console.log(issue.code,issue.message,issue.pointer)
 }
 if(numErrors||numWarnings)process.exitCode=1
})
