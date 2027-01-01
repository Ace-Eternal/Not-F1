// Codex · 2026-12-26。改编 W17/game/pack.cjs 的三档共享顶点方案。
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const zlib = require('node:zlib')
const assert = require('node:assert/strict')
const { MeshoptSimplifier } = require('meshoptimizer')
const dir = path.resolve(__dirname, '../work/viewer/model')
const read = name => fs.readFileSync(path.join(dir, name))
const data = JSON.parse(read('parts.json'))
const ao = read('ao')
const chunks = []
let cursor = 0, base = 0
const counts = [0, 0, 0]

function store(bytes) {
  const size = bytes.byteLength
  const at = cursor
  const pad = (4 - size % 4) % 4
  chunks.push(Buffer.from(bytes.buffer, bytes.byteOffset, size), Buffer.alloc(pad))
  cursor += size + pad
  return [at, size]
}

function retained(indices, xyz) {
  // 减面会让原本分处两侧的共线顶点落到同一三角形。只从简化档舍弃这些零面积索引。
  let used = 0
  for (let i = 0; i < indices.length; i += 3) {
    const a = indices[i] * 8, b = indices[i + 1] * 8, c = indices[i + 2] * 8
    const ux = xyz[b] - xyz[a], uy = xyz[b+1] - xyz[a+1], uz = xyz[b+2] - xyz[a+2]
    const vx = xyz[c] - xyz[a], vy = xyz[c+1] - xyz[a+1], vz = xyz[c+2] - xyz[a+2]
    const x = uy*vz - uz*vy, y = uz*vx - ux*vz, z = ux*vy - uy*vx
    if (x*x + y*y + z*z < 1e-30) continue
    indices[used++] = indices[i]
    indices[used++] = indices[i + 1]
    indices[used++] = indices[i + 2]
  }
  return indices.subarray(0, used)
}

function encode([parent, mat, tag, n, hasTangent, arms = []], j) {
  const v = read(j + '.v'), f = read(j + '.f')
  const xyz = new Float32Array(v.buffer, v.byteOffset, n * 8)
  const inds = new Uint32Array(f.buffer, f.byteOffset, f.byteLength / 4)
  const material = data.materials[mat]
  const axes = [0, 1, 2, 6, 7]
  const attr = new Float32Array(n * 5)
  const out = Buffer.alloc(n * 27)
  const normals = new Int16Array(out.buffer, out.byteOffset + n * 20, n * 3)
  // 整车合批后最大轴长超过五米。逐字节分组可压缩浮点指数和符号，同时保留灯珠、球头的微小三角形。
  for (let k = 0; k < n; k++) for (let a = 0; a < 5; a++) {
    const src = 32 * k + 4 * axes[a]
    for (let b = 0; b < 4; b++) out[(4 * a + b) * n + k] = v[src + b]
    attr[k * 5 + a] = xyz[k * 8 + a + 3]
  }
  for (let k = 0; k < n; k++) {
    for (let a = 0; a < 3; a++) normals[k * 3 + a] = Math.round(xyz[k * 8 + a + 3] * 32767)
    out[n * 26 + k] = ao[base + k]
  }
  base += n
  const position = store(out)
  const tangent = hasTangent ? store(read(j + '.t')) : null
  if (hasTangent) assert.equal(tangent[1], n * 8)
  const Index = n > 65535 ? Uint32Array : Uint16Array
  const full = store(Index.from(inds))
  const levels = [full, full, full]
  // 车身漆与透明传印紧贴。中档保留原面，远景仅在锁边和亚毫米误差内简化。
  const laminated = tag === 'PaintSubstrate' || material.alphaMode === 'BLEND' ||
    /^(Transfer|BWT Pink|Bleu Alpine)/.test(material.name)
  const dash = /^(Rack|Dial|Thumb|Paddle|Clutch|AeroButton)/.test(parent)
  const preserve = /^(LCD|Mirror)/.test(tag) || material.name === 'Screen' || inds.length < 300
  if (!preserve) {
    for (let level of [1, 0]) {
      if (level && (laminated || dash || /^Shift/.test(tag))) continue
      const ratio = laminated ? .13 : level ? .29 : .08
      const epsilon = laminated ? .000082 : dash ? .00084 : level ? .0012 : .0046
      const desired = 3 * Math.max(32, Math.round(inds.length * ratio / 3))
      const simplify = flags => retained(MeshoptSimplifier.simplifyWithAttributes(
        inds, xyz, 8, attr, 5, [.002, .002, .002, .0002, .0002], null, desired, epsilon, flags)[0], xyz)
      let simp = simplify(['ErrorAbsolute', laminated ? 'LockBorder' : 'Prune'])
      if (!simp.length) simp = simplify(['ErrorAbsolute'])
      if (!simp.length || simp.byteLength / 4 * Index.BYTES_PER_ELEMENT >= levels[level + 1][1]) {
        levels[level] = levels[level + 1]
      } else {
        levels[level] = store(Index.from(simp))
      }
    }
  }
  levels.forEach(([at, bytes], level) => {
    assert(at % 4 === 0 && bytes > 0 && bytes % (3 * Index.BYTES_PER_ELEMENT) === 0)
    counts[level] += bytes / (3 * Index.BYTES_PER_ELEMENT)
  })
  return [parent, mat, tag, n, position, levels, tangent, arms]
}

MeshoptSimplifier.ready.then(() => {
  data.maps = Array.from({length: data.count}, (_, i) => store(read(i + '.webp')))
  data.parts = data.parts.map(encode)
  assert.equal(base, ao.byteLength)
  assert.equal(data.faceCount, counts[2])
  assert(counts[0] <= counts[1] && counts[1] <= counts[2])
  data.triangles = counts
  data.positionFormat = 'float32'
  const meta = Buffer.from(JSON.stringify(data)), prefix = Buffer.alloc(4)
  prefix.writeUInt32LE(meta.byteLength)
  const raw = Buffer.concat([prefix, meta, Buffer.alloc((4 - meta.length % 4) % 4), ...chunks])
  const packed = zlib.gzipSync(raw, {level: 6})
  fs.writeFileSync(path.join(dir, 'mesh.gz'), packed)
  const summary = {
    glbSHA256: data.source, lodTriangles: counts, groups: Object.keys(data.groups),
    manifestSHA256: crypto.createHash('sha256').update(JSON.stringify(data.meta)).digest('hex'),
    packedSHA256: crypto.createHash('sha256').update(packed).digest('hex'),
    vertices: base, positionFormat: data.positionFormat, packedBytes: packed.length,
    draws: data.parts.length, maps: data.mapNames, aoSamplesPerSide: data.samples,
    texturePixels: data.mapNames.reduce((n, row) => n + row[1] * row[2], 0),
    cameras: Object.keys(data.meta.cameras || {}),
    tangentVertices: data.parts.reduce((n, row) => n + (row[6] ? row[3] : 0), 0),
    links: data.parts.reduce((n, row) => n + row[7].filter(span => !span.hose).length, 0),
    hoses: data.parts.reduce((n, row) => n + row[7].filter(span => span.hose).length, 0)
  }
  fs.writeFileSync(path.join(dir, 'summary.json'), JSON.stringify(summary, null, 2) + '\n')
  console.log('triangles', counts, 'packed', packed.length, 'draws', data.parts.length,
    'position/uv', data.positionFormat)
}).catch(error => { console.error(error); process.exitCode = 1 })
