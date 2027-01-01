// Codex · 2026-12-26。复用 W17 车库索引格式和顶点遮蔽，Three.js 由调用方提供。
function decode64(text) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text)
  const out = new Uint8Array(Math.floor(text.length * .75))
  let cursor = 0
  for (let start = 0; start < text.length; start += 262144) {
    const part = atob(text.slice(start, start + 262144))
    for (let j = 0; j < part.length; j++) out[cursor++] = part.charCodeAt(j)
  }
  return out.subarray(0, cursor)
}

function finish(T, spec, textures, data, aa) {
  const pbr = spec.pbrMetallicRoughness || {}
  const ext = spec.extensions || {}
  const coat = ext.KHR_materials_clearcoat
  const color = pbr.baseColorFactor || [1, 1, 1, 1]
  const m = {
    name: spec.name, side: T.DoubleSide, color: new T.Color().fromArray(color),
    roughness: pbr.roughnessFactor ?? 1, metalness: pbr.metallicFactor ?? 1
  }
  const map = (entry, rgb) => {
    const tex = textures[data.images[entry.index]]
    if (rgb) tex.colorSpace = T.SRGBColorSpace
    return tex
  }
  if (pbr.baseColorTexture) m.map = map(pbr.baseColorTexture, true)
  if (pbr.metallicRoughnessTexture) m.roughnessMap = m.metalnessMap = map(pbr.metallicRoughnessTexture)
  if (spec.normalTexture) {
    m.normalMap = map(spec.normalTexture)
    m.normalScale = new T.Vector2().setScalar(spec.normalTexture.scale ?? 1)
  }
  if (spec.alphaMode === 'MASK' && m.map) {
    m.alphaTest = spec.alphaCutoff ?? .31
    m.alphaToCoverage = aa
    m.polygonOffset = true
    m.polygonOffsetFactor = -1
    m.polygonOffsetUnits = -1
  } else if (spec.alphaMode === 'BLEND') {
    Object.assign(m, {transparent: true, opacity: color[3], depthWrite: false})
    if (m.map) {
      // 贴花透明边保留完整覆盖率，避免细字在全景机位出现断笔。
      Object.assign(m, {alphaTest: .006, polygonOffset: true, polygonOffsetFactor: -.7, polygonOffsetUnits: -1})
    }
  }
  if (spec.emissiveFactor) {
    m.emissive = new T.Color().fromArray(spec.emissiveFactor)
    m.emissiveIntensity = ext.KHR_materials_emissive_strength?.emissiveStrength ?? 1
    if (spec.emissiveTexture) m.emissiveMap = map(spec.emissiveTexture, true)
  }
  if (coat?.clearcoatFactor) {
    m.clearcoat = coat.clearcoatFactor
    m.clearcoatRoughness = Math.max(.09, coat.clearcoatRoughnessFactor ?? .155)
  }
  const specular = ext.KHR_materials_specular?.specularFactor
  if (specular != null) m.specularIntensity = specular
  const sheen = ext.KHR_materials_sheen
  if (sheen) {
    // Blender 将绒毛色与强度分开存储。方向盘握把按 source/controls.py 的权重校准。
    const rgb = sheen.sheenColorFactor || [0, 0, 0]
    m.sheen = spec.name === 'Wheel  /  gloveside' && rgb.every(v => v === 1) ? .031 : 1
    m.sheenColor = new T.Color().fromArray(rgb)
    m.sheenRoughness = sheen.sheenRoughnessFactor ?? 0
  }
  const physical = !!m.clearcoat || specular != null || !!sheen
  const result = physical ? new T.MeshPhysicalMaterial(m) : new T.MeshStandardMaterial(m)
  const paint = ['Bleu Alpine', 'BWT Pink'].includes(spec.name)
  // 与实体车漆同一块表面的位置色，避免高光随相机平移而发生跳动。
  result.customProgramCacheKey = () => paint ? 'A526_coat_1' : 'A526_ao_1'
  result.onBeforeCompile = shader => {
    const point = paint ? 'varying vec3 flakePoint;\n' : ''
    shader.vertexShader = 'attribute float accessLight; varying float cavity;\n' + point +
      shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n cavity = accessLight;\n' +
        (paint ? 'flakePoint = position;\n' : ''))
    shader.fragmentShader = 'varying float cavity;\n' + point +
      shader.fragmentShader.replace('#include <aomap_fragment>', `
        #include <aomap_fragment>
        reflectedLight.indirectDiffuse *= cavity;
        reflectedLight.indirectSpecular *= mix(.16,1.,cavity);
        reflectedLight.directDiffuse *= mix(.6,1.,cavity);
        reflectedLight.directSpecular *= mix(.67,1.,cavity);
      `)
    if (paint) {
      shader.fragmentShader = shader.fragmentShader.replace('#include <roughnessmap_fragment>', `
        #include <roughnessmap_fragment>
        vec3 flake = fract(floor(flakePoint * 2857.) * vec3(.1031,.1030,.0973));
        flake += dot(flake,flake.yxz+33.33);
        float seed = fract((flake.x+flake.y)*flake.z) - .5;
        float fade = 1. - smoothstep(.0003,.002, length(fwidth(flakePoint)));
        roughnessFactor += seed * .046 * fade;
        diffuseColor.rgb *= 1. + seed * .115 * fade;
      `)
    }
  }
  return result
}

function geometry(T, raw, base, [parent, mid, tag, count, [at], levels, tangent, arms], materials) {
  const offset = base + at
  const buffer = new Uint8Array(raw, offset, count * 20)
  const pos = new Float32Array(count * 3), uv = new Float32Array(count * 2)
  const xyz = new Uint32Array(pos.buffer), st = new Uint32Array(uv.buffer)
  // 从四个字节平面复原原始 Float32 位模式，避免量化使细小零件产生退化三角形。
  for (let a = 0; a < 5; a++) {
    const target = a < 3 ? xyz : st, stride = a < 3 ? 3 : 2, channel = a < 3 ? a : a - 3
    for (let j = 0; j < count; j++) {
      const i = a * count * 4 + j
      target[j * stride + channel] = buffer[i] | (buffer[i + count] << 8) |
        (buffer[i + count * 2] << 16) | (buffer[i + count * 3] << 24)
    }
  }
  const attributes = {
    position: new T.BufferAttribute(pos, 3),
    normal: new T.BufferAttribute(new Int16Array(raw, offset + count * 20, count * 3), 3, true),
    uv: new T.BufferAttribute(uv, 2),
    accessLight: new T.BufferAttribute(new Uint8Array(raw, offset + count * 26, count), 1, true)
  }
  if (tangent) attributes.tangent = new T.BufferAttribute(new Int16Array(raw, base + tangent[0], count * 4), 4, true)
  const variants = new Map(), Index = count > 65535 ? Uint32Array : Uint16Array
  const lod = levels.map(([start, bytes]) => {
    const key = start + '/' + bytes
    if (!variants.has(key)) {
      const g = new T.BufferGeometry()
      for (const [name, attribute] of Object.entries(attributes)) g.setAttribute(name, attribute)
      g.setIndex(new T.BufferAttribute(new Index(raw, base + start, bytes / Index.BYTES_PER_ELEMENT), 1))
      g.computeBoundingBox()
      g.computeBoundingSphere()
      variants.set(key, g)
    }
    return variants.get(key)
  })
  return {parent, tag, material: materials[mid], lod, arms}
}

export async function unpack(T, options) {
  const {renderer, progress = () => {}} = options
  const bytes = decode64('A526_PACKED_DATA')
  progress(.18)
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  const raw = await new Response(stream).arrayBuffer()
  const length = new DataView(raw).getUint32(0, true)
  const base = (length + 7) & ~3
  const data = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, length)))
  const loader = new T.TextureLoader()
  const anisotropy = Math.min(12, renderer?.capabilities.getMaxAnisotropy() || 4)
  let done = 0
  progress(.36)
  const textures = await Promise.all(data.maps.map(async ([offset, size]) => {
    const url = URL.createObjectURL(new Blob([new Uint8Array(raw, base + offset, size)], {type: 'image/webp'}))
    try {
      const tex = await loader.loadAsync(url)
      tex.flipY = false
      tex.anisotropy = anisotropy
      tex.wrapS = tex.wrapT = T.RepeatWrapping
      progress(.36 + .31 * ++done / data.maps.length)
      return tex
    } finally { URL.revokeObjectURL(url) }
  }))
  const aa = !!renderer?.getContext().getContextAttributes().antialias
  const materials = data.materials.map(spec => finish(T, spec, textures, data, aa))
  const parts = data.parts.map(row => geometry(T, raw, base, row, materials))
  progress(.78)
  return {
    data, parts,
    dispose() {
      for (const part of parts) for (const g of new Set(part.lod)) g.dispose()
      for (const m of materials) m.dispose()
      for (const t of textures) t.dispose()
    }
  }
}
