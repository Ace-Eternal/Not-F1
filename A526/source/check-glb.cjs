// 2026-12-26 · Codex。沿用 R26 的 Khronos 完整二进制本地校验。
const fs = require('node:fs')
const path = require('node:path')
const validator = require(path.resolve(__dirname, '../work/node_modules/gltf-validator'))
async function check(){
  const root = path.resolve(__dirname,'..',process.argv[2] || '.')
  const input=fs.readFileSync(path.join(root,'A526.glb'))
  const report=await validator.validateBytes(new Uint8Array(input),{maxIssues:100000})
  const issues=report.issues, summary={}
  for(const m of issues.messages){
    if(!summary[m.code]) summary[m.code]=[1,m.pointer,m.message]
    else summary[m.code][0]++
  }
  const dir=path.join(root,'checks')
  fs.mkdirSync(dir,{recursive:true})
  fs.writeFileSync(path.join(dir,'validator.json'),JSON.stringify(report))
  const result={errors:issues.numErrors,warnings:issues.numWarnings,notes:issues.numInfos,summary}
  fs.writeFileSync(path.join(dir,'validator-summary.json'),JSON.stringify(result,null,2))
  console.log(JSON.stringify(result,null,2))
  if(issues.numErrors || issues.numWarnings) process.exitCode=1
}
check().catch(e=>{console.error(e);process.exitCode=1})
