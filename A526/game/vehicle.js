// Codex · 2026-12-26。复用项目 W17/SF26 的本地坐标及车辆状态接口。
import {unpack} from './decoder.js'
import {makeDisplay} from './display.js'

export const key = 'a526'
export const driver = Object.freeze({number: 10, first: 'Pierre', last: 'Gasly', code: 'GAS'})
// 沿用主游戏 additions 和 gpModels 的注册行，轮轴和方向盘纵向坐标采用宿主的车头为正惯例。
export const spec = Object.freeze([key, 'alpine_a526_10', 'ALPINE • A526  10', 2026, 1.7, -1.7, 1, .662, .601])
export const team = Object.freeze(['Alpine A526 · 10', 2026, '#ff548f'])
export const controls = Object.freeze({
  DialSTRAT: 4, DialHPP: 2, DialMultifunction: 1, DialEXIT: 3, DialHS: 4,
  ThumbENTRY: 4, ThumbMID: 4, ThumbBSHAPE: 4, ThumbTORQUE: 9
})
const rad = Math.PI / 180
const clamp = (x, a, b) => Math.max(a, Math.min(b, x))
const finite = (x, fallback = 0) => Number.isFinite(x) ? x : fallback
const unit = x => clamp(finite(x), 0, 1)
const pulse = t => t < 0 || t >= .225 ? 0 : Math.min(1, t / .045, (.225 - t) / .128)
const neutral = {
  steer: 0, roll: 0, aero: 0, service: 0, up: 0, down: 0, clutch: 0, brake: 0, throttle: 0,
  speed: 0, rpm: 0, gear: 0, started: false, energy: 4, lap: 1, position: 1, lapTime: 0,
  balance: 55.5, delta: 0, strat: 4, hpp: 2, boost: 0
}

// 复用 W17 的左右镜交替刷新方式，眼点及场景从接入方传入。
function rearViews(T, surfaces, options, detail) {
  const {renderer, scene} = options
  const camera = new T.PerspectiveCamera(28, 2.99, .19, 1200)
  const point = new T.Vector3(), eye = new T.Vector3(), ray = new T.Vector3(), axis = new T.Vector3()
  const bg = new T.Color(0x203149)
  let frames = 0, next = 0, enabled = false
  const mirrors = surfaces.map(surface => {
    const center = surface.geometry.boundingBox.getCenter(new T.Vector3())
    const normals = surface.geometry.getAttribute('normal'), normal = new T.Vector3()
    for (let i = 0; i < normals.count; i++) normal.add(point.fromBufferAttribute(normals, i))
    normal.normalize()
    // 以驾驶位和镜面中心夹角调节镜片。默认同时看到后轮外缘与相邻车道。
    const incoming = center.clone().sub(new T.Vector3(0, .796, -.14)).normalize()
    const desired = new T.Vector3(Math.sign(center.x) * .22, -.085, 1).normalize()
    normal.lerp(desired.sub(incoming).normalize(), .91).normalize()
    const rt = new T.WebGLRenderTarget(384, 128, {
      type: renderer?.extensions.has('EXT_color_buffer_float') ? T.HalfFloatType : T.UnsignedByteType
    })
    // 镜片顶端的原始 UV 为零。离屏缓冲纵向恢复，再横向镜像。
    rt.texture.repeat.set(-1, -1)
    rt.texture.offset.set(1, 1)
    const feed = new T.MeshBasicMaterial({map: rt.texture, side: T.DoubleSide})
    return {surface, chrome: surface.material, feed, rt, center, normal}
  })
  function refresh(active, force = false, cycle = 2, defer = false) {
    const view = options.getCamera?.() || options.camera
    active = !!(active && renderer && scene && view && mirrors.length)
    if (enabled !== active) {
      for (const m of mirrors) m.surface.material = active ? m.feed : m.chrome
      force = true
      enabled = active
    }
    if (!active || !force && (defer || ++frames % Math.max(1, cycle))) return false
    const prior = renderer.getRenderTarget(), shadows = renderer.shadowMap.needsUpdate, saved = scene.background
    if (saved === null) scene.background = bg
    view.getWorldPosition(eye)
    renderer.shadowMap.needsUpdate = false
    for (const m of mirrors) m.surface.visible = false
    detail(true)
    try {
      for (const [i, m] of mirrors.entries()) {
        if (!force && i !== next) continue
        m.surface.updateWorldMatrix(true, false)
        const matrix = m.surface.matrixWorld
        camera.position.copy(m.center).applyMatrix4(matrix)
        camera.up.set(0, 1, 0).transformDirection(matrix)
        axis.copy(m.normal).transformDirection(matrix)
        ray.subVectors(camera.position, eye).normalize().reflect(axis)
        camera.lookAt(point.copy(camera.position).addScaledVector(ray, 6))
        renderer.setRenderTarget(m.rt)
        renderer.render(scene, camera)
      }
      next = (next + 1) % mirrors.length
    } finally {
      for (const m of mirrors) m.surface.visible = true
      detail(false)
      scene.background = saved
      renderer.shadowMap.needsUpdate = shadows
      renderer.setRenderTarget(prior)
    }
    return true
  }
  refresh.dispose = () => mirrors.forEach(m => { m.rt.dispose(); m.feed.dispose() })
  return refresh
}

// 绑定点来自 GLB 节点。只复制本车会形变的悬挂顶点，三档索引共用同一组动态属性。
function suspension(T, source, arms, wheels, owned) {
  const rest = source[2].attributes
  const attrs = Object.fromEntries(Object.entries(rest).map(([k, v]) => [k, v.clone()]))
  if (arms[0].hose) {
    // 管壁三角形小于有符号定点法线的量化间隔，逐面累加时保留浮点精度。
    attrs.normal = new T.BufferAttribute(Float32Array.from(rest.normal.array, x => x / 32767), 3)
  }
  const variants = new Map()
  const p = rest.position.array, n = rest.normal.array, t = rest.tangent?.array
  const pos = attrs.position.array, normal = attrs.normal.array, tangent = attrs.tangent?.array
  const dirty = [attrs.position, attrs.normal, attrs.tangent].filter(Boolean)
  dirty.forEach(a => a.setUsage(T.DynamicDrawUsage))
  const weight = new Float32Array(rest.position.count)
  const gradient = new Float32Array(rest.position.count * 3)
  const inverseTurn = new T.Quaternion(), shift = new T.Vector3(), point = new T.Vector3()
  let margin = .09
  const links = arms.map(({start, count, corner, pin, anchor, release, hose}) => {
    const wheel = wheels.find(w => w.corner === corner)
    const end = start + count
    if (hose) {
      margin = .19
      return {wheel, start, end, hose}
    }
    const [x, y, z] = anchor
    const q = new T.Vector3(...pin).sub(new T.Vector3(...anchor))
    q.divideScalar(q.lengthSq())
    const joint = new T.Vector3(...pin)
    const offset = joint.clone().sub(wheel.rest)
    margin = Math.max(margin, .09 + .4 * offset.length())
    for (let j = start; j < end; j++) {
      const k = j * 3
      const u = unit((p[k] - x) * q.x + (p[k + 1] - y) * q.y + (p[k + 2] - z) * q.z)
      let fade = 1, derivative = 0
      if (release) {
        // 液压接头附近平滑卸除编织软管的变形，保持固定接口位置。
        const [x0, x1] = release
        const g = unit((x1 - Math.abs(p[k])) / (x1 - x0))
        fade = g * g * (3 - 2 * g)
        derivative = -6 * g * (1 - g) * Math.sign(p[k]) / (x1 - x0)
      }
      weight[j] = u * fade
      const slope = u > 0 && u < 1 ? fade : 0
      gradient[k] = q.x * slope + u * derivative
      gradient[k + 1] = q.y * slope
      gradient[k + 2] = q.z * slope
    }
    return {wheel, start, end, joint, offset}
  })
  const lod = source.map(src => {
    if (!variants.has(src)) {
      const g = new T.BufferGeometry()
      for (const [name, attribute] of Object.entries(attrs)) g.setAttribute(name, attribute)
      g.setIndex(src.index.clone())
      g.boundingBox = src.boundingBox.clone().expandByScalar(margin)
      g.boundingSphere = src.boundingSphere.clone()
      g.boundingSphere.radius += margin
      owned.add(g)
      variants.set(src, g)
    }
    return variants.get(src)
  })
  function deform() {
    for (const {wheel, start, end, joint, offset, hose} of links) {
      const {position, quaternion} = wheel.pivot
      if (hose) {
        // 短软管在转向节局部坐标系内。UV 的 U 值给出随轮端移动的比例，车身侧压接头保持固定。
        inverseTurn.copy(quaternion).invert()
        for (let j = start; j < end; j++) {
          const u = rest.uv.getX(j)
          point.fromArray(p, j * 3)
          shift.copy(point).add(wheel.rest).sub(position).applyQuaternion(inverseTurn)
          shift.lerp(point, u).toArray(pos, j * 3)
        }
        continue
      }
      shift.copy(offset).applyQuaternion(quaternion).add(position).sub(joint)
      const {x: dx, y: dy, z: dz} = shift
      for (let j = start; j < end; j++) {
        const u = weight[j], i = j * 3, h = j * 4
        if (!u) continue
        pos[i] = p[i] + dx * u
        pos[i + 1] = p[i + 1] + dy * u
        pos[i + 2] = p[i + 2] + dz * u
        if (u === 1) continue
        // 中间段使用形变梯度的逆转置更新法线，同步更新碳纤维纹路的切线。
        const qx = gradient[i], qy = gradient[i + 1], qz = gradient[i + 2]
        const det = 1 + qx * dx + qy * dy + qz * dz
        const proj = (n[i] * dx + n[i + 1] * dy + n[i + 2] * dz) / (Math.abs(det) > 1e-7 ? det : 1e-7)
        const nx = n[i] - qx * proj, ny = n[i + 1] - qy * proj, nz = n[i + 2] - qz * proj
        const sn = 32767 / Math.sqrt(nx * nx + ny * ny + nz * nz || 1)
        normal[i] = Math.round(nx * sn)
        normal[i + 1] = Math.round(ny * sn)
        normal[i + 2] = Math.round(nz * sn)
        if (t) {
          const projT = qx * t[h] + qy * t[h + 1] + qz * t[h + 2]
          const tx = t[h] + dx * projT, ty = t[h + 1] + dy * projT, tz = t[h + 2] + dz * projT
          const st = 32767 / Math.sqrt(tx * tx + ty * ty + tz * tz || 1)
          tangent[h] = Math.round(tx * st)
          tangent[h + 1] = Math.round(ty * st)
          tangent[h + 2] = Math.round(tz * st)
        }
      }
    }
    if (links[0].hose) lod[2].computeVertexNormals()
    dirty.forEach(a => { a.needsUpdate = true })
  }
  return {lod, deform}
}

function assemble(T, pack, create, config, options) {
  const {remote = false, gameNames = true} = config
  const level = clamp(Math.round(finite(config.level, remote ? 0 : 1)), 0, 2)
  const {data, parts} = pack
  const model = data.meta
  const rig = Object.create(null), items = [], lamps = [], rain = [], mirrors = [], links = []
  const owned = new Set()
  let root, lcd, glass, darkLed
  const ledMeshes = []
  for (const [name, [parent, xyz, rotation, scale]] of Object.entries(data.groups)) {
    const node = new T.Group()
    rig[name] = node
    node.name = name
    node.position.fromArray(xyz)
    if (rotation) node.quaternion.fromArray(rotation)
    if (scale) node.scale.fromArray(scale)
    if (parent) rig[parent].add(node)
    else root = node
  }
  const body = rig.Chassis
  const eye = model.cameras?.Pilot?.position || [0, .796, -.16]
  const wheels = ['FL', 'FR', 'RL', 'RR'].map(corner => {
    const pivot = rig['King' + corner]
    const spin = rig['Spin' + corner]
    const carrier = rig['Carrier' + corner]
    // 主游戏维修组按 Spin 名称拆轮。rig 的键保留 Blender 真实的父子转轴。
    if (gameNames) {
      spin.name = 'Rotor' + corner
      carrier.name = 'Spin' + corner
    }
    return {corner, pivot, spin, carrier, turn: 0, rest: pivot.position.clone(), offset: carrier.position.clone()}
  })
  const axes = Object.entries(model.hinges).map(([name, h]) => {
    const group = rig[name]
    if (!group) throw new Error('未找到活动轴 ' + name)
    return {group, rest: group.quaternion.clone(), axis: new T.Vector3(...h.axis).normalize(), angle: h.degrees * rad}
  })
  let moveRam
  if (rig.RamRod) {
    // 活塞耳轴与翼片销共享一个运动点。由两铰点间的实时向量反求缸筒仰角和活塞伸缩量。
    const {RearFlap: flap, RearRam: ram} = model.hinges
    const pin = new T.Vector3(...ram.pin)
    const base = new T.Vector3(...ram.pivot)
    const pivot = new T.Vector3(...flap.pivot)
    const axis = new T.Vector3(...flap.axis).normalize()
    const rest = pin.clone().sub(base), offset = pin.clone().sub(pivot)
    const vector = new T.Vector3()
    const distance = rest.length(), angle = Math.atan2(rest.y, rest.z)
    moveRam = aero => {
      vector.copy(offset).applyAxisAngle(axis, flap.degrees * rad * aero).add(pivot).sub(base)
      rig.RearRam.rotation.x = angle - Math.atan2(vector.y, vector.z)
      rig.RamRod.position.copy(rest).multiplyScalar(vector.length() / distance - 1)
    }
  }
  const dials = Object.entries(controls).filter(([name]) => rig[name]).map(([name, zero]) => {
    const obj = rig[name]
    const thumb = name.startsWith('Thumb')
    const side = name === 'ThumbENTRY' ? -1 : name === 'ThumbMID' ? 1 : 0
    const angle = side * 28.5 * rad
    const axis = !thumb ? new T.Vector3(0, 0, 1) :
      side ? new T.Vector3(-Math.sin(angle), Math.cos(angle), 0) : new T.Vector3(1, 0, 0)
    return {name, obj, zero, axis, rest: obj.quaternion.clone(), count: thumb ? 10 : 14, step: thumb ? Math.PI / 5 : Math.PI / 7}
  })
  const screen = remote ? null : makeDisplay(T)
  const buttonRest = rig.AeroButton?.position.clone()
  const restRot = Object.fromEntries(Object.entries(rig).map(([k, obj]) => [k, obj.rotation.clone()]))
  function localMaterial(material) {
    const m = material.clone()
    m.onBeforeCompile = material.onBeforeCompile
    m.customProgramCacheKey = material.customProgramCacheKey
    owned.add(m)
    return m
  }
  for (const {parent, tag, material, lod: source, arms} of parts) {
    const flex = arms?.length ? suspension(T, source, arms, wheels, owned) : null
    const lod = flex ? flex.lod : source
    let m = material
    if (tag === 'LCD' && screen) m = screen.mat
    if (/^Shift\d\d$/.test(tag)) {
      const idx = +tag.slice(5) - 1
      m = localMaterial(material)
      m.emissive.set(idx < 5 ? 0x32ff74 : idx < 10 ? 0xff2135 : 0x2455ff)
      m.color.copy(m.emissive).multiplyScalar(.044)
      lamps[idx] = m
    }
    if (m.name === 'Rain LED') {
      m = localMaterial(material)
      rain.push(m)
    }
    const item = new T.Mesh(lod[level], m)
    if (flex) {
      links.push(flex)
      item.userData.anchors = arms
    }
    if (tag === 'LCD') lcd = item
    if (/^Shift\d\d$/.test(tag)) ledMeshes.push({item, m})
    item.name = tag || parent + ' · ' + m.name
    item.castShadow = !m.alphaTest && !/^(Mirror|Shift|LCD)/.test(tag) && !m.transparent
    item.receiveShadow = true
    if (tag.startsWith('Mirror')) mirrors.push(item)
    rig[parent].add(item)
    items.push({item, lod})
  }
  let currentLevel = level, normalLevel = level, disposed = false
  let gear = 0, up = 1, down = 1, lastLCD = -1
  const state = {...neutral}
  const tilt = new T.Quaternion()
  const unroll = new T.Quaternion(), bodyFrame = new T.Matrix4()
  body.updateMatrix()
  const neutralFrame = body.matrix.clone(), neutralTilt = body.quaternion.clone()
  let lastSteer = 0, lastPitch = body.rotation.x, lastRoll = body.rotation.z, lastHeight = body.position.y

  function displayPower(on = true) {
    if (!screen || !lcd) return
    if (!on && !glass) {
      // 实车熄屏近景保留面板几何和镜面反射，切换机位后恢复原 LCD 与转速灯状态。
      glass = new T.MeshPhysicalMaterial({name: '熄屏玻璃', color: 0x080b14, side: T.DoubleSide,
        metalness: .05, roughness: .205, clearcoat: .68, clearcoatRoughness: .145})
      darkLed = new T.MeshStandardMaterial({name: '熄灭指示灯', color: 0x25252b, roughness: .28, side: T.DoubleSide})
      owned.add(glass)
      owned.add(darkLed)
    }
    lcd.material = on ? screen.mat : glass
    for (const {item, m} of ledMeshes) item.material = on ? m : darkLed
  }

  function pick(index) {
    if (index === currentLevel) return
    currentLevel = index
    for (const {item, lod} of items) item.geometry = lod[currentLevel]
  }
  function select(index) {
    normalLevel = clamp(Math.round(finite(index, level)), 0, 2)
    pick(normalLevel)
  }
  function reflectionDetail(on) { pick(on ? 0 : normalLevel) }
  const rear = remote ? null : rearViews(T, mirrors, options, reflectionDetail)

  function animate(angle, aero, release, right, left, clutch, brake, throttle) {
    const tangent = Math.tan(angle)
    const flexing = lastSteer !== angle || lastPitch !== body.rotation.x ||
      lastRoll !== body.rotation.z || lastHeight !== body.position.y
    if (flexing) {
      // King 位于 Chassis 下。补偿车身俯仰、横滚和悬架行程，以根节点为基准保持四轮接地。
      body.updateMatrix()
      bodyFrame.copy(body.matrix).invert().multiply(neutralFrame)
      unroll.copy(body.quaternion).invert().multiply(neutralTilt)
    }
    for (const w of wheels) {
      w.carrier.position.x = w.offset.x + Math.sign(w.rest.x) * .69 * release
      if (!flexing) continue
      const turn = w.corner[0] === 'F' ? Math.atan(tangent / (1 - w.rest.x * tangent / model.wheelbase)) : 0
      w.turn = turn
      w.pivot.rotation.set(0, -turn, 0)
      w.pivot.position.copy(w.rest)
      if (w.pivot.parent === body) {
        w.pivot.position.applyMatrix4(bodyFrame)
        w.pivot.quaternion.premultiply(unroll)
      }
    }
    if (flexing) {
      for (const link of links) link.deform()
      lastSteer = angle
      lastPitch = body.rotation.x
      lastRoll = body.rotation.z
      lastHeight = body.position.y
    }
    rig.Rack.rotation.z = restRot.Rack.z - 1.4 * Math.atan(6.57 * angle)
    for (const joint of axes) {
      tilt.setFromAxisAngle(joint.axis, aero * joint.angle)
      joint.group.quaternion.copy(joint.rest).multiply(tilt)
    }
    moveRam?.(aero)
    if (rig.AeroButton) rig.AeroButton.position.z = buttonRest.z - .0016 * aero
    if (rig.AeroLink) rig.AeroLink.rotation.x = restRot.AeroLink.x + .0815 * aero
    if (rig.PaddleL) rig.PaddleL.rotation.y = restRot.PaddleL.y + .145 * left
    if (rig.PaddleR) rig.PaddleR.rotation.y = restRot.PaddleR.y - .145 * right
    if (rig.ClutchL) rig.ClutchL.rotation.y = restRot.ClutchL.y + .145 * clutch
    if (rig.ClutchR) rig.ClutchR.rotation.y = restRot.ClutchR.y - .145 * clutch
    if (rig.PedalL) rig.PedalL.rotation.x = restRot.PedalL.x - .089 * brake
    if (rig.PedalR) rig.PedalR.rotation.x = restRot.PedalR.x - .079 * throttle
    for (const m of rain) m.emissiveIntensity = 1.24 + 6.7 * brake
  }

  function instruments(s) {
    const rpm = finite(s.rpm)
    for (const dial of dials) {
      const setting = dial.name === 'DialSTRAT' ? s.strat : dial.name === 'DialHPP' ? s.hpp : s.selectors?.[dial.name]
      const tick = clamp(Math.round(finite(setting, dial.zero)), 1, dial.count)
      tilt.setFromAxisAngle(dial.axis, (dial.zero - tick) * dial.step)
      dial.obj.quaternion.copy(dial.rest).multiply(tilt)
    }
    for (let i = 0; i < lamps.length; i++) {
      if (lamps[i]) lamps[i].emissiveIntensity = rpm > 9000 + 200 * i ? 2.51 : .018
    }
    if (screen) {
      state.rpm = clamp(rpm, 0, 25000)
      state.gear = clamp(Math.round(finite(s.gear)), -1, 8)
      state.started = s.started ?? state.gear !== 0
      state.speed = finite(s.speed)
      state.energy = clamp(finite(s.energy, 4), 0, 4)
      state.lap = Math.max(0, Math.round(finite(s.lap, 1)))
      state.lapTime = finite(s.lapTime)
      state.position = Math.round(finite(s.position, 1))
      state.balance = finite(s.balance, 55.5)
      state.hpp = clamp(Math.round(finite(s.hpp, 2)), 1, 14)
      state.strat = clamp(Math.round(finite(s.strat, 4)), 1, 14)
      state.delta = finite(s.delta)
      state.boost = finite(s.boost)
      state.drs = unit(s.drs ?? s.aero)
      state.pit = s.pit
      screen.draw(state)
    }
  }

  function setPose(pose = {}) {
    body.position.y = data.groups.Chassis[1][1]
    body.rotation.copy(restRot.Chassis)
    animate(clamp(finite(pose.steer), -18, 18) * rad, unit(pose.aero), unit(pose.service),
      unit(pose.up), unit(pose.down), unit(pose.clutch), unit(pose.brake), unit(pose.throttle))
    for (const w of wheels) w.spin.rotation.x = -finite(pose.roll) * rad
    instruments(pose)
  }

  function update(dt, s = {}, t = 0) {
    if (disposed) return
    dt = clamp(finite(dt), 0, .25)
    body.rotation.x = restRot.Chassis.x + clamp(finite(s.pitch), -.014, .013)
    body.rotation.z = restRot.Chassis.z + clamp(finite(s.roll), -.022, .022)
    body.position.y = data.groups.Chassis[1][1] + clamp(finite(s.heave), -.017, .024)
    const change = Number.isFinite(s.gear) && s.gear !== gear
    if (change) {
      if (s.gear > gear) up = 0
      else down = 0
      gear = s.gear
    }
    up += dt
    down += dt
    animate(clamp(finite(s.steer), -18 * rad, 18 * rad), unit(s.drs), unit(s.service),
      pulse(up), pulse(down), unit(s.clutch), unit(s.brake), unit(s.throttle))
    for (const w of wheels) {
      const x = w.rest.x
      const surfaceSpeed = (finite(s.speed) - x * finite(s.yawRate)) / Math.cos(w.turn)
      const slip = w.corner[0] === 'F' ? 1 : (1 - unit(s.handbrake)) * (1 + .13 * unit(s.wheelspin))
      const radius = model.wheels?.[w.corner]?.[1] || .35792
      w.spin.rotation.x = (w.spin.rotation.x - dt * surfaceSpeed * slip / radius) % (2 * Math.PI)
    }
    if (change || t <= lastLCD || t - lastLCD >= .04) {
      lastLCD = t
      instruments(s)
    }
  }

  setPose(neutral)
  return {
    root, body, rig, wheels, lamps, mirrors: rear, mirrorSurfaces: mirrors,
    display: screen, modelKey: key, eyeY: eye[1], eyeZ: eye[2],
    ready: true, setPose, select, update, displayPower, counts: data.triangles,
    get mode() { return currentLevel },
    reflectionDetail,
    opponent() { return create({remote: true, gameNames}) },
    dispose() {
      if (disposed) return
      disposed = true
      this.ready = false
      root.removeFromParent()
      screen?.dispose()
      rear?.dispose()
      for (const m of owned) m.dispose()
    }
  }
}

export async function load(THREE, options = {}) {
  const pack = await unpack(THREE, options)
  const active = new Set()
  let disposed = false
  function create(config = {}) {
    if (disposed) throw new Error('赛车资源已释放，请重新加载。')
    const car = assemble(THREE, pack, create, config, options)
    const dispose = car.dispose.bind(car)
    car.dispose = () => { active.delete(car); dispose() }
    active.add(car)
    return car
  }
  const {data} = pack
  const [lo, hi] = data.bounds
  const {FL, FR, RL, RR} = data.meta.wheels
  const frontHalfTrack = (FR[0] - FL[0]) / 2
  const rearHalfTrack = (RR[0] - RL[0]) / 2
  const chassis = Object.freeze({
    wheelbase: data.meta.wheelbase, front: -FL[2], frontHalfTrack, rearHalfTrack,
    halfTrack: (frontHalfTrack + rearHalfTrack) / 2,
    halfLength: (hi[2] - lo[2]) / 2, halfWidth: (hi[0] - lo[0]) / 2, offset: -(hi[2] + lo[2]) / 2,
    steerLimit: Math.PI / 10
  })
  return {
    create, model: data.meta, triangles: data.triangles, bounds: data.bounds, source: data.source, chassis,
    credits: data.credits, size: data.vertexCount, batches: data.parts.length, maps: data.count,
    dispose() {
      if (disposed) return
      for (const car of active) car.dispose()
      pack.dispose()
      disposed = true
    }
  }
}
