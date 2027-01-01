// 2026-12-26 Codex · 复用 R26/source/bundle.cjs 的本地打包流程。
const fs = require('node:fs')
const path = require('node:path')
const zlib = require('node:zlib')
const { createHash } = require('node:crypto')
const root = path.resolve(__dirname, '..')
const libs = [__dirname, path.resolve(root,'../Hall/src')]
const esbuild = require(require.resolve('esbuild', {paths:libs}))
const license = fs.readFileSync(path.resolve(path.dirname(require.resolve('three',{paths:libs})),'../LICENSE'),'utf8')
const js = esbuild.buildSync({
  entryPoints:[path.join(__dirname,'showroom.js')],
  nodePaths: libs.map(p=>path.join(p,'node_modules')),
  bundle:true,minify:true,target:'es2022',legalComments:'inline',write:false
}).outputFiles[0].text
const file = path.join(root,'AMR26.glb')
const glb = fs.readFileSync(file)
const digest = createHash('sha256').update(glb).digest('hex')
const html = fs.readFileSync(path.join(__dirname,'showroom.html'),'utf8')
  .replace('/*APP*/',()=>js.replace(/<\/script/ig,'<\\/script'))
  .replace('<!--LICENSE-->',()=> '<!--\n'+license+'\n-->')
  .replace('SHA256_MODEL',digest)
  .replace('<!--OUTDOOR-->',()=>fs.readFileSync(path.join(root,'reference/airfield.hdr')).toString('base64'))
  .replace('<!--GLB-->',()=>zlib.gzipSync(glb,{level:6}).toString('base64'))
const out = path.join(root,'index.html')
fs.writeFileSync(out,html)
console.log(JSON.stringify({file,out,digest,bytes:fs.statSync(out).size}))

