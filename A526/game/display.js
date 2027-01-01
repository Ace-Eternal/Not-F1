// Codex · 2026-12-26。遵循 source/instruments.py 的显示区域和颜色，数据来自实时状态。
export function makeDisplay(T) {
  const panel = document.createElement('canvas')
  panel.width = 1280
  panel.height = 704
  const g = panel.getContext('2d')
  const map = new T.CanvasTexture(panel)
  map.flipY = false
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 8
  const mat = new T.MeshBasicMaterial({name: 'Screen', map, toneMapped: false, side: T.DoubleSide})
  const cyan = '#28e6fb', white = '#f6fcff', green = '#35ff9a', magenta = '#ff4694'
  function rect(x, y, w, h, fill) {
    g.fillStyle = fill
    g.fillRect(x, y, w, h)
  }
  function text(x, y, value, size, color = white, align = 'left', family = 'Consolas, monospace') {
    g.font = 'bold ' + size + 'px ' + family
    g.textAlign = align
    g.textBaseline = 'middle'
    g.fillStyle = color
    g.fillText(value, x, y)
  }
  function clock(seconds) {
    const millis = Math.round(Math.abs(seconds) * 1000)
    return Math.floor(millis / 60000) + ':' + String(Math.floor(millis / 1000) % 60).padStart(2, '0') +
      '.' + String(millis % 1000).padStart(3, '0')
  }
  let last = ''
  function draw(s) {
    const gear = !s.started || s.gear === 0 ? 'N' : s.gear < 0 ? 'R' : s.gear
    const speed = Math.round(Math.abs(s.speed) * 3.6)
    const rpm = Math.round(s.rpm)
    const charge = Math.round(25 * s.energy)
    const lap = String(s.lap).padStart(2, '0')
    const mode = s.pit?.lane ? 'PIT' : s.boost > 200 ? 'BOOST' : 'RACE'
    const delta = (s.delta >= 0 ? '+' : '') + s.delta.toFixed(3)
    const bb = s.balance.toFixed(1)
    const aero = s.drs > .5 ? 'S' : 'C'
    const lapTime = clock(s.lapTime)
    const state = [gear, speed, rpm, charge, lap, mode, delta, bb, aero, lapTime, s.position, s.strat, s.hpp].join('/')
    if (last === state) return
    last = state
    rect(0, 0, 1280, 704, '#050916')
    rect(0, 0, 1280, 81, '#102353')
    rect(0, 0, 211, 81, magenta)
    text(26, 39, 'GAS 10', 49, '#080e20')
    text(246, 39, 'LAP   ' + lap, 48)
    text(618, 39, 'P  ' + String(s.position).padStart(2, '0'), 49)
    text(1242, 39, lapTime, 55, white, 'right')
    for (let i = 0; i < 49; i++) {
      const lit = i < rpm / 13350 * 49
      rect(25 + i * 25, 98, 19, 46, lit ? i < 21 ? green : i < 36 ? '#ff3741' : '#5284ff' : '#1a2844')
    }
    rect(440, 163, 395, 354, '#558bdb')
    rect(445, 168, 385, 344, '#09132a')
    text(639, 349, gear, 398, white, 'center', 'Arial, sans-serif')
    text(223, 217, 'SPEED  km/h', 44, cyan, 'center')
    text(220, 319, speed, 154, white, 'center')
    text(222, 451, delta, 94, s.delta <= 0 ? green : '#ff4e57', 'center')
    text(1055, 214, 'RPM', 44, cyan, 'center')
    text(1057, 300, rpm, 98, white, 'center')
    text(1057, 398, 'BBAL', 39, cyan, 'center')
    text(1057, 475, bb, 91, white, 'center')
    rect(24, 537, 1226, 4, '#2f567f')
    text(28, 584, 'SOC ' + String(charge).padStart(3, ' ') + '%', 52, green)
    for (let i = 0; i < 30; i++) rect(294 + i * 19, 565, 13, 40, i < charge * .3 ? green : '#1d3041')
    text(1244, 583, 'STRAT  ' + s.strat, 50, white, 'right')
    rect(0, 638, 1280, 66, '#142041')
    text(24, 669, 'HPP  ' + s.hpp, 43)
    text(630, 669, mode, 44, cyan, 'center')
    text(1255, 669, 'AERO  ' + aero, 43, white, 'right')
    map.needsUpdate = true
  }
  return {mat, draw, panel, dispose() { map.dispose(); mat.dispose() }}
}
