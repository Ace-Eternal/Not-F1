// Codex · 2026-12-26。单文件展厅使用与游戏相同的静态资产和控制逻辑。
import * as T from 'three'
import * as Alpine from './vehicle.js'
import { makeCameras, shots, setupShots } from './cameras.js'
import { createStage } from './stage.js'

const $ = id => document.getElementById(id)
const canvas = $('view')
const embedded = document.body.classList.contains('compare')
const requested = (new URLSearchParams(location.search).get('shot') || location.hash.slice(1)).toLowerCase()
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches
const nextFrame = () => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))
const buttons = [], tiles = [], params = ['steer', 'roll', 'aero', 'service', 'rpm']
const held = new Set()
const selectors = {...Alpine.controls}
const lights = Array.from($('lights').querySelectorAll('button'))
let stage, cameras, car, pack, active = 0, light = 0
let scheduled = false, dragging = false, spinning = false, last = 0, ready = false
let shiftDirection = '', shiftAt = -Infinity, brief, service = 0, steer = 0, loaded = 0, contextLost = false
let gear = 6
const previous = {}
let live = false, driveTime = 0, lastGauge = -1
const gearing = [0, 104, 141, 182, 220, 254, 287.4, 320, 354]
const cockpitShots = ['Pilot', 'Panel', 'Dashboard']
// 演示段依次包含提速、开翼、制动和弯道，单位分别为秒、公里每小时和转向角度。
const laps = [
  [0, 84, -6], [2, 132, -1], [7, 249, 0], [12, 326, 0], [12.6, 330, 0],
  [15.7, 124, 3], [17.2, 103, 11], [20.6, 193, 0], [22.3, 127, -3],
  [23.8, 106, -8], [25.3, 118, 4], [27, 144, 3], [29.1, 92, -3], [30, 84, -6]
]
let clutch = false, brake = false, keyHome = 0
let hideRestore
const format = value => String(value).padStart(2, '0')
const cap = (x, a, b) => Math.max(a, Math.min(b, x))
const title = () => shots[active].title
function notice(text) {
  clearTimeout(brief)
  $('toast').textContent = text
  $('toast').classList.add('on')
  brief = setTimeout(() => $('toast').classList.remove('on'), 1800)
}

function progress(value) {
  loaded = Math.max(value, loaded)
  $('bar').style.width = (100 * loaded) + '%'
  const phase = loaded < .36 ? '读取本地模型' : loaded < .79 ? '还原网格与贴图' : '准备摄影棚'
  $('progressText').textContent = phase + '　' + Math.round(loaded * 100) + '%'
}

function draw(time) {
  scheduled = false
  if (!ready || contextLost || document.hidden) return
  const delta = cap((time - last) / 1000, 0, .09)
  last = time
  if (live) drive(delta)
  if (spinning) cameras.rotate(delta)
  const elapsed = (time - shiftAt) / 1000
  const shifting = elapsed < .36
  if (shiftDirection) apply(shifting ? Math.min(1, elapsed / .065, (.36 - elapsed) / .14) : 0)
  if (shiftDirection && !shifting) {
    $(shiftDirection).classList.remove('pressed')
    shiftDirection = ''
  }
  stage.render(cameras.camera, car, dragging || spinning || live, cameras.shot)
  if (spinning || shifting || live) invalidate()
}

function invalidate() {
  if (scheduled || !ready) return
  scheduled = true
  requestAnimationFrame(draw)
}

function stop() {
  spinning = false
  $('rotate').setAttribute('aria-pressed', 'false')
  invalidate()
}

function toggleSpin() {
  if (!ready) return
  if (spinning) return stop()
  if (!['Hero', 'Face', 'Rear', 'Side', 'Aft'].includes(cameras.shot.key)) go(0)
  cameras.turntable()
  spinning = true
  $('rotate').setAttribute('aria-pressed', 'true')
  last = performance.now()
  invalidate()
}

function go(index) {
  if (!ready) return
  stop()
  active = (index + shots.length) % shots.length
  if (!cockpitShots.includes(shots[active].key)) endDrive()
  for (const [id, camera] of [['aero', 'XMode'], ['service', 'Section']]) {
    if (shots[active].key === camera) {
      previous[id] ??= $(id).value
      $(id).value = 100
      pose()
    } else if (previous[id] != null) {
      if ($(id).value === '100') $(id).value = previous[id]
      delete previous[id]
      pose()
    }
  }
  $('number').textContent = format(active + 1)
  $('viewName').textContent = title()
  buttons.forEach((btn, i) => btn.setAttribute('aria-pressed', String(active === i)))
  tiles.forEach((btn, i) => btn.setAttribute('aria-pressed', String(active === i)))
  const current = buttons[active]
  current.scrollIntoView({block: 'nearest', inline: 'nearest', behavior: reducedMotion ? 'instant' : 'smooth'})
  cameras.set(active)
  stage.contact(car.wheels)
  if (cameras.shot.launch) chooseLight(cameras.shot.key === 'Pink' ? 2 : cameras.shot.key === 'Profile' ? 1 : 0)
  document.body.dataset.shot = shots[active].key
  invalidate()
}

function chooseLight(index) {
  light = index
  document.body.dataset.light = String(light)
  lights.forEach((btn, i) => btn.setAttribute('aria-pressed', String(light === i)))
  if (ready) stage.light(light)
  invalidate()
}

function panel(open) {
  if (open) { stop(); endDrive() }
  $('panel').hidden = !open
  $('adjust').setAttribute('aria-expanded', String(open))
  if (ready) cameras.resize()
}

function toggleClean() {
  const clean = document.body.classList.toggle('plain')
  if (clean) panel(false)
  $('restore').hidden = !clean
  if (clean) showRestore()
  if (ready) cameras.resize()
}

function showRestore() {
  if ($('restore').hidden) return
  clearTimeout(hideRestore)
  $('restore').classList.remove('idle')
  hideRestore = setTimeout(() => $('restore').classList.add('idle'), 1750)
}

function apply(pull = 0) {
  if (!ready) return
  const values = {}
  for (const key of params) {
    const input = $(key)
    const v = values[key] = Number(input.value)
    const unit = key === 'rpm' ? ' rpm' : key === 'aero' || key === 'service' ? '%' : '°'
    $(key + 'Text').value = (key === 'aero' && held.has('shift') ? 100 : v) + unit
    input.style.setProperty('--pos', (100 * (v - input.min) / (input.max - input.min)) + '%')
  }
  const speed = gearing[gear] * values.rpm / 13350 / 3.6
  car.setPose({
    steer: values.steer, roll: values.roll, aero: held.has('shift') ? 1 : values.aero / 100,
    service: values.service / 100, up: shiftDirection === 'up' ? pull : 0, down: shiftDirection === 'down' ? pull : 0,
    brake: +brake, clutch: +clutch, rpm: values.rpm, gear, speed, energy: 3.12, position: 3, lap: 8,
    lapTime: 87.346, delta: -.231, strat: selectors.DialSTRAT, hpp: selectors.DialHPP, selectors
  })
  if (steer !== values.steer || service !== values.service) stage.contact(car.wheels)
  if (service !== values.service) cameras.release(values.service / 100)
  steer = values.steer
  service = values.service
  $('dialValue').value = selectors[$('dial').value]
  $('gear').textContent = gear || 'N'
  $('down').disabled = gear === 0
  $('up').disabled = gear === 8
  $('clutch').setAttribute('aria-pressed', String(clutch))
  $('brake').setAttribute('aria-pressed', String(brake))
  stage.renderer.shadowMap.needsUpdate = true
}

function pose() { endDrive(); apply(); invalidate() }

function endDrive() {
  if (!live) return
  live = false
  $('halt').hidden = true
  apply()
  invalidate()
}

function toggleDrive() {
  if (!ready) return
  if (live) return endDrive()
  stop()
  panel(false)
  if (!cockpitShots.includes(cameras.shot.key)) go(shots.findIndex(s => s.key === 'Panel'))
  if (shiftDirection) $(shiftDirection).classList.remove('pressed')
  shiftDirection = ''
  shiftAt = -Infinity
  driveTime = 0
  lastGauge = -1
  last = performance.now()
  $('halt').hidden = false
  live = true
  invalidate()
}

function drive(dt) {
  driveTime += dt
  const t = driveTime % laps[laps.length - 1][0]
  const k = laps.findIndex(row => row[0] > t)
  const [from, start, left] = laps[k - 1], [end, finish, right] = laps[k]
  const u = (t - from) / (end - from)
  const speed = start + (finish - start) * u
  const turn = left + (right - left) * u * u * (3 - 2 * u)
  const selected = cap(gearing.findIndex(limit => speed < .969 * limit), 1, 8)
  const rpm = Math.round(speed / gearing[selected] * 13350)
  const aero = cap((t - 7.8) * 3, 0, 1) * cap((12.58 - t) * 5, 0, 1)
  const brake = cap((start - finish) / ((end - from) * 57), 0, 1)
  car.update(dt, {
    started: true, speed: speed / 3.6, gear: selected, rpm, drs: aero, brake,
    steer: turn * Math.PI / 180, yawRate: turn * .072, pitch: brake * -.008,
    energy: 3.83 - .0039 * speed, position: 3, lap: 8 + Math.floor(driveTime / 30),
    lapTime: 58 + t, delta: -.144 - Math.sin(t * .3) * .217, boost: aero * 282,
    strat: selectors.DialSTRAT, hpp: selectors.DialHPP, selectors
  }, driveTime)
  if (driveTime - lastGauge >= .1) {
    lastGauge = driveTime
    $('reading').value = selected + ' 挡  ' + Math.round(speed) + ' km/h'
    stage.renderer.shadowMap.needsUpdate = true
  }
}

function shift(direction) {
  if (!ready) return
  const next = cap(gear + (direction === 'up' ? 1 : -1), 0, 8)
  if (gear === next) return
  if (shiftDirection) $(shiftDirection).classList.remove('pressed')
  shiftDirection = direction
  gear = next
  $(direction).classList.add('pressed')
  shiftAt = performance.now()
  pose()
}

function resetState() {
  for (const id of params) $(id).value = $(id).defaultValue
  if (shiftDirection) $(shiftDirection).classList.remove('pressed')
  shiftDirection = ''
  held.clear()
  clutch = brake = false
  gear = 6
  Object.assign(selectors, Alpine.controls)
  pose()
}

function stepDial(direction) {
  const name = $('dial').value
  const size = name.startsWith('Thumb') ? 10 : 14
  selectors[name] = (selectors[name] + direction - 1 + size) % size + 1
  pose()
}

function interactWheel() {
  const ray = new T.Raycaster()
  const uv = new T.Vector2()
  let contact
  canvas.addEventListener('pointerdown', e => {
    contact = e.isPrimary && e.button === 0 ? {x: e.clientX, y: e.clientY} : null
  })
  canvas.addEventListener('pointerup', e => {
    if (!ready || !contact || !['Panel', 'Pilot', 'Paddles', 'Cockpit', 'Dashboard', 'OnboardDetail'].includes(cameras.shot.key)) return
    if (Math.hypot(e.clientX - contact.x, e.clientY - contact.y) > 4) return
    const rect = canvas.getBoundingClientRect()
    uv.set((e.clientX - rect.left) / rect.width * 2 - 1, 1 - (e.clientY - rect.top) / rect.height * 2)
    ray.setFromCamera(uv, cameras.camera)
    const hit = ray.intersectObject(car.rig.Rack, true)[0]?.object
    if (!hit) return
    const key = hit.parent.name
    if (Object.hasOwn(selectors, key)) {
      $('dial').value = key
      stepDial(1)
      notice($('dial').selectedOptions[0].text + '   ' + selectors[key])
    }
    if (key === 'PaddleL' || key === 'PaddleR') shift(key === 'PaddleL' ? 'down' : 'up')
    if (key === 'ClutchL' || key === 'ClutchR') $('clutch').click()
    if (key === 'AeroButton') { $('aero').value = +$('aero').value > 50 ? '0' : '100'; pose() }
  })
}

async function fullscreen() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    notice('浏览器未启用全屏，可用 H 隐藏界面。')
  }
}

function saveFrame() {
  if (!ready || contextLost) return
  stop()
  const w = canvas.width, h = canvas.height
  const frame = document.createElement('canvas')
  frame.width = w
  frame.height = h
  const g = frame.getContext('2d')
  const gradient = g.createLinearGradient(0, 0, 0, h)
  const palettes = [
    ['#081423', '#142d4e', '#365977', '#1c3449', '#061121'],
    ['#0b121d', '#333946', '#7c8794', '#464e59', '#0c121e'],
    ['#140d22', '#482343', '#73416e', '#392141', '#070611']
  ]
  palettes[light].forEach((color, i) => gradient.addColorStop([0, .23, .53, .72, 1][i], color))
  g.fillStyle = gradient
  g.fillRect(0, 0, w, h)
  g.save()
  g.scale(w, h)
  const shade = g.createRadialGradient(.5, .49, .2, .5, .49, .75)
  shade.addColorStop(0, '#00000000')
  shade.addColorStop(1, '#020512ba')
  g.fillStyle = shade
  g.fillRect(0, 0, 1, 1)
  g.restore()
  stage.render(cameras.camera, car, false, cameras.shot)
  g.drawImage(canvas, 0, 0)
  frame.toBlob(blob => {
    if (!blob) return notice('无法导出当前画面。')
    const a = document.createElement('a')
    a.download = 'A526-10-' + shots[active].key + '.png'
    a.href = URL.createObjectURL(blob)
    a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 30000)
  }, 'image/png')
}

function keyState() {
  const sign = +held.has('d') - +held.has('a')
  $('steer').value = held.has('a') || held.has('d') ? 18 * sign : keyHome
  pose()
}

function bind() {
  if (embedded) canvas.setAttribute('aria-label', '拖动旋转赛车，滚轮缩放，双击恢复原机位。')
  else interactWheel()
  for (const key in selectors) $('dial').add(new Option(key.replace(/^(Dial|Thumb)/, '').toUpperCase(), key))
  $('dial').onchange = () => { $('dialValue').value = selectors[$('dial').value] }
  $('dialLess').onclick = () => stepDial(-1)
  $('dialMore').onclick = () => stepDial(1)
  const sections = [
    ['整车姿态', ['Hero', 'Side', 'Face', 'Aft', 'Rear', 'Plan', 'Section']],
    ['车身与轮组', ['Blade', 'Rim', 'CentreLock', 'Service', 'Pod', 'Shoulder', 'Aero', 'Diffuser', 'Tray', 'XMode']],
    ['驾驶舱', ['Cockpit', 'Pilot', 'Panel', 'Paddles', 'Harness', 'SeatTop', 'OnboardDetail', 'Dashboard']],
    ['发布照 · 全车', ['Profile', 'Collection', 'HeadOn', 'Studio', 'Pink', 'Gantry']],
    ['发布照 · 特写', ['Crown', 'Halo', 'Nose', 'Bow', 'Wake', 'Ten', 'Airfoil']]
  ].map(([title, keys]) => {
    const section = document.createElement('section')
    const heading = document.createElement('h3')
    heading.textContent = title
    section.append(heading)
    $('contactSheet').append(section)
    return {section, keys}
  })
  for (const [i, {key, title}] of shots.entries()) {
    const b = document.createElement('button')
    const text = document.createElement('span')
    const index = document.createElement('b')
    const lens = document.createElement('small')
    const saved = pack.model.cameras[key]
    index.textContent = format(i + 1)
    lens.textContent = saved.ortho ? '正交' : Number(saved.lens.toFixed(1)) + ' mm'
    text.textContent = title
    const angle = saved.ortho ? '幅宽 ' + saved.ortho.toFixed(2) + ' m' :
      '水平视角 ' + (Math.atan(18 / saved.lens) * 360 / Math.PI).toFixed(1) + '°'
    b.title = title + ' · ' + lens.textContent + ' · ' + angle
    b.setAttribute('aria-label', index.textContent + ' ' + b.title)
    b.dataset.camera = key
    b.append(index, text, lens)
    b.onclick = () => go(i)
    $('shots').append(b)
    buttons.push(b)
    const tile = b.cloneNode(true)
    tile.removeAttribute('data-camera')
    tile.dataset.tile = key
    tile.querySelector('span').textContent = title.replace('发布 · ', '')
    tile.onclick = () => { $('chooser').close(); go(i) }
    const group = sections.find(row => row.keys.includes(key)) || sections[0]
    group.section.append(tile)
    tiles.push(tile)
  }
  $('shots').addEventListener('wheel', e => {
    if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
      e.preventDefault()
      $('shots').scrollBy({left: e.deltaY * 2, behavior: 'smooth'})
    }
  }, {passive: false})
  $('total').textContent = format(shots.length)
  $('prev').onclick = () => go(active - 1)
  $('next').onclick = () => go(active + 1)
  $('home').onclick = canvas.ondblclick = () => go(active)
  $('rotate').onclick = toggleSpin
  $('adjust').onclick = () => panel($('panel').hidden)
  $('closePanel').onclick = () => panel(false)
  $('info').onclick = () => { stop(); endDrive(); $('help').showModal() }
  $('closeHelp').onclick = () => $('help').close()
  $('allShots').onclick = () => {
    stop()
    $('chooser').showModal()
    tiles[active].focus({preventScroll: true})
    tiles[active].scrollIntoView({block: 'nearest', inline: 'nearest'})
  }
  $('closeChooser').onclick = () => $('chooser').close()
  for (const dialog of [$('help'), $('chooser')]) dialog.onclick = e => {
    const r = dialog.getBoundingClientRect()
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close()
  }
  $('clean').onclick = $('restore').onclick = toggleClean
  document.addEventListener('pointermove', showRestore)
  document.addEventListener('pointerdown', showRestore)
  $('full').onclick = fullscreen
  $('zero').onclick = resetState
  $('demo').onclick = toggleDrive
  $('halt').onclick = endDrive
  $('up').onclick = () => shift('up')
  $('down').onclick = () => shift('down')
  $('clutch').onclick = () => { clutch = !clutch; pose() }
  $('brake').onclick = () => { brake = !brake; pose() }
  $('snapshot').onclick = saveFrame
  for (const key of params) $(key).oninput = pose
  lights.forEach((b, i) => { b.onclick = () => chooseLight(i) })
  document.addEventListener('fullscreenchange', () => {
    const now = !!document.fullscreenElement
    $('full').querySelector('use').setAttribute('href', now ? '#collapse' : '#expand')
    $('full').setAttribute('aria-label', now ? '退出全屏' : '全屏')
    $('full').title = now ? '退出全屏 (F)' : '全屏 (F)'
  })
  document.addEventListener('keydown', e => {
    if (!ready || embedded || $('help').open || $('chooser').open || e.altKey || e.metaKey || e.ctrlKey || e.target.matches('select')) return
    const k = e.key.toLowerCase()
    if (k.startsWith('arrow') && e.target.matches('input')) return
    if (k === ' ' && e.target.matches('button,input')) return
    if (k === 'arrowleft' || k === 'arrowright') {
      e.preventDefault()
      go(active + (k === 'arrowleft' ? -1 : 1))
      return
    }
    if (e.repeat) return
    if (['a', 'd', 'shift'].includes(k)) {
      if (!held.has('a') && !held.has('d')) keyHome = Number($('steer').value)
      held.add(k)
      keyState()
    }
    if (k === 'q' || k === 'e') shift(k === 'e' ? 'up' : 'down')
    if (k === '1') go(0)
    if (k === '2' || k === '3') go(shots.findIndex(s => s.key === (k === '2' ? 'Pilot' : 'Panel')))
    if (k === 'r') go(active)
    if (k === 'v') toggleDrive()
    if (k === 'g') $('allShots').click()
    if (k === 't') {
      if (document.body.classList.contains('plain')) toggleClean()
      $('adjust').click()
    }
    if (k === 'l') chooseLight((light + 1) % lights.length)
    if (k === 'f') fullscreen()
    if (k === 'h') toggleClean()
    if (k === 's') saveFrame()
    if (k === '?') $('info').click()
    if (k === ' ') { e.preventDefault(); toggleSpin() }
    if (k === 'escape') {
      if (document.body.classList.contains('plain')) toggleClean()
      else panel(false)
    }
  })
  document.addEventListener('keyup', e => {
    if (held.delete(e.key.toLowerCase())) keyState()
  })
  window.addEventListener('blur', () => {
    if (held.size) { held.clear(); keyState() }
  })
  canvas.addEventListener('webglcontextlost', e => {
    e.preventDefault()
    contextLost = true
    stop()
    notice('图形上下文已暂停，等待浏览器恢复。')
  })
  canvas.addEventListener('webglcontextrestored', () => location.reload())
  document.addEventListener('visibilitychange', invalidate)
  new ResizeObserver(() => { if (ready) cameras.resize() }).observe(canvas)
}

async function start() {
  progress(.05)
  await nextFrame()
  stage = createStage(canvas)
  await nextFrame()
  pack = await Alpine.load(T, {renderer: stage.renderer, scene: stage.scene, getCamera: () => cameras?.camera, progress})
  setupShots(pack.model)
  bind()
  car = pack.create({level: 2, gameNames: false})
  stage.scene.add(car.root)
  cameras = makeCameras(canvas, stage.renderer, car, pack.model, {
    change: invalidate, start() { dragging = true; stop() }, end() { dragging = false; invalidate() }
  })
  progress(.83)
  active = Math.max(0, shots.findIndex(s => s.key.toLowerCase() === requested))
  ready = true
  go(active)
  pose()
  await nextFrame()
  progress(1)
  await nextFrame()
  document.body.setAttribute('aria-busy', 'false')
  if (embedded && parent !== window) {
    // 同目录 file 页面各自使用不透明来源，按父窗口对象识别消息。切换机位时复用已解包的模型。
    const announce = () => parent.postMessage({type: 'A526:ready', shot: shots[active].key}, '*')
    let revision = 0
    window.addEventListener('message', async e => {
      if (e.source !== parent || e.data?.type !== 'A526:shot') return
      const key = String(e.data.shot).toLowerCase()
      const index = shots.findIndex(s => s.key.toLowerCase() === key)
      if (index < 0) return
      const current = ++revision
      go(index)
      await nextFrame()
      if (current === revision) announce()
    })
    announce()
  }
}

start().catch(err => {
  console.error(err)
  if (embedded && parent !== window) parent.postMessage({type: 'A526:error'}, '*')
  $('progressText').textContent = '未能载入三维模型，请使用支持 WebGL 2 和 gzip 解压的新版 Chrome 或 Edge。'
  $('retry').hidden = false
  $('retry').onclick = () => location.reload()
})
