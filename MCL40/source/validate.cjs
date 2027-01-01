// 2026-12-26 · Codex。用预览页的 Khronos glTF Validator 完整检查内嵌资源与几何。
const fs = require('node:fs')
const path = require('node:path')
const {validateBytes} = require('../preview/node_modules/gltf-validator')
const base = path.resolve(__dirname, '..')
const file = process.argv[2] || 'MCL40.glb'
const bytes = fs.readFileSync(path.resolve(base, file))
validateBytes(new Uint8Array(bytes), {uri: path.basename(file), maxIssues: 100000, writeTimestamp: false}).then(report => {
    const {messages, ...counts} = report.issues
    const groups = {}
    for (const {code, message, pointer, severity} of messages) {
        const info = groups[code] ||= {count: 0, severity, message, pointer}
        info.count++
    }
    const data = {validatorVersion: report.validatorVersion, file, ...counts, groups}
    fs.writeFileSync(path.resolve(base, 'checks/validator.json'), JSON.stringify(data, null, 2))
    console.log(data)
    if (report.issues.numErrors || report.issues.numWarnings) process.exitCode = 1
})
