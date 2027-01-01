/* 2026-12-26 · Codex。展厅慢放的速度、换挡和能量样例，不作动力学计算。 */
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
const ceiling=[0,93,131,170,207,209*13000/11140,281,315,354]
// 190 毫秒是整段行程的展厅设定，前后翼共用同一控制量。车队问答未提供实测时序。
export const wingMS=190
export const slowWingMS=wingMS*10
const stages=[
  // 秒、车速、转向角、直道翼比例、功率、荷电量
  [0,  82,-11,0, 145,82],
  [1.2,128,-6,0, 245,80],
  [2.4,188,-1,0, 310,77],
  [3.3,223, 0,1, 350,73],
  [5.7,306, 0,1, 285,61],
  [7.4,344, 0,1, 110,52],
  [8.0,348, 0,1,  30,50],
  [8.5,327, 0,0,-117,53],
  [9.7,187, 3,0,-345,63],
  [10.8,88,16,0,-204,73],
  [11.4,86,17,0,  55,75],
  [13,143, 3,0, 232,69],
  [14,151,-2,0, -73,70],
  [15,107,-7,0,-293,78],
  [16,82,-11,0,145,82]
]

export const neutral=()=>({
  steer:0, roll:0, aero:0, service:0, brake:0, throttle:0,
  speed:0, gear:0, power:0, energy:69, rpm:4100, up:0, down:0, clutch:0, rain:.46, shroud:false, flags:false
})
export const example=()=>({...neutral(),speed:209,gear:5,rpm:11140,power:238})
export const gearAt=speed=>speed<1?0:speed>=ceiling[8]?8:ceiling.findIndex(v=>v>=speed)
export const revs=(speed,gear)=>gear?clamp(Math.round(13000*speed/ceiling[gear]),4700,13700):4100
export const litCount=rpm=>clamp(Math.floor((rpm-9300)/200)+1,0,15)
export const wrap=v=>((v+180)%360+360)%360-180
export const pull=t=>t<0 || t>.21?0:clamp(Math.min(t/.04,(.21-t)/.11),0,1)
export const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)

export function motionAt(seconds,reduced=false) {
  const time=seconds%16
  const k=stages.findIndex(row=>row[0]>time)
  const a=stages[k-1],b=stages[k],mix=ease((time-a[0])/(b[0]-a[0]))
  const read=i=>a[i]+(b[i]-a[i])*mix
  const speed=read(1),gear=gearAt(speed),power=read(4)
  const fraction=reduced?1:ease((time-a[0])*1000/wingMS)
  const aero=a[3]+(b[3]-a[3])*fraction
  return {speed,gear,power,steer:read(2),aero,energy:read(5),rpm:revs(speed,gear),
    throttle:Math.max(power/350,0),brake:Math.max(-power/350,0)}
}

export function panel(config,onChange) {
  const el=id=>document.getElementById(id)
  const state=example()
  const reduced=matchMedia('(prefers-reduced-motion: reduce)')
  const bindings=[
    ['steer','angle',1,v=>Number(v.toFixed(1))+'°'],
    ['roll','degrees',1,v=>Math.round(v)+'°'],
    ['aero','percent',100,v=>Math.round(v)+'%'],
    ['service','distance',100,v=>Math.round(v*config.service*10)+' mm'],
    ['clutch','travel',100,v=>Math.round(v)+'%'],
    ['brake','leftPedal',100,v=>Math.round(v)+'%'],
    ['throttle','rightPedal',100,v=>Math.round(v)+'%'],
    ['rain','lamp',100,v=>Math.round(v)+'%'],
    ['speed','velocity',1,v=>Math.round(v)+' km/h'],
    ['energy','charge',1,v=>Math.round(v)+'%'],
    ['power','deploy',1,v=>(Math.round(v)>0?'+':'')+Math.round(v)+' kW'],
    ['rpm','leds',1,v=>litCount(Math.round(v))+' / 15']
  ]
  const shiftAge={up:Infinity,down:Infinity}
  const keys=new Set()
  const travel=new Map()
  let savedService=null,discMode=false,priorBrake=null
  let running=false,paused=false,ticket=null,previous=0,playhead=0,uiTime=-Infinity
  const playing=()=>running || keys.size>0 || travel.size>0 || shiftAge.up<.21 || shiftAge.down<.21
  const limit=config.controls.Steer
  el('steer').min=limit[0]
  el('steer').max=limit[1]

  function refresh(fromKeys=false) {
    const now=performance.now()
    if(!playing() || fromKeys || now-uiTime>50){
      for(const [id,target,scale,format] of bindings){
        const slider=el(id),v=state[id]*scale
        slider.value=v
        el(target).value=format(v)
        const percent=(v-Number(slider.min))/(Number(slider.max)-Number(slider.min))*100
        const zero=slider.min<0?50:0
        slider.style.setProperty('--from',Math.min(zero,percent)+'%')
        slider.style.setProperty('--to',Math.max(zero,percent)+'%')
      }
      el('gear').textContent=state.gear||'N'
      el('current').textContent=Math.round(state.rpm)
      el('wing').textContent=state.aero>=.5?'切至弯道':'切至直道'
      el('tyre').textContent=state.service>.5?'装回轮组':'拆下轮组'
      el('shroud').setAttribute('aria-pressed',String(state.shroud))
      el('shroud').textContent=state.shroud?'显示制动罩':'隐藏制动罩'
      el('discCover').setAttribute('aria-pressed',String(state.shroud))
      el('discCover').textContent=state.shroud?'装回盘罩':'移开盘罩'
      el('flags').setAttribute('aria-pressed',String(state.flags))
      el('flags').textContent=state.flags?'结束自检':'旗灯自检'
      uiTime=now
    }
    onChange(state,playing(),running)
  }

  function playbackLabel(){
    el('demo').setAttribute('aria-pressed',String(running))
    el('demo').querySelector('span').textContent=running?'暂停':discMode?'转盘':'演示'
    el('demo').querySelector('use').setAttribute('href',running?'#i-pause':'#i-play')
    el('demo').title=discMode?'播放或暂停制动盘慢转 (P)':'播放或暂停机构演示 (P)'
  }

  function toggleDemo(enabled) {
    if(running===enabled)return
    running=enabled
    playbackLabel()
    if(running){
      // 播放和继续从按键时刻计时，排除上一帧或上次手动操作留下的空闲间隔。
      previous=performance.now()
      keys.clear()
      travel.clear()
      if(discMode)return schedule()
      state.service=0
      savedService=null
      state.clutch=0
      state.shroud=false
      state.flags=false
      schedule()
    }else refresh(true)
  }

  function changeGear(gear) {
    const target=clamp(gear,0,8)
    if(state.gear===target)return
    shiftAge[target>state.gear?'up':'down']=0
    state.gear=target
    state.rpm=revs(state.speed,target)
    schedule()
  }

  function changeSpeed(value) {
    const speed=clamp(value,0,350)
    state.speed=speed
    changeGear(gearAt(speed))
    state.rpm=revs(speed,state.gear)
  }

  function advanceWheel(dt) {
    const angular=state.speed/3.6/config.front.radius
    state.roll=wrap(state.roll+dt*angular*180/Math.PI/32)
  }

  function step(now) {
    ticket=null
    if(paused)return
    const elapsed=Math.max((now-previous)/1000,0)
    const dt=clamp(elapsed,.001,.09)
    previous=now
    if(running && discMode){
      // 20 秒一周，只改变轮轴滚转。放大贯孔时卡钳和盘罩的支承姿态不跟随。
      state.roll=wrap(state.roll+dt*18)
    }else if(running){
      playhead+=elapsed
      const frame=motionAt(playhead,reduced.matches)
      changeGear(frame.gear)
      Object.assign(state,frame)
      advanceWheel(dt)
    }
    if(keys.size){
      const dx=Number(keys.has('d'))-Number(keys.has('a'))
      const dy=Number(keys.has('w'))-Number(keys.has('s'))
      state.steer=clamp(state.steer+dt*25*dx,...limit)
      if(dy){
        changeSpeed(state.speed+dt*dy*(dy>0?56:96))
        state.power=state.speed>0?dy*300:0
        state.energy=clamp(state.energy-dt*dy*3.3,0,100)
        state.throttle=dy>0?1:0
        state.brake=dy<0?1:0
        advanceWheel(dt)
      }
    }
    // 快捷键展示行程。滑块随时接管，反向点击从当前姿态平滑返回。
    for(const [id,{from,to,start,duration}] of travel){
      const f=ease((now-start)/duration)
      state[id]=from+(to-from)*f
      if(f>=1)travel.delete(id)
    }
    // 和演示共用逐帧时间。高负载导致首帧延迟时，短促拨片动作也会实际绘出。
    for(const side of ['up','down']){
      shiftAge[side]+=dt
      state[side]=pull(shiftAge[side])
    }
    refresh()
    if(playing())schedule()
  }

  function schedule() {
    if(ticket!==null || paused)return
    const now=performance.now()
    if(now-previous>100)previous=now-16
    ticket=requestAnimationFrame(step)
  }

  function pause(value=true) {
    paused=value
    if(value){
      if(keys.has('w')||keys.has('s'))state.power=state.throttle=state.brake=0
      keys.clear()
      if(ticket!==null)cancelAnimationFrame(ticket)
      ticket=null
    }else{
      previous=performance.now()
      if(playing())schedule()
      refresh(true)
    }
  }

  function update(id,value) {
    toggleDemo(false)
    travel.delete(id)
    if(id==='speed')changeSpeed(value)
    else if(id==='power'){
      state.power=value
      state.throttle=Math.max(0,value/350)
      state.brake=Math.max(0,-value/350)
    }else state[id]=value
    refresh(true)
  }

  function move(id,time) {
    toggleDemo(false)
    const from=state[id],to=(travel.get(id)?.to??from)>=.5?0:1
    if(reduced.matches || from===to)return update(id,to)
    const duration=Math.max(id==='aero'?1:80,time*Math.abs(to-from))
    travel.set(id,{from,to,start:performance.now(),duration})
    schedule()
  }

  function tab(name) {
    const mechanics=name==='mechanics'
    el('mechanics').setAttribute('aria-pressed',String(mechanics))
    el('display').setAttribute('aria-pressed',String(!mechanics))
    el('dash').hidden=mechanics
    el('rig').hidden=!mechanics
    el('panel').scrollTop=0
  }

  function reset() {
    toggleDemo(false)
    keys.clear()
    travel.clear()
    Object.assign(state,neutral())
    savedService=null
    shiftAge.up=shiftAge.down=Infinity
    playhead=0
    refresh(true)
  }

  function brakeView(enabled) {
    if(!discMode && !enabled)return
    if(enabled!==discMode)toggleDemo(false)
    if(enabled){
      if(!discMode)priorBrake={steer:state.steer,shroud:state.shroud}
      keys.clear()
      state.steer=0
      state.shroud=false
    }else{
      Object.assign(state,priorBrake)
      priorBrake=null
    }
    discMode=enabled
    playbackLabel()
  }

  function serviceView(enabled) {
    // 拆轮机位按 Blender 的 78% 行程展示，离开时还原用户先前选择的轮距。
    if(enabled){
      toggleDemo(false)
      if(savedService===null)savedService=state.service
      travel.delete('service')
      state.service=.78
    }else if(savedService!==null){
      travel.delete('service')
      state.service=savedService
      savedService=null
    }
  }

  function key(k,down) {
    if(!'wasd'.includes(k) || k.length!==1)return
    if(down){
      toggleDemo(false)
      keys.add(k)
      schedule()
    }else if(keys.delete(k)){
      if(k==='w' || k==='s'){
        state.power=state.throttle=state.brake=0
        refresh(true)
      }
    }
  }

  for(const [id,,scale] of bindings)el(id).oninput=()=>update(id,Number(el(id).value)/scale)
  el('wing').onclick=()=>move('aero',wingMS)
  el('wingSlow').onclick=()=>move('aero',slowWingMS)
  el('tyre').onclick=()=>move('service',780)
  el('shroud').onclick=el('discCover').onclick=()=>{
    if(!discMode)return update('shroud',!state.shroud)
    state.shroud=!state.shroud
    refresh(true)
  }
  el('flags').onclick=()=>update('flags',!state.flags)
  el('zero').onclick=reset
  el('mechanics').onclick=()=>tab('mechanics')
  el('display').onclick=()=>tab('display')
  el('demo').onclick=()=>toggleDemo(!running)
  for(const [id,delta] of [['downshift',-1],['upshift',1]]){
    el(id).onclick=()=>{
      toggleDemo(false)
      changeGear(state.gear+delta)
      refresh(true)
    }
  }
  refresh()
  return {state,refresh,tab,pause,key,toggleDemo,serviceView,brakeView,
    get wing(){return {wingMS,slowWingMS,reduced:reduced.matches,active:travel.get('aero')?.duration??0}},
    get playing(){return running}}
}

