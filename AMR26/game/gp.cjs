// 2026-12-26 · Codex · 车库入口、双车暖胎、异车观赛及退出恢复。只访问本地文件。
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require(require.resolve('playwright', {paths:[path.resolve(__dirname,'../../Hall/src')]}))
const root = path.resolve(__dirname, '../..')
const url = file => pathToFileURL(path.resolve(root, file)).href
const timeout = 120000

// 观赛用只读探针。真实 Garage 和 Play 入口直接加载根页面，不使用副本。
function observe() {
  const gl = renderer.getContext()
  const rivals = scene.children.filter(o => o.name.startsWith('GP · ') && o.name !== 'GP · grid guide')
  return {
    car:carKeys[selection], amr:!!state.amr26, view:options.view, paused:options.paused,
    phase:grandPrix?.phase, spectator:grandPrix?.spectating, ready:!!car.ready,
    lineup:grandPrix?.field.map(e => [e.model, !!e.p.amr26, Math.round(e.p.speed * 3.6)]),
    rivals:rivals.map(o => [o.name, o.visible, o.getObjectByName('SpinFL')?.children.length]),
    gl:gl.getError(), lost:gl.isContextLost()
  }
}

// 仅在车型临时目录创建副本，跳过页面中间的超大二进制文本重编码。
function makeProbe(file) {
  const src = fs.readFileSync(path.join(root,'index.html'))
  const head = src.indexOf('<head>')
  const end = src.lastIndexOf('tick(0);')
  assert.ok(head >= 0 && end > head, '入口结构已改变')
  const fd = fs.openSync(file,'wx')
  try {
    fs.writeFileSync(fd,src.subarray(0,head+6))
    fs.writeFileSync(fd,'<base href="' + url('index.html') + '">')
    fs.writeFileSync(fd,src.subarray(head+6,end))
    fs.writeFileSync(fd,'window.amrEvent = ' + observe.toString() + ';\n')
    fs.writeFileSync(fd,src.subarray(end))
  } finally { fs.closeSync(fd) }
}

async function open(page, file, entry) {
  await page.goto(url(file), {waitUntil:'commit'})
  if (file === 'Garage/index.html') {
    const card = page.locator('main article:has(a[href$="#amr26"])')
    const drive = card.locator('a[href$="#amr26"]')
    assert.match(await card.innerText(), /AMR26.*14/)
    assert.ok(await card.locator('img').evaluate(async img => {await img.decode(); return img.naturalWidth}))
    await drive.click()
  }
  await page.waitForURL(url('index.html')+entry)
  await page.locator('#vd97 .model').filter({hasText:/AMR26.*14/}).waitFor({state:'attached'})
  await page.locator('#vd-loading').waitFor({state:'detached'})
  assert.match(await page.locator('#vd97 .power').textContent(), /2026.*V6 HYBRID.*8 SPEED/)
  const view = await page.locator('#vd97 .angle span').textContent()
  if (entry.endsWith('-cockpit')) assert.equal(view,'FIRST PERSON')
  console.log(file, entry, view)
}

async function start(page, grid, spectate) {
  await page.keyboard.press('j')
  if (spectate) await page.click('[data-do="spectate"]')
  await page.selectOption('#gpCount',String(grid.length))
  await page.selectOption('#gpLaps','1')
  await page.click('[data-pos="' + Number(spectate) + '"] [data-do="position"]')
  for (const [i,key] of grid.entries()) await page.locator('.gpModel').nth(i).selectOption(key)
  const amr = page.locator('.gpModel').first().locator('option:checked')
  assert.match(await amr.textContent(), /AMR26.*14.*2026/)
  const driver = page.locator('[data-pos="' + Number(!spectate) + '"] [data-key="driver"]')
  await driver.selectOption({label:'Fernando Alonso'})
  await page.click('.gpStart')
  await page.locator('#vd97.gpActive .gpRow.mine').waitFor()
  const models = (await page.locator('.gpRow:not([hidden]) small').allTextContents()).map(k=>k.toLowerCase())
  assert.deepEqual(models,grid)
  console.log('grid', models)
}

async function leave(page) {
  await page.keyboard.press('Escape')
  await page.locator('.gpExit').filter({hasText:'退出正赛'}).click()
  await page.locator('#vd97:not(.gpActive) .gpEntry').waitFor()
}

async function drive(page) {
  await open(page,'Play/AMR26.html','#amr26-cockpit')
  await start(page,['amr26','amr26'],false)
  await page.keyboard.down('w')
  try {
    const guide = page.locator('.gpGuide strong').filter({hasText:/暖胎圈.*\d+ m/})
    await guide.waitFor()
    const before = await guide.textContent()
    await page.waitForFunction(t => document.querySelector('.gpGuide strong').textContent !== t,before)
    console.log('formation',before,'→',await guide.textContent())
  } finally { await page.keyboard.up('w') }
  await leave(page)
  assert.match(await page.locator('#vd97 .model').textContent(), /AMR26.*14/)
  assert.equal(await page.locator('#vd97 .angle span').textContent(),'FIRST PERSON')
}

async function spectate(page) {
  const file = path.resolve(__dirname,'../work/gp-probe-' + process.pid + '.html')
  fs.mkdirSync(path.dirname(file),{recursive:true})
  makeProbe(file)
  try {
    await page.goto(url(file)+'#w11')
    await page.waitForFunction(() => window.amrEvent && !document.querySelector('#vd-loading'))
    const read = async label => {
      const stats = await page.evaluate(() => window.amrEvent())
      console.log(label,JSON.stringify(stats))
      assert.equal(stats.gl,0)
      assert.ok(!stats.lost && !stats.paused)
      return stats
    }
    const before = await read('free')
    assert.equal(before.car,'w11')
    await start(page,['amr26','w11','rb20'],true)
    await page.waitForFunction(() => window.amrEvent().lineup[0][2] > 5)
    const field = await read('spectator')
    assert.equal(field.car,'w11')
    assert.ok(field.spectator && field.phase === 'formation')
    assert.deepEqual(field.lineup.map(row=>row[1]),[true,false,false])
    assert.equal(field.rivals.length,2)
    assert.ok(field.rivals.some(([name,on,n])=>name==='GP · ALO' && on && n>0))
    await page.keyboard.press('1')
    await page.locator('.gpRow.mine small').filter({hasText:'AMR26'}).waitFor()
    const cut = await read('follow')
    assert.ok(cut.car==='amr26' && cut.amr && cut.ready && cut.rivals.length===2)
    assert.ok(!cut.rivals.some(([name])=>name==='GP · ALO'))
    await leave(page)
    assert.deepEqual(await read('restored'),before)
  } finally { fs.unlinkSync(file) }
}

async function run() {
  const browser = await chromium.launch({
    executablePath:process.env.VD_CHROMIUM || 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args:['--enable-gpu','--ignore-gpu-blocklist','--mute-audio','--disable-background-networking']
  })
  try {
    for (const test of [p=>open(p,'Garage/index.html','#amr26'),drive,spectate]) {
      const p = await browser.newPage({offline:true,viewport:{width:1440,height:900}})
      p.setDefaultTimeout(timeout)
      const errors = []
      p.on('pageerror',e=>errors.push(e.message))
      p.on('console',m=>{if (m.type()==='error'||/INVALID_|CONTEXT_LOST/.test(m.text())) errors.push(m.text().slice(-500))})
      p.on('request',r=>{if (/^https?:/.test(r.url())) errors.push(r.url())})
      try { await test(p) }
      finally {
        await p.close()
        assert.deepEqual(errors,[])
      }
    }
    console.log('PASS')
  } finally { await browser.close() }
}

run().catch(e=>{console.error(e); process.exitCode=1})
