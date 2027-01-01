// 2026-12-26 Codex · 本机 120 Hz 回归，复用实际赛道、维修区脚本与键盘车手。
'use strict'
const assert=require('node:assert/strict')
const path=require('node:path'),fs=require('node:fs')
const {keyboard}=require('../../Circuit/source/check_grandprix.cjs')
const root=path.resolve(__dirname,'../..')
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const entry=path.resolve(process.env.ENTRY||path.join(root,'index.html'))
const page=fs.readFileSync(entry),standalone=process.argv.includes('--source')
function section(src,a,b){
  const i=src.indexOf(a),j=src.indexOf(b,i+a.length)
  assert(i>=0&&j>i,a+' / '+b)
  return src.slice(i,j).toString()
}
const engine=section(page,'var VD_ENGINE=','</script>')+'\nconst {THREE}=VD_ENGINE;'
const road=section(page,'// VALE DOURADO | Serra','const scene=new THREE.Scene()')
let driver=section(page,'let racingLine;','// VD:dynamics')
// 预检尚未安装的源码。默认模式直接检验根页面中的实际取值与全部物理模块。
if(standalone&&!driver.includes('p.amr26?')){
  driver=driver.replace('p.sf26?1.28:', 'p.amr26?1.28:p.sf26?1.28:')
    .replace('p.sf26?3.532977:', 'p.amr26?3.398967:p.sf26?3.532977:')
}
const circuit=name=>read('Circuit/source/'+name+'.js')
const modules=['dynamics','grandprix','acoustics','pitcrew','pitmap','raceui']
const source={}
for(const name of modules){
  const marker='// VD:'+name,code=circuit(name).trim()
  const embedded=section(page,marker,'// /VD:'+name).slice(marker.length).trim()
  if(!standalone)assert.equal(embedded.replaceAll('\r\n','\n'),code.replaceAll('\r\n','\n'),name+' 根页面未同步')
  source[name]=standalone?code:embedded
}
const records=new Map()
const env=new Function('localStorage',[
  engine,road,driver,source.dynamics,source.grandprix,
  section(source.acoustics,'const hatchContact=','function tireMoisture('),
  section(source.pitcrew,'function serviceLift','function makePitTeam('),
  'return {makePhysics,makeDriver,trackLength,relative,sample,wrap,pitPath,PIT,makeGrandPrix,gpRoute,gpModels,gpVehicle,contactFor,serviceWheelSites}'
].join('\n'))({getItem:k=>records.get(k),setItem:(k,v)=>records.set(k,v)})
const args=[true,true,false,false,false,false,false,false,'amr26']
function car(demo=false,key='amr26',game=env){
  const builtIn=['w11','rb20','mp421','x01'].includes(key)
  return game.makePhysics(true,true,demo,key==='w11',key==='rb20',key==='mp421'||key==='e20',false,key==='x01',builtIn?'':key)
}
const tick=1/120,empty=new Set()
const glb=JSON.parse(read('AMR26/checks/glb.json')),pivot=glb.pivots
const close=(a,b,d=1e-6)=>assert(Math.abs(a-b)<d,a+' / '+b)
function dimensions(){
  const {state,chassis:c}=car(),contact=env.contactFor(state)
  assert(state.amr26&&state.r26&&state.hybrid&&!state.rb20)
  assert.equal(c.ratios.length,9)
  close(c.wheelbase,glb.wheelbase)
  close(c.front,-pivot.wheel_fl[1])
  close(c.wheelbase-c.front,pivot.wheel_rl[1])
  close(c.halfLength+c.radius+contact.offset,-glb.bbox[0][1])
  close(c.halfLength+c.radius-contact.offset,glb.bbox[1][1])
  close(c.halfWidth+c.radius,glb.bbox[1][0])
  for(const {x,y,z,tag,side} of env.serviceWheelSites(contact)){
    const wheel=pivot['wheel_'+tag.toLowerCase()]
    close(x,env.PIT.stall-wheel[0]+side*1.27)
    close(y,wheel[2])
    close(z,-env.PIT.stop+wheel[1]+Math.sign(wheel[1])*1.08)
  }
  console.log('GLB, tyres, service, rounded collision box OK',c.wheelbase,c.halfTrack,c.wheelRadius)
}
function regression(){
  // 本次集成前的页面已去掉内嵌大资源，复用相同的 Three 引擎和赛道。
  const snapshot=path.join(root,'AMR26/work/current-game.txt')
  if(!fs.existsSync(snapshot))return
  const prior=fs.readFileSync(snapshot,'utf8')
  const base=new Function('localStorage',[engine,road,section(prior,'let racingLine;','const signClearings='),
    'return {makePhysics,gpModels}'].join('\n'))({getItem:()=>null})
  const previous=[...Object.keys(base.gpModels),'e20']
  assert.deepEqual(Object.keys(env.gpModels).filter(k=>k!=='amr26'),Object.keys(base.gpModels))
  for(const key of previous){
    const before=car(true,key,base),after=car(true,key)
    assert.deepEqual(before.chassis,after.chassis)
    for(let n=0;n<120*15;n++){
      before.step(tick,empty);after.step(tick,empty)
      if(n%120===119){
        const {amr26,...state}=after.state
        assert.equal(amr26,false)
        assert.deepEqual(state,before.state,key+' t='+(n+1)*tick)
      }
    }
  }
  console.log('Previous chassis and 15s of driving identical',previous.join(','))
}
function controls(){
  for(const [key,sign] of [['KeyA',-1],['KeyD',1]]){
    const d=car()
    for(let j=0;j<360;j++)d.step(tick,new Set([key,'ShiftLeft']))
    close(d.state.steer,sign*17*Math.PI/180)
    assert.equal(d.state.drs,1)
    d.step(tick,new Set([key,'KeyW']))
    assert(Math.abs(d.state.steer)<=17*Math.PI/180)
    assert.equal(d.state.drs,0)
  }
  const d=car(),p=d.state
  let boost=0,aero=0
  // 本车低速时受驱动轮抓地力限制，在首个制动点之前检查电动助推。
  for(let j=0;j<900;j++){
    d.step(tick,new Set(['KeyW','ShiftLeft','KeyX']))
    if(p.speed<120/3.6)assert.equal(p.drs,0)
    boost=Math.max(boost,p.boost);aero=Math.max(aero,p.drs)
  }
  const u=p.speed,before=p.energy
  for(let j=0;j<90;j++)d.step(tick,new Set(['KeyS']))
  assert.equal(aero,1);assert.equal(p.drs,0)
  assert(boost>330&&boost<=350&&p.energy>before&&p.speed<u)
  console.log('17° lock both sides, shift, brake OK',boost.toFixed(2),'kW, 7.5s speed',(u*3.6).toFixed(1),'km/h, regen',(p.energy-before).toFixed(3),'MJ')
}
function pits(){
  const test=section(read('Circuit/source/check_pit.cjs'),'const h=1/120;','// Sample the final bend at three different headings.')
  new Function('assert','fleet',...Object.keys(env),test)(assert,{amr26:args},...Object.values(env))
}
function laps(){
  const d=car(true),p=d.state,surface=new Set(),gears=new Set(),times=[]
  let maxImpact=0,peak=0,open=0
  for(let i=0;i<120*140*12&&p.lap<13;i++){
    const lap=p.lap
    d.step(tick,empty)
    if(p.lap!==lap)times.push(p.lastLap.toFixed(3))
    surface.add(p.surface);gears.add(p.gear)
    maxImpact=Math.max(maxImpact,p.impact);peak=Math.max(peak,p.speed*3.6)
    if(p.drs>.99)open++
    assert(Number.isFinite(p.x+p.y+p.speed+p.rpm)&&p.energy>=0&&p.energy<=4)
  }
  console.log('Pro laps',times.join(', '),'peak',peak.toFixed(1),'km/h','gears',[...gears].join(','),'impact',maxImpact,[...surface],'active seconds',(open*tick).toFixed(1))
  assert.equal(times.length,12);assert.equal(maxImpact,0);assert.deepEqual([...surface],['road']);assert(open>0)
  assert.equal(records.size,0)
  const solo=car(),drive=env.makeDriver(solo.state)
  for(let i=0;i<24000&&!solo.state.best;i++)solo.step(tick,empty,drive())
  const best=car().state.best
  const old=Object.keys(env.gpModels).filter(key=>key!=='amr26')
  assert(best>0&&records.size===1&&[...records.keys()][0].endsWith('.amr26'))
  assert(old.every(key=>car(false,key).state.best===0))
  console.log('Solo',best.toFixed(3),[...records.keys()],'separate from',old.join(','))
}
function race(spectator){
  const ids=['amr26','sf26','w17','r26-27','amr26']
  const entries=ids.map((model,i)=>({model,player:!spectator&&i===0,driver:i===4?7:i,pace:1,attackLevel:1}))
  const gp=env.makeGrandPrix(entries,1,1414),drive=spectator?()=>empty:keyboard(gp,env)
  assert.equal(gp.spectating,spectator)
  for(const a of gp.field){
    assert.equal(a.p.amr26,a.model==='amr26')
    if(a.p.amr26)close(a.offset,env.contactFor(a.p).offset)
  }
  const phases=new Set(),lamps=new Set(),storage=JSON.stringify([...records])
  for(let i=0;i<500*120&&gp.phase!=='results';i++){
    phases.add(gp.phase)
    if(gp.phase==='lights')lamps.add(gp.lights)
    gp.step(tick,drive())
  }
  const times=gp.order.map(a=>a.model+' '+a.finish?.toFixed(3))
  console.log(spectator?'Spectator':'Keyboard GP',[...phases],gp.phase,times.join(', '))
  assert.equal(gp.phase,'results')
  assert.deepEqual([...lamps],[0,1,2,3,4,5])
  assert(gp.field.every(a=>a.finish>0&&a.sessionBest>0))
  assert.equal(storage,JSON.stringify([...records]))
}
console.log(standalone?'Circuit/source':'Embedded',entry,'track',env.trackLength,'m, 120 Hz')
dimensions();regression();controls();pits();laps();race(false);race(true)
console.log('PASS')
