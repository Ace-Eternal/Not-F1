// Codex · 2026-12-26。使用 Blender 的 36 mm 横向画幅和本车测量值，视口改变时重新构图。
import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const descriptions = [
  ['Hero', '左前全景', [-5.17, 2.51, -7.64], [0, .45, -.28], 58],
  ['Side', '正侧面', [-21, .6, -.21], [0, .61, -.21], 126],
  ['Face', '车头', [0, .654, -7.7], [0, .587, -.66], 80],
  ['Aft', '右后全景', [4.2, 2.92, 5.83], [0, .55, -.02], 44],
  ['Rear', '正后方', [-.001, .55, 7.3], [0, .609, .85], 84],
  ['Plan', '俯视', [0, 24, -.24], [0, 0, -.24], 145],
  ['Blade', '鼻锥与前翼', [-1.4, 1.01, -3.81], [-.092, .33, -2.315], 44],
  ['Rim', '前轮', [-1.93, .573, -2.13], [-.827, .361, -1.695], 44],
  ['CentreLock', '中央锁母', [-1.607, .47, -1.938], [-.875, .361, -1.695], 66],
  ['Service', '拆轮 · 前制动', [-1.69, .542, -2.13], [-.792, .35, -1.686], 53],
  ['Pod', '侧箱进气口', [-2.32, 1.313, -2.41], [-.41, .516, -.278], 56],
  ['Shoulder', '座舱肩线', [-1.48, 1.18, .88], [-.213, .743, .06], 58],
  ['Cockpit', '驾驶舱', [-.531, 1.266, .154], [0, .527, -.431], 43],
  ['Pilot', '车手视角', [0, .796, -.16], [0, .621, -1.21], 17.6],
  ['Panel', '方向盘', [0, .73, -.241], [0, .601, -.662], 46],
  ['Paddles', '拨片', [.237, .52, -1.035], [0, .594, -.683], 44],
  ['Harness', '安全带', [-.107, 1.176, -.4], [0, .357, -.399], 44],
  ['Aero', '主动尾翼', [-1.828, 1.56, 3.432], [0, .784, 1.978], 51],
  ['Diffuser', '扩散器', [-1.44, .408, 3.879], [0, .27, 1.817], 46],
  ['Tray', '底板', [-2.6, -2.11, 3.34], [0, .188, .49], 32]
]

const detail = {
  SeatTop: '座舱俯视', OnboardDetail: '方向盘 · 熄屏', Dashboard: '液晶仪表',
  Section: '轮组分解', XMode: '直道模式'
}
const fitted = {
  Profile: '左侧', Collection: '高位', HeadOn: '正面', Studio: '低位', Pink: '粉雾',
  Gantry: '全景', Crown: '肩线', Halo: 'Halo', Nose: '前翼', Bow: '鼻锥',
  Wake: '尾翼', Ten: '车号', Airfoil: '翼面'
}
export const shots = []

export function setupShots(model) {
  const append = (key, title) => {
    const c = model.cameras?.[key]
    if (c?.position && c?.aim) descriptions.push([key, title, c.position, c.aim, c.lens])
  }
  for (const [key, title] of Object.entries(detail)) append(key, title)
  for (const [key, title] of Object.entries(fitted)) append(key, '发布 · ' + title)
  const keys = new Set(descriptions.map(row => row[0]))
  for (const key of Object.keys(model.cameras || {})) if (!keys.has(key)) append(key, key)
  shots.push(...descriptions.map(([key, title]) => ({key, title})))
}

function neutralCloud(car) {
  // 对高精度姿势采样，在窄屏或超宽屏上保证整车视角四轮可见。
  const cloud = []
  const root = car.root
  root.updateMatrixWorld(true)
  root.traverse(o => {
    if (!o.isMesh) return
    const positions = o.geometry.getAttribute('position')
    const wheel = car.wheels.find(w => w.carrier === o.parent)
    const extension = wheel ? .69 * Math.sign(wheel.rest.x) : 0
    const step = Math.max(1, Math.ceil(positions.count / 760))
    for (let i = 0; i < positions.count; i += step) {
      const p = new T.Vector3().fromBufferAttribute(positions, i).applyMatrix4(o.matrixWorld)
      if (extension) p.extension = extension
      cloud.push(p)
    }
  })
  return cloud
}

export function makeCameras(canvas, renderer, car, model, events) {
  const points = neutralCloud(car)
  const pieces = [], rack = new Set()
  car.root.traverse(o => { if (o.isMesh) pieces.push(o) })
  car.rig.Rack.traverse(o => rack.add(o))
  const cameras = descriptions.map(([key, title, position, aim, lens], index) => {
    const saved = model.cameras?.[key]
    const launch = Object.hasOwn(fitted, key)
    const full = index <= 5 || ['Tray', 'Section', 'Profile', 'Collection', 'HeadOn', 'Studio', 'Pink', 'Gantry'].includes(key)
    const ortho = saved?.ortho || 0
    const loc = new T.Vector3(...(saved?.position || position))
    const target = new T.Vector3(...(saved?.aim || aim))
    const up = key === 'Plan' ? new T.Vector3(1, 0, 0) : new T.Vector3(0, 1, 0)
    if (saved?.up && (ortho || launch || key === 'Harness' || Object.hasOwn(detail, key))) up.fromArray(saved.up)
    // 官方机位在照片拟合时采用一米朝向向量，把环绕支点移至车身附近，保持原始朝向。
    if (launch && full && target.distanceTo(loc) < 1.02) {
      const line = target.clone().sub(loc).normalize()
      target.copy(loc).addScaledVector(line, line.dot(new T.Vector3(0, .47, -.23).sub(loc)))
    }
    return {key, title, loc, target, up, lens: saved?.lens || lens, ortho, full, launch, aspect: saved?.aspect}
  })
  let shot, orbit, frame, extended, activated = false, portrait, index, service = 0
  const perspective = new T.PerspectiveCamera(34, 2, .008, 130)
  const orthographic = new T.OrthographicCamera(-1, 1, 1, -1, .008, 130)
  let camera = perspective
  const proxy = new T.PerspectiveCamera(34, 2, .008, 130)
  const temp = new T.Vector3()

  function resize() {
    if (!shot) return
    const w = canvas.clientWidth, h = canvas.clientHeight
    if (!w || !h) return
    const ratio = w / h
    if (portrait !== (ratio < .78)) {
      set(index)
      return
    }
    const clean = document.body.classList.contains('plain')
    const header = document.querySelector('header')
    const footer = document.querySelector('footer')
    const panel = document.getElementById('panel')
    const start = clean ? 0 : header.getBoundingClientRect().bottom
    let end = clean ? h : footer.getBoundingClientRect().top
    let extent = 1
    if (!clean && !panel.hidden) {
      const occupied = panel.getBoundingClientRect()
      if (occupied.width > w * .75) end = Math.min(end, occupied.top)
      else extent = Math.max(.4, occupied.left / w)
    }
    const y = (start + end) / (2 * h)
    const available = Math.max(.42, (end - start) / h)
    renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio, 1.65), 2.5, 2880 / Math.max(w, h)))
    renderer.setSize(w, h, false)
    let aperture, xShift = (1 - extent) / 2, yShift = .5 - y
    if (shot.launch && (ratio >= .94 || !shot.full)) {
      aperture = 36 / shot.lens / Math.min(ratio * extent, available * (shot.aspect || 1.5))
    } else if (shot.full) {
      const lerp = key => frame[key] + service * (extended[key] - frame[key])
      const width = lerp('width'), height = lerp('height'), cx = lerp('cx'), cy = lerp('cy')
      const fill = extent < 1 ? .89 : clean ? .89 : ratio < .95 ? .92 : .822
      aperture = Math.max(width / (ratio * fill * extent), height / (available * .87))
      xShift += cx / (ratio * aperture)
      yShift -= cy / aperture
    } else {
      const aspect = shot.key === 'Panel' ? 1.49 : Math.min(1.68, shot.aspect || 1.68)
      aperture = 36 / shot.lens / Math.min(ratio * extent * .97, available * aspect)
      if (shot.key === 'Pilot') aperture = Math.min(2.25, aperture)
      else aperture = Math.min(1.9, aperture)
    }
    if (shot.ortho) {
      // 工程正投影视图保留等距测量关系。隐藏界面后按原图幅宽度显示整车。
      if (clean && !portrait && !service && !frame.spinning) {
        aperture = shot.ortho / Math.min(ratio, shot.aspect)
        xShift = yShift = 0
      }
      camera.right = aperture * ratio / 2
      camera.left = -camera.right
      camera.top = aperture / 2
      camera.bottom = -camera.top
    } else {
      camera.aspect = ratio
      camera.fov = 2 * Math.atan(aperture / 2) * 180 / Math.PI
    }
    camera.setViewOffset(w, h, xShift * w, yShift * h, w, h)
    camera.updateProjectionMatrix()
    if (orbit) sync()
  }

  function sync() {
    if (shot.key === 'Pilot') {
      camera.position.copy(shot.loc)
      camera.quaternion.copy(proxy.quaternion)
      camera.zoom = shot.loc.distanceTo(shot.target) / proxy.position.distanceTo(shot.loc)
    }
    // 远距离车身传印与漆层间隔很小，近裁面跟随眼点缩放，避免争用深度精度。
    const isolated = ['Paddles', 'OnboardDetail'].includes(shot.key)
    camera.near = Math.max(.008, (camera.position.length() - 3.6) * .38,
      isolated ? .16 * camera.position.distanceTo(orbit.target) : 0)
    camera.updateProjectionMatrix()
    events.change()
  }

  function set(next) {
    if (activated) orbit.dispose()
    index = next
    portrait = canvas.clientWidth / canvas.clientHeight < .78
    shot = {...cameras[next]}
    camera = shot.ortho ? orthographic : perspective
    car.displayPower(shot.key !== 'OnboardDetail')
    // 拆轮近景移开轮组与碳纤维鼓罩。拨片采用拆件机位，避免车舱内壁挡住轮背。
    for (const wheel of car.wheels) wheel.carrier.visible = shot.key !== 'Service' || wheel.corner !== 'FL'
    for (const item of pieces) {
      item.visible = ['Paddles', 'OnboardDetail'].includes(shot.key) ? rack.has(item) && item.name !== 'ColumnShaft' :
        shot.key !== 'Service' || item.name !== 'BrakeCoverFL'
    }
    renderer.shadowMap.needsUpdate = true
    // 窄屏全景选用更高的机位，让鼻翼到尾翼沿屏幕长边展开。
    if (portrait) {
      if (shot.key === 'Hero') shot.loc = new T.Vector3(-1.62, 6.34, -7.16)
      if (shot.key === 'Aft') shot.loc = new T.Vector3(1.82, 5.98, 6.44)
      if (shot.key === 'Plan') shot.up = new T.Vector3(0, 0, 1)
    }
    const pilot = shot.key === 'Pilot'
    const target = pilot ? proxy : camera
    camera.zoom = 1
    target.up.copy(shot.up)
    target.position.copy(shot.loc)
    if (pilot) target.position.add(shot.loc).sub(shot.target)
    target.lookAt(pilot ? shot.loc : shot.target)
    target.updateMatrixWorld(true)
    function bounds(detach) {
      let left = Infinity, right = -Infinity, top = -Infinity, bottom = Infinity
      for (const p of points) {
        const local = temp.copy(p)
        if (detach && p.extension) local.x += p.extension
        local.applyMatrix4(target.matrixWorldInverse)
        const scale = shot.ortho ? 1 : -1 / local.z
        const u = local.x * scale, v = local.y * scale
        left = Math.min(left, u)
        right = Math.max(right, u)
        bottom = Math.min(bottom, v)
        top = Math.max(top, v)
      }
      return {width: right - left, height: top - bottom, cx: (left + right) / 2, cy: (top + bottom) / 2}
    }
    if (shot.full) {
      frame = bounds(false)
      extended = bounds(true)
    }
    orbit = new OrbitControls(target, canvas)
    orbit.target.copy(pilot ? shot.loc : shot.target)
    orbit.minDistance = pilot ? .47 : .053
    orbit.maxDistance = pilot ? 1.39 : 43
    orbit.minZoom = .3
    orbit.maxZoom = 70
    orbit.enablePan = !pilot
    orbit.zoomToCursor = !pilot
    orbit.zoomSpeed = 1
    orbit.rotateSpeed = pilot ? -.32 : .56
    if (pilot) {
      orbit.minPolarAngle = .94
      orbit.maxPolarAngle = 2.02
      orbit.minAzimuthAngle = -1.2
      orbit.maxAzimuthAngle = 1.2
    }
    orbit.update()
    orbit.addEventListener('change', sync)
    orbit.addEventListener('start', events.start)
    orbit.addEventListener('end', events.end)
    resize()
    activated = true
  }

  function rotate(dt) {
    const angle = dt * .17
    const v = temp.copy(camera.position).sub(orbit.target)
    v.applyAxisAngle(camera.up, angle)
    camera.position.copy(orbit.target).add(v)
    orbit.update()
  }
  function turntable() {
    // 每个顶点绕整车中线旋转形成圆。解析计算圆在镜头里的最大宽高，避免从正视转到侧视时裁车。
    const center = new T.Vector3(0, .54, -.24)
    const offset = camera.position.clone().sub(orbit.target)
    const distance = Math.max(8.2, offset.length())
    const sy = T.MathUtils.clamp(offset.y / offset.length(), .035, .67)
    const cy = Math.sqrt(1 - sy * sy)
    offset.y = 0
    if (offset.lengthSq() < .002) offset.z = -1
    offset.setLength(distance * cy)
    offset.y = distance * sy
    orbit.target.copy(center)
    camera.position.copy(center).add(offset)
    camera.zoom = 1
    orbit.update()
    function envelope(detached) {
      let half = 0, top = -Infinity, bottom = Infinity
      for (const p of points) {
        const x = p.x + (detached && p.extension ? p.extension : 0)
        const radius = Math.sqrt(x * x + (p.z - center.z) ** 2)
        const dy = p.y - center.y, depth = distance - sy * dy
        if (shot.ortho) {
          half = Math.max(half, radius)
          bottom = Math.min(bottom, cy * dy - sy * radius)
          top = Math.max(top, cy * dy + sy * radius)
          continue
        }
        half = Math.max(half, radius / Math.sqrt(depth * depth - (radius * cy) ** 2))
        const near = (cy * dy - sy * radius) / (depth - cy * radius)
        const far = (cy * dy + sy * radius) / (depth + cy * radius)
        bottom = Math.min(bottom, near, far)
        top = Math.max(top, near, far)
      }
      return {width: half * 2, height: top - bottom, cx: 0, cy: (top + bottom) / 2}
    }
    frame = envelope(false)
    frame.spinning = true
    extended = envelope(true)
    resize()
  }
  return {set, resize, rotate, turntable, get camera() { return camera }, get shot() { return shot },
    release(value) { service = value; if (shot?.full) resize() }}
}
