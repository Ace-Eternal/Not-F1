// Codex · 2026-12-26。所有断言仅在本地浏览器内执行，网络在打开页面前关闭。
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')
const root = path.resolve(__dirname, '..')
const dir = path.join(root, 'work', 'viewer', 'model')
const release = process.argv.includes('--release')
const preview = process.argv.includes('--preview')
const fallback = process.argv.includes('--fallback')
const layouts = process.argv.includes('--layouts')
const embed = process.argv.includes('--embed')
const gameOnly = process.argv.includes('--game')
const errors = [], requests = []
const summary = JSON.parse(fs.readFileSync(path.join(dir, 'summary.json')))
const viewport = {width: 1440, height: 900}
const executablePath = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'
const settle = page => page.evaluate(() => new Promise(resolve => requestAnimationFrame(() =>
  requestAnimationFrame(() => requestAnimationFrame(() => resolve())))))
const shot = async (page, name) => {
  await settle(page)
  if (['driver', 'driver-look', 'aero-shut', 'aero-open'].includes(name)) return page.screenshot({animations: 'disabled'})
}
const monitor = page => {
  page.on('pageerror', error => {errors.push(error.message); console.error(error)})
  page.on('console', m => {
    if (m.type() === 'error') errors.push(m.text())
    if (m.type() === 'error' || m.type() === 'warning') console.log(m.text().slice(0, 1200))
  })
  page.on('request', r => { if (/^https?:/i.test(r.url())) requests.push(r.url()) })
}

async function showroom(context) {
  const page = await context.newPage()
  monitor(page)
  const start = Date.now()
  const local = pathToFileURL(path.join(release ? root : dir, 'Showroom.html')).href
  await page.goto(local + (layouts ? '?shot=Studio' : ''), {timeout: 90000})
  assert.equal(await page.getAttribute('meta[name="asset-digest"]', 'content'), summary.packedSHA256)
  await page.waitForFunction(() => document.body.getAttribute('aria-busy') === 'false' ||
    !document.getElementById('retry').hidden, null, {timeout: 90000})
  if (fallback) {
    assert.ok(await page.isVisible('#retry'))
    assert.match(await page.innerText('#progressText'), /WebGL 2/)
    await page.close()
    console.log('已核实关闭 WebGL 时的错误提示与重载按钮。')
    return
  }
  assert.equal(await page.getAttribute('body', 'aria-busy'), 'false', '展厅未能读取资产')
  const runtime = await page.evaluate(() => {
    const gl = document.getElementById('view').getContext('webgl2')
    const dbg = gl.getExtension('WEBGL_debug_renderer_info')
    return {online: navigator.onLine, renderer: dbg && gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL),
      shots: [...document.querySelectorAll('#shots button')].map(b => b.dataset.camera)}
  })
  console.log('展厅就绪', Date.now() - start, 'ms', runtime)
  assert.equal(runtime.online, false)
  assert.deepEqual(runtime.shots.slice().sort(), summary.cameras.slice().sort())
  if (layouts) {
    assert.equal(await page.getAttribute('body', 'data-shot'), 'Studio')
    assert.ok(await page.isVisible('header'))
    const modes = [[320, 568], [360, 740], [375, 667], [390, 844], [585, 760], [640, 360],
      [768, 1024], [844, 390], [1024, 768], [1280, 720], [1366, 768], [1920, 1080], [2560, 1080]]
    for (const [width, height] of modes) {
      await page.setViewportSize({width, height})
      await settle(page)
      const errors = await page.evaluate(() => {
        const lost = []
        for (const el of document.querySelectorAll('header button, #allShots, #lights button, .camera button, header .brand')) {
          const b = el.getBoundingClientRect()
          if (b.left < -1 || b.right > innerWidth + 1 || b.top < 0 || b.bottom > innerHeight) lost.push(el.id || el.className)
        }
        if (document.querySelector('.brand').getBoundingClientRect().right >
            document.querySelector('header .tools').getBoundingClientRect().left) lost.push('标题重叠')
        if (document.body.scrollWidth > innerWidth + 1) lost.push('水平溢出')
        document.getElementById('adjust').click()
        const sheet = document.getElementById('panel')
        if (sheet.scrollWidth > sheet.clientWidth + 1) lost.push('控制面板溢出')
        document.getElementById('closePanel').click()
        return lost
      })
      assert.deepEqual(errors, [], width + '×' + height + ' 视口控件越界 ' + errors.join('、'))
    }
    console.log('已核实', modes.length, '种视口布局。')
    await page.close()
    return
  }
  await shot(page, 'desktop')
  await page.click('#adjust')
  await shot(page, 'mechanics')
  await page.click('#closePanel')
  await page.keyboard.press('l')
  await shot(page, 'neutral')
  await page.keyboard.press('l')
  await page.keyboard.press('ArrowRight')
  await shot(page, 'pink')
  await page.keyboard.press('l')
  await page.keyboard.press('1')
  await page.setViewportSize({width: 390, height: 844})
  await shot(page, 'mobile')
  await page.tap('#adjust')
  await shot(page, 'mobile-mechanics')
  await page.tap('#closePanel')
  await page.tap('#allShots')
  await shot(page, 'mobile-chooser')
  await page.tap('[data-tile="Panel"]')
  assert.equal(await page.getAttribute('body', 'data-shot'), 'Panel')
  await shot(page, 'mobile-panel')
  await page.tap('#allShots')
  await page.tap('[data-tile="Hero"]')
  await page.setViewportSize({width: 844, height: 390})
  await shot(page, 'landscape')
  if (!preview) {
    await page.setViewportSize(viewport)
    await controls(page)
  }
  await page.close()
}

async function compare(context) {
  const page = await context.newPage()
  monitor(page)
  const src = pathToFileURL(path.join(release ? root : dir, 'Showroom.html')).href
  const host = path.join(dir, 'compare-test.html')
  fs.writeFileSync(host, '<!doctype html><meta charset="utf-8"><body style="margin:0">' +
    '<script>window.notices=[];addEventListener("message",e=>notices.push(e.data))</script>' +
    '<iframe width="900" height="600" style="border:0" src="' + src + '?shot=Studio&amp;compare=1"></iframe></body>')
  await page.goto(pathToFileURL(host).href, {timeout: 90000})
  const frame = page.frameLocator('iframe')
  const wait = async key => {
    await page.waitForFunction(() => window.notices.length > 0, null, {timeout: 90000})
    assert.deepEqual(await page.evaluate(() => window.notices.shift()), {type: 'A526:ready', shot: key})
    assert.equal(await frame.locator('body').getAttribute('data-shot'), key)
    assert.equal(await frame.locator('header:visible,footer:visible,button:visible,dialog:visible,#wait:visible,#toast:visible').count(), 0)
  }
  await wait('Studio')
  const canvas = frame.locator('#view')
  const bounds = await canvas.boundingBox()
  assert.equal(bounds.width / bounds.height, 1.5)
  assert.equal(await frame.locator('#shots img').count(), 0)
  await settle(page)
  const view = () => page.screenshot({clip: {x: 250, y: 140, width: 400, height: 320}})
  const fixed = await view()
  await page.mouse.move(408, 305)
  await page.mouse.down()
  await page.mouse.move(690, 372, {steps: 5})
  await page.mouse.up()
  await settle(page)
  const turn = await view()
  assert.ok(!fixed.equals(turn), '嵌入机位不可旋转')
  await page.mouse.wheel(0, -260)
  await settle(page)
  assert.ok(!turn.equals(await view()), '嵌入机位不可缩放')
  await page.keyboard.press('h')
  await page.keyboard.press('g')
  for (const shot of ['Halo', 'Profile', 'Ten', 'Studio']) {
    await page.evaluate(shot => document.querySelector('iframe').contentWindow.postMessage({type: 'A526:shot', shot}, '*'), shot)
    await wait(shot)
  }
  assert.ok((await view()).equals(fixed), '切回原镜头后位置不同')
  await page.close()
  console.log('断网文件 iframe 通过。无界面、3∶2、拖动、缩放、跨窗口切换机位和复位均已验证。')
}

async function controls(page) {
  const attribute = (id, key) => page.getAttribute('#' + id, key)
  const text = id => page.locator('#' + id).innerText()
  const pane = key => page.getAttribute('body', 'data-' + key)
  const use = async key => {
    await page.click('#allShots')
    await page.click('[data-tile="' + key + '"]')
    assert.equal(await pane('shot'), key)
  }
  await page.keyboard.press('g')
  await shot(page, 'chooser')
  assert.ok(await page.isVisible('#chooser'))
  await page.keyboard.press('Escape')
  await page.click('#info')
  await shot(page, 'instructions')
  await page.keyboard.press('Escape')
  assert.equal(await page.isVisible('#help'), false)
  await page.click('#next')
  assert.equal(await pane('shot'), 'Side')
  await page.click('#prev')
  assert.equal(await pane('shot'), 'Hero')
  await page.keyboard.press('2')
  assert.equal(await pane('shot'), 'Pilot')
  const pilot = await shot(page, 'driver')
  await page.mouse.move(845, 452)
  await page.mouse.down()
  await page.mouse.move(1095, 409, {steps: 4})
  await page.mouse.up()
  const other = await shot(page, 'driver-look')
  assert.ok(!pilot.equals(other), '车手转头无变化')
  await page.keyboard.press('r')
  await page.keyboard.press('3')
  assert.equal(await pane('shot'), 'Panel')
  await shot(page, 'panel')
  await page.keyboard.press('v')
  await page.waitForFunction(() => /km\/h/.test(document.getElementById('reading').value))
  const liveReading = await text('reading')
  await page.waitForFunction(before => document.getElementById('reading').value !== before, liveReading)
  await page.click('#halt')
  assert.equal(await page.isVisible('#halt'), false)
  await settle(page)
  await page.mouse.click(720, 469)
  assert.equal(await page.inputValue('#dial'), 'DialMultifunction')
  assert.equal(await text('dialValue'), '2')
  await page.keyboard.down('d')
  assert.equal(await page.inputValue('#steer'), '18')
  await page.keyboard.down('Shift')
  await shot(page, 'panel-turn')
  await page.keyboard.up('Shift')
  await page.keyboard.up('d')
  assert.equal(await page.inputValue('#steer'), '0')
  await page.keyboard.press('t')
  assert.equal(await attribute('adjust', 'aria-expanded'), 'true')
  await page.selectOption('#dial', 'DialSTRAT')
  await page.click('#dialMore')
  assert.equal(await text('dialValue'), '5')
  await page.selectOption('#dial', 'ThumbMID')
  await page.click('#dialLess')
  assert.equal(await text('dialValue'), '3')
  await page.click('#up')
  assert.equal(await text('gear'), '7')
  await page.keyboard.press('e')
  assert.equal(await text('gear'), '8')
  assert.equal(await page.isDisabled('#up'), true)
  for (let i = 0; i < 9; i++) await page.keyboard.press('q')
  assert.equal(await text('gear'), 'N')
  assert.equal(await page.isDisabled('#down'), true)
  await page.locator('#rpm').focus()
  await page.keyboard.press('End')
  assert.equal(await page.inputValue('#rpm'), '13500')
  await page.click('#clutch')
  assert.equal(await attribute('clutch', 'aria-pressed'), 'true')
  await page.click('#brake')
  assert.equal(await attribute('brake', 'aria-pressed'), 'true')
  await shot(page, 'mechanics-panel')
  await page.click('#zero')
  assert.equal(await page.inputValue('#rpm'), '11462')
  assert.equal(await text('gear'), '6')
  await page.click('#closePanel')
  await use('Paddles')
  await shot(page, 'rear-wheel')
  await use('Service')
  await shot(page, 'brakes')
  await use('Aero')
  const shut = await shot(page, 'aero-shut')
  await page.keyboard.down('Shift')
  const open = await shot(page, 'aero-open')
  assert.ok(!shut.equals(open), '主动尾翼无变化')
  await page.keyboard.up('Shift')
  await page.keyboard.press('1')
  await page.click('#adjust')
  for (const id of ['service', 'aero', 'steer', 'roll']) {
    await page.locator('#' + id).focus()
    await page.keyboard.press('End')
    assert.equal(await page.inputValue('#' + id), await attribute(id, 'max'))
  }
  await shot(page, 'exploded')
  await page.click('#zero')
  await page.click('#closePanel')
  if (await page.locator('[data-tile="Section"]').count()) {
    for (const key of ['SeatTop', 'OnboardDetail', 'Dashboard']) {
      await use(key)
      await shot(page, key)
    }
    await use('Section')
    assert.equal(await page.inputValue('#service'), '100')
    await use('XMode')
    assert.equal(await page.inputValue('#service'), '0')
    assert.equal(await page.inputValue('#aero'), '100')
    await page.keyboard.press('1')
    assert.equal(await page.inputValue('#aero'), '0')
  }
  await page.click('#rotate')
  assert.equal(await attribute('rotate', 'aria-pressed'), 'true')
  await settle(page)
  await page.click('#rotate')
  assert.equal(await attribute('rotate', 'aria-pressed'), 'false')
  await page.keyboard.press('h')
  assert.ok(await page.isHidden('header') && await page.isVisible('#restore'))
  await shot(page, 'clean')
  await page.click('#restore')
  await page.keyboard.press('f')
  await page.waitForFunction(() => !!document.fullscreenElement)
  await page.keyboard.press('f')
  await page.waitForFunction(() => !document.fullscreenElement)
  await page.click('#home')
  const download = page.waitForEvent('download', {timeout: 30000})
  await page.keyboard.press('s')
  const picture = await download
  assert.equal(picture.suggestedFilename(), 'A526-10-Hero.png')
  const file = fs.readFileSync(await picture.path())
  await picture.delete()
  assert.ok(file.length > 100000)
  const width = file.readUInt32BE(16), height = file.readUInt32BE(20)
  console.log('键盘、触屏、相机、开翼、拆轮、旋钮及全屏验证通过。无界面导出', width, height, file.length, 'bytes')
}

async function verifyModule(context) {
  // 以宿主自带的 Three.js r180 加载独立脚本，模拟整车、对手、进站和后视镜调用。
  const page = await context.newPage()
  await page.setViewportSize({width: 1024, height: 608})
  monitor(page)
  const adapter = pathToFileURL(path.join(release ? __dirname : dir, 'A526.js')).href
  const harness = path.join(dir, 'vehicle-test.html')
  fs.writeFileSync(harness, '<!doctype html><meta charset="utf-8"><body style="margin:0">' +
    '<script src="./three.js"></script><script src="' + adapter + '"></script></body>')
  await page.goto(pathToFileURL(harness).href, {timeout: 90000})
  const result = await page.evaluate(async summary => {
    const check = (ok, message) => { if (!ok) throw new Error(message) }
    const equal = (actual, expected) => check(Math.abs(actual - expected) < 1e-5, actual + ' ≠ ' + expected)
    check(!navigator.onLine && THREE.REVISION === '180', '宿主版本与离线状态')
    check(A526.key === 'a526' && A526.driver.number === 10 && A526.driver.last === 'Gasly', '车辆标识')
    const renderer = new THREE.WebGLRenderer({antialias: true})
    renderer.setSize(1024, 608)
    renderer.setClearColor(0x192743)
    document.body.append(renderer.domElement)
    const camera = new THREE.PerspectiveCamera(23, 1024 / 608, .18, 100)
    camera.position.set(-5, 2.77, -7.9)
    camera.lookAt(0, .45, -.2)
    const scene = new THREE.Scene()
    scene.add(new THREE.HemisphereLight(0xffffff, 0x7185a6, 2.56))
    const key = new THREE.DirectionalLight(0xffffff, 2)
    key.position.set(-3.2, 2.45, -.4)
    scene.add(key)
    const log = []
    const pack = await A526.load(THREE, {renderer, scene, camera, progress(p) { log.push(p) }})
    check(log.every((v, i) => !i || v >= log[i-1]), '载入进度倒退')
    check(pack.source === summary.glbSHA256 && pack.size === summary.vertices, '源模型校验')
    check(A526.spec[0] === A526.key && A526.team[1] === A526.spec[3], '宿主车型注册行')
    equal(A526.spec[4], -pack.model.wheels.FL[2])
    equal(A526.spec[5], -pack.model.wheels.RR[2])
    equal(A526.spec[7], -pack.model.rackCenter[2])
    equal(A526.spec[8], pack.model.rackCenter[1])
    equal(pack.chassis.frontHalfTrack, .789)
    equal(pack.chassis.rearHalfTrack, .755)
    equal(pack.chassis.wheelbase, 3.4)
    equal(pack.chassis.halfLength - pack.chassis.offset, pack.bounds[1][2])
    equal(-pack.chassis.halfLength - pack.chassis.offset, pack.bounds[0][2])
    const car = pack.create(), rival = car.opponent(), {rig} = car
    check(car.ready && car.mode === 1 && rival.mode === 0 && !rival.display, '车辆与对手初始化')
    check(rival.root !== car.root && rival.rig.KingFR !== rig.KingFR, '实例状态隔离')
    const clipped = pack.create({level: 9, remote: true})
    equal(clipped.mode, 2)
    clipped.select(-2)
    equal(clipped.mode, 0)
    clipped.update(NaN)
    clipped.dispose()
    check(car.root.getObjectByName('SpinFL') === rig.CarrierFL, '维修组可拆卸轮胎')
    check(car.root.getObjectByName('RotorRR') === rig.SpinRR, '刹车盘旋转轴')
    scene.add(car.root)
    let projections = 0
    {
      // 无界面时按摄影机清单独立计算理想投影，逐点复核透视、画幅、横滚角及两张正投影。
      const sensor = document.createElement('canvas')
      document.body.classList.add('plain')
      document.body.append(sensor)
      Lens.setupShots(pack.model)
      const shots = Lens.shots
      const stub = {shadowMap: {}, setPixelRatio() {}, setSize() {}}
      const controls = Lens.makeCameras(sensor, stub, car, pack.model, {change() {}, start() {}, end() {}})
      for (const [i, s] of shots.entries()) {
        const data = pack.model.cameras[s.key]
        if (!data.ortho && !s.title.startsWith('发布')) continue
        sensor.width = Math.round(data.aspect * 1000)
        sensor.height = 1000
        controls.set(i)
        const camera = controls.camera
        camera.updateMatrixWorld(true)
        const origin = new THREE.Vector3(...data.position)
        const forward = new THREE.Vector3(...data.aim).sub(origin).normalize()
        const right = forward.clone().cross(new THREE.Vector3(...data.up)).normalize()
        const up = right.clone().cross(forward)
        const aspect = sensor.clientWidth / sensor.clientHeight
        const scale = Math.min(1, data.aspect / aspect)
        equal(camera.position.distanceTo(origin), 0)
        equal(camera.getWorldDirection(new THREE.Vector3()).distanceTo(forward), 0)
        for (const xyz of [[.18, .42, -.05], [-.13, .35, -.1], [.41, .68, .15]]) {
          const point = new THREE.Vector3(...xyz)
          const local = point.clone().sub(origin)
          const xy = point.project(camera)
          const width = data.ortho || 36 / data.lens * local.dot(forward)
          equal(xy.x, 2 * scale * local.dot(right) / width)
          equal(xy.y, 2 * scale * aspect * local.dot(up) / width)
        }
        if (s.key === 'Side') {
          controls.turntable()
          controls.rotate(.02)
        }
        projections++
      }
      equal(projections, 15)
      document.body.classList.remove('plain')
      sensor.remove()
    }
    const sizes = [], zeroAreas = []
    for (const level of [0, 1, 2]) {
      car.select(level)
      let sum = 0, flat = 0
      let tangentCount = 0
      car.root.traverse(o => {
        if (!o.isMesh) return
        sum += o.geometry.index.count / 3
        tangentCount += o.geometry.attributes.tangent?.count || 0
        const p = o.geometry.attributes.position.array, f = o.geometry.index.array
        for (let j = 0; j < f.length; j += 3) {
          const a = 3 * f[j], b = 3 * f[j + 1], c = 3 * f[j + 2]
          const ux = p[b] - p[a], uy = p[b+1] - p[a+1], uz = p[b+2] - p[a+2]
          const vx = p[c] - p[a], vy = p[c+1] - p[a+1], vz = p[c+2] - p[a+2]
          const x = uy*vz - uz*vy, y = uz*vx - ux*vz, z = ux*vy - uy*vx
          if (!(x*x + y*y + z*z >= 1e-30)) flat++
        }
      })
      equal(sum, summary.lodTriangles[level])
      equal(tangentCount, summary.tangentVertices)
      zeroAreas.push(flat)
      sizes.push(sum)
    }
    check(zeroAreas.every(n => n === 0), '几何网格含零面积或无效三角形 ' + zeroAreas.join('/'))
    car.reflectionDetail(true)
    equal(car.mode, 0)
    car.reflectionDetail(false)
    equal(car.mode, 2)
    const rest = Object.fromEntries(Object.entries(rig).map(([name, obj]) =>
      [name, {position: obj.position.clone(), quat: obj.quaternion.clone(), rotation: obj.rotation.clone()}]))
    const anchors = [], hoses = []
    const materials = new Map()
    car.root.traverse(mesh => {
      if (mesh.material) materials.set(mesh.material.name, mesh.material)
      if (mesh.userData.anchors) {
        const {position: attr, uv, normal} = mesh.geometry.attributes
        const p = attr.array.slice()
        for (const span of mesh.userData.anchors) (span.hose ? hoses : anchors).push({attr, uv, normal, span, p})
      }
    })
    for (const name of ['Bleu Alpine', 'BWT Pink']) {
      const paint = materials.get(name)
      check(paint?.isMeshPhysicalMaterial && paint.clearcoat > 0 && paint.roughness > 0, '车身漆层未解析')
    }
    const grip = materials.get('Wheel  /  gloveside')
    equal(grip.sheen * grip.sheenColor.r, .031)
    check(grip.normalMap && materials.get('Carbon').normalMap, '握把或碳纤维缺少法线纹理')
    equal(anchors.length, summary.links)
    equal(hoses.length, summary.hoses)
    function verifyHoses() {
      const v = new THREE.Vector3(), expected = new THREE.Vector3(), actual = new THREE.Vector3()
      for (const {attr, uv, normal, span, p} of hoses) {
        const key = 'King' + span.corner
        const king = rig[key]
        let fixed = 0, moving = 0
        for (let i = span.start; i < span.start + span.count; i++) {
          const u = uv.getX(i)
          if (u === 0) fixed++
          if (u === 1) moving++
          v.fromArray(p, 3 * i)
          expected.copy(v).add(rest[key].position).lerp(v.applyQuaternion(king.quaternion).add(king.position), u)
          actual.fromBufferAttribute(attr, i).applyQuaternion(king.quaternion).add(king.position)
          equal(actual.distanceTo(expected), 0)
          check(actual.fromBufferAttribute(normal, i).lengthSq() > .8, '制动软管法线丢失')
        }
        check(fixed && moving, '制动软管必须同时具有车身固定端和轮端')
      }
    }
    const before = car.display.mat.map.version
    car.setPose({steer: 38, aero: 2, roll: 90, service: 1.5, rpm: 12500, gear: 8, clutch: 1,
      down: 1, up: 1, speed: 89.2, brake: 1, throttle: 1, hpp: 4, strat: 7, selectors: {ThumbMID: 7}})
    check(rig.KingFR.rotation.y < rig.KingFL.rotation.y && rig.KingFL.rotation.y < 0, '阿克曼转向')
    equal(rig.Rack.rotation.z, rest.Rack.rotation.z - 1.4 * Math.atan(6.57 * Math.PI / 10))
    equal(rig.SpinFL.rotation.x, -Math.PI / 2)
    equal(rig.CarrierRL.position.x, rest.CarrierRL.position.x - .69)
    equal(rig.CarrierFR.position.x, rest.CarrierFR.position.x + .69)
    equal(rival.rig.CarrierFR.position.x, rest.CarrierFR.position.x)
    let displaced = 0
    for (const {attr, span, p} of anchors) {
      const king = rig['King' + span.corner]
      const a = new THREE.Vector3(...span.anchor), b = new THREE.Vector3(...span.pin)
      const axis = b.clone().sub(a)
      const shift = b.clone().sub(king.position).applyQuaternion(king.quaternion).add(king.position).sub(b)
      const v = new THREE.Vector3(), out = new THREE.Vector3()
      for (let i = span.start; i < span.start + span.count; i++) {
        v.fromArray(p, 3 * i)
        let weight = THREE.MathUtils.clamp((v.dot(axis) - a.dot(axis)) / axis.lengthSq(), 0, 1)
        if (span.release) weight *= 1 - THREE.MathUtils.smoothstep(Math.abs(v.x), ...span.release)
        out.fromBufferAttribute(attr, i)
        if (v.distanceToSquared(out) > 1e-10) displaced++
        equal(v.addScaledVector(shift, weight).distanceTo(out), 0)
      }
    }
    if (anchors.length) check(displaced > 0, '悬臂未跟随球头')
    verifyHoses()
    let ramGapMM = null
    for (const [name, h] of Object.entries(pack.model.hinges)) {
      if (name === 'RearRam' && rig.RamRod) continue
      const rotation = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...h.axis).normalize(), h.degrees * Math.PI / 180)
      const expected = rest[name].quat.clone().multiply(rotation)
      equal(Math.abs(rig[name].quaternion.dot(expected)), 1)
    }
    {
      check(car.mirrorSurfaces.length === 2 && car.lamps.length === 15, '双后视镜及十五段换挡灯')
      check(car.lamps.every(m => m.emissiveIntensity > 1), '换挡灯未全部点亮')
      check(rival.lamps.every(m => m.emissiveIntensity < 1), '换挡灯材质跨车共享')
      equal(rig.AeroButton.position.z, rest.AeroButton.position.z - .0016)
      for (const p of ['Paddle', 'Clutch']) for (const side of ['L', 'R']) {
        equal(rig[p+side].rotation.y, rest[p+side].rotation.y + (side === 'L' ? .145 : -.145))
      }
      equal(rig.DialSTRAT.quaternion.angleTo(rest.DialSTRAT.quat), Math.PI * 3 / 7)
      equal(rig.DialHPP.quaternion.angleTo(rest.DialHPP.quat), Math.PI * 2 / 7)
      equal(rig.ThumbMID.quaternion.angleTo(rest.ThumbMID.quat), Math.PI * 3 / 5)
      check(car.display.mat.map.version > before, '仪表未刷新')
      car.displayPower(false)
      check(car.root.getObjectByName('LCD').material !== car.display.mat &&
        car.root.getObjectByName('Shift01').material !== car.lamps[0], '熄屏显示未切换')
      car.displayPower(true)
      check(car.root.getObjectByName('LCD').material === car.display.mat &&
        car.root.getObjectByName('Shift15').material === car.lamps[14], '拨片灯光未恢复')
      check(car.root.getObjectByName('BrakeCoverFL'), '车轮鼓罩')
    }
    if (rig.RamRod) {
      const pin = new THREE.Vector3(...pack.model.hinges.RearRam.pin)
      const flapPin = pin.clone().sub(rest.RearFlap.position)
      const ramPin = pin.clone().sub(rest.RearRam.position)
      ramGapMM = 0
      for (let step = 0; step <= 32; step++) {
        car.setPose({aero: step / 32})
        const a = rig.RearFlap.localToWorld(flapPin.clone())
        const b = rig.RamRod.localToWorld(ramPin.clone())
        ramGapMM = Math.max(ramGapMM, 1000 * a.distanceTo(b))
      }
      check(ramGapMM < .001, '开翼时作动器与翼面分离 ' + ramGapMM + ' mm')
    }
    car.update(.025, {pitch: -.014, roll: .022, heave: .024, steer: -.3})
    for (const wheel of car.wheels) {
      const centre = wheel.pivot.getWorldPosition(new THREE.Vector3())
      equal(centre.distanceTo(wheel.rest), 0)
    }
    check(Math.abs(car.body.position.y) > .02, '悬架行程未生效')
    verifyHoses()
    for (const {attr, span, p} of anchors) {
      const key = 'King' + span.corner
      const king = rig[key]
      const a = new THREE.Vector3(...span.anchor), b = new THREE.Vector3(...span.pin)
      const axis = b.clone().sub(a)
      const shift = b.clone().sub(rest[key].position).applyQuaternion(king.quaternion).add(king.position).sub(b)
      const v = new THREE.Vector3()
      for (let i = span.start; i < span.start + span.count; i++) {
        v.fromArray(p, i * 3)
        let amount = THREE.MathUtils.clamp((v.dot(axis) - a.dot(axis)) / axis.lengthSq(), 0, 1)
        if (span.release) amount *= 1 - THREE.MathUtils.smoothstep(Math.abs(v.x), ...span.release)
        equal(v.y + shift.y * amount, attr.getY(i))
      }
    }
    car.setPose({steer: NaN, roll: Infinity, service: NaN})
    equal(rig.KingFL.rotation.y, 0)
    equal(rig.SpinRR.rotation.x, 0)
    equal(rig.CarrierFR.position.x, rest.CarrierFR.position.x)
    for (const {attr, span, p} of anchors.concat(hoses)) {
      for (let j = span.start * 3; j < (span.start + span.count) * 3; j++) equal(attr.array[j], p[j])
    }
    car.update(.016, {started: true, gear: 3, speed: 31, rpm: 10100, drs: 1, steer: -.16, yawRate: .98}, 1)
    check(rig.KingFL.rotation.y > 0 && rig.SpinRL.rotation.x < rig.SpinRR.rotation.x, '运行状态与轮速差')
    {
      check(rig.PaddleR.rotation.y < rest.PaddleR.rotation.y, '自动升挡拨片')
      check(car.lamps.filter(m => m.emissiveIntensity > 1).length === 6, '转速灯分段')
      car.update(.016, {started: true, gear: 2, speed: 21, rpm: 12000, drs: 0}, 1.016)
      check(rig.PaddleL.rotation.y > rest.PaddleL.rotation.y, '自动降挡拨片')
      car.update(.25, {started: true, gear: 2, speed: 22, rpm: 12000}, 1.266)
      equal(rig.PaddleL.rotation.y, rest.PaddleL.rotation.y)
      const position = camera.position.clone(), facing = camera.quaternion.clone()
      camera.position.set(0, car.eyeY, car.eyeZ)
      camera.lookAt(0, .636, -1.21)
      check(car.mirrors(true, true), '后视镜未渲染')
      check(car.mirrorSurfaces.every(m => m.material.map?.isRenderTargetTexture), '后视镜贴图未连接')
      check(renderer.getRenderTarget() === null && car.mode === 2, '后视图状态没有恢复')
      car.mirrors(false, false)
      camera.position.copy(position)
      camera.quaternion.copy(facing)
    }
    car.setPose({gear: 6, rpm: 11462, steer: 12, aero: .87})
    renderer.render(scene, camera)
    const draws = renderer.info.render.calls
    check(draws >= pack.batches && renderer.info.render.triangles >= sizes[2], '渲染数量异常')
    window.inspectLOD = level => {
      car.select(level)
      car.setPose({gear: 6, rpm: 11462})
      camera.position.set(-13, 1.25, -.53)
      camera.lookAt(0, .53, -.22)
      camera.fov = 16
      camera.near = 1.6
      camera.updateProjectionMatrix()
      renderer.render(scene, camera)
    }
    window.releaseCar = () => {
      rival.dispose()
      rival.dispose()
      pack.dispose()
      pack.dispose()
      check(!car.ready && !rival.ready && car.root.parent === null, '实例释放')
      let refused = false
      try { pack.create() } catch { refused = true }
      check(refused, '释放后重复装配')
      renderer.dispose()
    }
    return {sizes, zeroAreas, draws, source: pack.source, maps: pack.maps, progress: log.length, vertices: pack.size,
      joints: anchors.length, hoses: hoses.length, displaced, projections, ramGapMM, tangents: summary.tangentVertices}
  }, summary)
  console.log('游戏接口断言通过', result)
  await shot(page, 'game')
  for (const index of [0, 1, 2]) {
    await page.evaluate(level => window.inspectLOD(level), index)
    await shot(page, 'game-level-' + index)
  }
  await page.evaluate(() => window.releaseCar())
  await page.close()
}

async function main() {
  assert.ok(summary.groups.includes('A526') && summary.maps.every(row => row[3]), '本车全尺寸无损材质')
  const browser = await chromium.launch({executablePath, headless: true, args: [
    '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', ...(fallback ? ['--disable-webgl'] : [])
  ]})
  try {
    const context = await browser.newContext({offline: true, viewport, hasTouch: true, reducedMotion: 'reduce'})
    if (embed) await compare(context)
    else if (!gameOnly) await showroom(context)
    if (!preview && !layouts && !fallback && !embed) await verifyModule(context)
    await context.close()
    assert.deepEqual(requests, [])
    if (fallback) {
      assert.ok(errors.every(error => /WebGL|GL context/i.test(error)))
      console.log('完成。浏览器按预期拒绝创建 WebGL 上下文，网络请求 0。')
    } else {
      assert.deepEqual(errors, [])
      console.log('完成。浏览器错误 0，网络请求 0。')
    }
  } finally {
    await browser.close()
  }
}

main().catch(error => {console.error(error); process.exitCode = 1})
