// Codex · 2026-12-26。沿用 R26 单文件构建和 W17 游戏脚本接口，离线页面不发起网络请求。
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const esbuild = require('esbuild')
const root = path.resolve(__dirname, '..')
const dir = path.join(root, 'work', 'viewer', 'model')
const release = process.argv.includes('--release')
const read = name => fs.readFileSync(path.join(__dirname, name), 'utf-8')
const data = name => fs.readFileSync(path.join(dir, name))
const digest = bytes => crypto.createHash('sha256').update(bytes).digest('hex')
const source = data('mesh.gz')
const packed = source.toString('base64')
const summary = JSON.parse(data('summary.json'))
if (digest(source) !== summary.packedSHA256) throw Error('网格缓存与清单不匹配，请重新打包。')
if (release) {
  if (!summary.groups.includes('A526')) throw Error('正式发布必须使用本车模型。')
  const hash = digest(fs.readFileSync(path.join(root, 'A526.glb')))
  if (hash !== summary.glbSHA256) throw Error('当前资产与原模型不匹配，请重新生成网格。')
  const {parts, ...manifest} = JSON.parse(read('model.json'))
  if (digest(JSON.stringify(manifest)) !== summary.manifestSHA256) throw Error('相机或机构参数已变动，请重制资产。')
}

const attribution = [
  'Codex · 2026-12-26 · Not-F1 · A526 — Pierre Gasly 10',
  '基于 Dave Love SketchFab 的 2026 通用底模改编，重建车身、涂装和活动机构。',
  'https://sketchfab.com/3d-models/4efa51e6d64a4192a83418f1b715c671',
  'https://creativecommons.org/licenses/by/4.0/ · CC BY 4.0'
].join('\n')
const options = {
  format: 'iife', minify: true, target: 'es2022', platform: 'browser',
  bundle: true, write: false, legalComments: 'inline', charset: 'utf8',
  nodePaths: (process.env.NODE_PATH || '').split(path.delimiter).filter(Boolean),
  absWorkingDir: __dirname
}
function compile(name, opts) {
  const js = esbuild.buildSync({...options, entryPoints: [name], ...opts}).outputFiles[0].text
  if (js.split('A526_PACKED_DATA').length !== 2) throw Error('模型替换点不唯一。')
  return js.replace('A526_PACKED_DATA', () => packed)
}
const vehicle = compile('vehicle.js', {globalName: 'A526', banner: {js: '/*!\n' + attribution + '\n*/'}})
const app = compile('showroom.js', {})
const three = fs.readFileSync(path.resolve(path.dirname(require.resolve('three')), '..', 'LICENSE'), 'utf-8')
const html = read('showroom.html').replace('/*STYLE*/', () => read('showroom.css'))
  .replace('/*SOURCE*/', summary.packedSHA256)
  .replace('/*APP*/', () => app.replace(/<\/script/gi, '<\\/script'))
  .replace('</html>', () => '<!--\n' + attribution + '\n' + three + '\n-->\n</html>')
function emit(name, contents) {
  fs.writeFileSync(name, contents, 'utf-8')
  console.log(path.relative(root, name), fs.statSync(name).size, 'bytes')
}
emit(path.join(release ? __dirname : dir, 'A526.js'), vehicle)
emit(path.join(release ? root : dir, 'Showroom.html'), html)
if (!release) {
  const source = esbuild.buildSync({...options, stdin: {
    contents: 'import * as THREE from "three"; import * as Lens from "./cameras.js"; Object.assign(window, {THREE, Lens});',
    resolveDir: __dirname
  }})
  emit(path.join(dir, 'three.js'), source.outputFiles[0].text)
}
