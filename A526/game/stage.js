// Codex · 2026-12-26。使用 R26 展厅的预过滤反射、局部接触阴影和 Three.js 平面反射器。
import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'

const studio = [
  {wall: 0x1b2939, soft: 0xe3f6ff, left: 0x72e4ff, right: 0x67c9ff, back: 0xe5f3ff,
    key: 0xe7f8ff, rim: 0x81e2ff, fill: 0x9fb5c8, exposure: 1.04, power: .74},
  {wall: 0x24282f, soft: 0xf4f5ff, left: 0xf3f8ff, right: 0xeaf6ff, back: 0xfff0e2,
    key: 0xf5f6ff, rim: 0xfff8f0, fill: 0xa4a9b1, exposure: .97, power: .7},
  {wall: 0x281a37, soft: 0xf4defe, left: 0xf657ce, right: 0x76cbff, back: 0xff8de1,
    key: 0xf2e2ff, rim: 0xff79cf, fill: 0x9594ce, exposure: 1.05, power: .75}
]

function reflectionMap(renderer, palette) {
  const room = new T.Scene()
  room.background = new T.Color(palette.wall)
  const plane = new T.PlaneGeometry(1, 1)
  function card(pos, width, height, energy, color, target = [0, .42, -.24]) {
    const m = new T.MeshBasicMaterial({side: T.DoubleSide, color: new T.Color(color).multiplyScalar(energy)})
    const panel = new T.Mesh(plane, m)
    panel.position.fromArray(pos)
    panel.lookAt(...target)
    panel.scale.set(width, height, 1)
    room.add(panel)
  }
  card([0, 5, 0], 3.7, 7.8, 2.58, palette.soft)
  card([-3.9, 3.4, -.42], 7.9, .86, 8.2, palette.soft)
  card([-4, 2.51, -.42], 7.9, .16, 5.2, palette.left)
  card([-4, 1.3, .24], 8.3, .38, 5.1, palette.left)
  card([3.86, 2.17, .41], 7.54, .59, 9.4, palette.right)
  card([3.92, 2.91, .41], 7.54, .23, 5.4, palette.soft)
  for (const side of [-1, 1]) {
    const tint = side > 0 ? palette.right : palette.left
    card([side * 4.1, .37, 0], 6.3, .78, 1.23, tint)
    card([side * 1.56, 4.7, -.55], 1.22, 7.85, 3.16, tint)
    for (let n = -2; n <= 2; n++) {
      card([side * 2.86, 4.34, n * 1.46], .13, 1.18, 11.8, palette.soft)
    }
  }
  card([2.77, .52, -2.6], .35, 2.3, 3.27, palette.right)
  card([-2.77, .59, -2.6], .31, 2.8, 3.72, palette.left)
  card([.4, 1.57, 4.91], 5.26, .6, 8.71, palette.back)
  card([-.26, 1.79, -4.46], 4.53, .63, 6.21, palette.soft)
  card([.26, .39, -4.6], 4.7, .21, 2.2, palette.soft)
  card([0, -2.6, 0], 10, 12, .35, 0x38425b)
  const gen = new T.PMREMGenerator(renderer)
  const result = gen.fromScene(room, .005, .1, 30, {size: 256})
  gen.dispose()
  plane.dispose()
  room.children.forEach(o => o.material.dispose())
  return result
}

function contactLayer() {
  const c = document.createElement('canvas')
  c.width = 1024
  c.height = 2048
  const g = c.getContext('2d')
  const scale = 216
  function falloff(x, z, rx, rz, power, angle = 0) {
    g.save()
    g.translate(c.width / 2 + scale * x, c.height / 2 + scale * z)
    g.rotate(angle)
    g.scale(scale * rx, scale * rz)
    const fade = g.createRadialGradient(0, 0, .05, 0, 0, 1)
    fade.addColorStop(0, 'rgba(0,0,0,' + power + ')')
    fade.addColorStop(.54, 'rgba(0,0,0,' + power * .49 + ')')
    fade.addColorStop(1, 'transparent')
    g.fillStyle = fade
    g.fillRect(-1, -1, 2, 2)
    g.restore()
  }
  const center = new T.Vector3()
  function draw(wheels) {
    g.clearRect(0, 0, c.width, c.height)
    falloff(0, -.09, 1.78, 3.8, .65)
    falloff(0, .34, 1.11, 2.3, .98)
    falloff(0, -.06, 1.18, 1.45, 1)
    falloff(0, -2.54, 1.34, .66, .92)
    falloff(0, -2.7, 1.12, .34, .79)
    falloff(0, -1.5, .58, 1.61, .53)
    for (const wheel of wheels || []) {
      if (!wheel.carrier.visible) continue
      const {x, z} = wheel.carrier.getWorldPosition(center)
      const angle = -wheel.pivot.rotation.y
      falloff(x, z, .49, .51, .92, angle)
      falloff(x, z, wheel.corner.startsWith('F') ? .303 : .344, .22, 1, angle)
      falloff(x, z, .25, .1, 1, angle)
    }
  }
  draw()
  const map = new T.CanvasTexture(c)
  const item = new T.Mesh(new T.PlaneGeometry(c.width / scale, c.height / scale),
    new T.MeshBasicMaterial({map, transparent: true, depthWrite: false, toneMapped: false}))
  item.rotation.x = -Math.PI / 2
  item.position.y = -.0004
  item.renderOrder = 3
  item.userData.adjust = wheels => { draw(wheels); map.needsUpdate = true }
  return item
}

function reflectFloor(quality) {
  // 反射随视角更新，粗糙混凝土使用多个 mip 级别的加权采样。
  const shader = {
    uniforms: {...Reflector.ReflectorShader.uniforms, gain: {value: .29}},
    vertexShader: Reflector.ReflectorShader.vertexShader,
    fragmentShader: [
      'uniform sampler2D tDiffuse;',
      'uniform float gain;',
      'varying vec4 vUv;',
      'void main() {',
      '  vec2 p = vUv.xy / vUv.w;',
      '  float scale = .82 + 1.56 * smoothstep(.06,.33,abs(p.y-.5));',
      '  vec4 base = textureLod(tDiffuse,p,scale+1.8) * .47;',
      '  base += textureLod(tDiffuse,p,scale+.7) * .19;',
      '  base += textureLod(tDiffuse,p,scale+2.7) * .34;',
      '  base.rgb /= max(base.a, .012);',
      '  base.a *= gain * smoothstep(.02,.44,p.y);',
      '  gl_FragColor = base;',
      '  #include <tonemapping_fragment>',
      '  #include <colorspace_fragment>',
      '}'
    ].join('\n')
  }
  const item = new Reflector(new T.PlaneGeometry(36, 36), {
    textureWidth: quality ? 1024 : 512, textureHeight: quality ? 768 : 384,
    multisample: 0, clipBias: .00002, shader
  })
  const rt = item.getRenderTarget()
  rt.texture.generateMipmaps = true
  rt.texture.minFilter = T.LinearMipmapLinearFilter
  item.material.transparent = true
  item.material.depthWrite = false
  item.rotation.x = -Math.PI / 2
  item.position.y = -.002
  item.renderOrder = 1
  return item
}

export function createStage(canvas) {
  const renderer = new T.WebGLRenderer({canvas, alpha: true, antialias: true, powerPreference: 'high-performance'})
  renderer.setClearColor(0x000000, 0)
  renderer.outputColorSpace = T.SRGBColorSpace
  renderer.toneMapping = T.NeutralToneMapping
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate = false
  const scene = new T.Scene()
  const key = new T.DirectionalLight(0xffffff, 1.67)
  key.castShadow = true
  key.shadow.mapSize.set(2048, 2048)
  Object.assign(key.shadow.camera, {left: -3.35, right: 3.35, bottom: -3.35, top: 3.35, near: .3, far: 14})
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.bias = -.00018
  key.shadow.normalBias = .00175
  key.position.set(-2.2, 6.4, -1.7)
  const rim = new T.DirectionalLight(0xffffff, 1.43)
  rim.position.set(1.9, 1.46, 3.6)
  const fill = new T.HemisphereLight(0xffffff, 0x5a6079, .62)
  const bounce = new T.DirectionalLight(0xfffaff, .3)
  const shadow = new T.Mesh(new T.PlaneGeometry(30, 30), new T.ShadowMaterial({opacity: .11, depthWrite: false}))
  shadow.position.y = -.001
  shadow.rotation.x = -Math.PI / 2
  shadow.receiveShadow = true
  shadow.renderOrder = 2
  const contact = contactLayer()
  const reflector = renderer.extensions.has('EXT_color_buffer_float') ? reflectFloor(innerWidth > 750) : null
  const floor = new T.Group()
  floor.add(shadow, contact)
  if (reflector) floor.add(reflector)
  scene.add(key, fill, rim, bounce, floor)
  const environments = []
  let exposure = 1
  function light(index) {
    const palette = studio[index]
    if (!environments[index]) environments[index] = reflectionMap(renderer, palette)
    scene.environment = environments[index].texture
    scene.environmentIntensity = palette.power
    exposure = palette.exposure
    key.color.set(palette.key)
    fill.color.set(palette.fill)
    rim.color.set(palette.rim)
    if (reflector) reflector.material.uniforms.gain.value = [.278, .19, .336][index]
    renderer.shadowMap.needsUpdate = true
  }
  light(0)
  function render(camera, car, low, shot) {
    const {key, full} = shot
    floor.visible = camera.position.y > .005 && !['Paddles', 'OnboardDetail'].includes(key)
    bounce.position.set(.23, .46, 1).applyQuaternion(camera.quaternion)
    bounce.intensity = ({Service: 1.82, Tray: 1.78, Diffuser: .86, Paddles: 1.59,
      Rim: .45, CentreLock: .65, Rear: .77, Panel: .55, Harness: .58, Profile: .84, Side: .68})[key] ?? .33
    // 特写对准内侧机械件及暗面，分别校准曝光，避免让亮部车漆整体过曝。
    renderer.toneMappingExposure = exposure * ({Service: 1.85, Tray: 1.43, Diffuser: 1.48, Paddles: 2.12,
      Rim: 1.24, CentreLock: 1.28, Rear: 1.26, Panel: 1.16, Pilot: 1.1, Harness: 1.24})[key] || exposure
    if (reflector) reflector.visible = full && floor.visible && !low && !shot.ortho && camera.position.y > .057
    car.select(low ? 1 : 2)
    car.mirrors(key === 'Pilot', !low, 1)
    renderer.render(scene, camera)
  }
  return {renderer, scene, light, render, contact: contact.userData.adjust}
}
