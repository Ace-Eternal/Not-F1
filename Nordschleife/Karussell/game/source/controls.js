function fmt(t){
 const ms=Math.max(0,Math.round(t*1000));
 return Math.floor(ms/60000)+':'+String(Math.floor(ms/1000)%60).padStart(2,'0')+'.'+String(ms%1000).padStart(3,'0');
}
const touchLayout=matchMedia('(pointer:coarse),(max-width:760px)');
let assist=readSetting('braking','1')==='1',lineOn=readSetting('guide','0')==='1';
let speedProfile=clamp(Number(readSetting('turn','1'))||0,0,2);
let run=null,switching=false,guide,overlay,site,acc=0,clock=0,lastTime=0;
let help='',helpUntil=0;
function note(msg,duration=2){
  help=msg;helpUntil=performance.now()+duration*1000;dirty=true
}
function recordName(){return 'best-v1.'+model+'.'+(assist?'brake':'manual')}
function getBest(){const t=Number(readSetting(recordName(),''));return t>0&&t<3600?t:0}
const padNames=['跟车','驾驶舱','场边','鼻翼','俯视'];
const keysDown=new Set(),contacts=new Map();
function releaseInputs(){
  keysDown.clear();contacts.clear();clearInput();
  held.krPower=1;held.krBrake=0;
  document.querySelectorAll('#mobile button').forEach(b=>b.classList.remove('pressed'));
}
function syncPaused(flag){
  options.paused=flag;releaseInputs();lastTime=acc=0;dirty=true;
  if(state)audio.update(state,clock,options);
  // Publish the final substep immediately, including when the HUD skipped a high-refresh frame.
  if(flag&&drawHUD)drawHUD(state,performance.now());
}
function restart(auto=false){
  options.watch=auto;dynamics.reset();state=dynamics.state;state.steeringMode=speedProfile;
  run={elapsed:0,best:getBest(),ended:false,valid:true,next:60,top:0,enter:null,exit:null,reason:'',assist,showTime:0};
  el('sheet').hidden=true;
  syncPaused(false);snap=true;clock=frame=0;helpUntil=0;
  if(auto)note(touchLayout.matches?'示范驾驶　·　暂停可返回手动驾驶':'示范驾驶　·　按 O 返回手动驾驶',2.4)
}
function changeCamera(){
  const cycle=[0,1,2,4];options.view=cycle[(cycle.indexOf(options.view)+1)%cycle.length];snap=dirty=true;
  storeSetting('camera',options.view);note(padNames[options.view],1.25)
}
function toggleAudio(){
  options.sound=!options.sound;
  if(options.sound)audio.start();
  storeSetting('audio',Number(options.sound));note(options.sound?'声音开启':'声音关闭');
  if(options.paused)menu();
}
function nextQuality(){
  quality=(quality+1)%3;storeSetting('quality',quality);film.resize(quality);
  snap=dirty=true;note('画质　'+['流畅','均衡','摄影'][quality]);
  if(options.paused)menu()
}
function toggleGuide(){
  lineOn=!lineOn;storeSetting('guide',Number(lineOn));note('参考线'+(lineOn?'开启':'关闭'));
  if(options.paused)menu()
}
function toggleAssist(){
  assist=!assist;storeSetting('braking',Number(assist));
  if(state.started&&!options.watch){run.valid=false;run.reason='途中切换制动辅助'}
  run.best=getBest();note('制动辅助'+(assist?'开启':'关闭'));
  if(options.paused)menu()
}
function fullscreen(){
 const e=document.documentElement;
 if(document.fullscreenElement||document.webkitFullscreenElement)(document.exitFullscreen||document.webkitExitFullscreen)?.call(document)?.catch?.(()=>{});
 else (e.requestFullscreen||e.webkitRequestFullscreen)?.call(e)?.catch?.(()=>note('浏览器未允许全屏'));
}
function swap(key){
  if(switching)return;
  if(key===model){restart();return}
  switching=true;storeSetting('car',key);
  const url=new URL(location.href);url.hash=key;
  try{history.replaceState(null,'',url)}catch{location.hash=key}
  location.reload();
}
const toVale=()=>new URL('../index.html#'+model,location.href).href;
const b=(cmd,text,cls='')=>'<button class="'+cls+'" data-do="'+cmd+'">'+text+'</button>';
function menu(page='pause'){
  if(switching)return;
  syncPaused(true);
  const body=el('panelBody'),title=el('panelTitle'),sheet=el('sheet');
  sheet.hidden=false;sheet.dataset.kind=page;
  if(page==='finish'){
    title.textContent=options.watch?'示范完成':'抵达终点';
    const through=run.enter!=null&&run.exit!=null?('　·　弯道 '+(run.exit-run.enter).toFixed(3)+' 秒'):'';
    body.innerHTML='<div id="resultTime">'+fmt(run.elapsed)+'</div>'+
      '<p>'+carMeta[1]+' '+carMeta[2]+'　·　最高 '+Math.round(3.6*run.top)+' km/h'+through+'</p>'+
      '<p>'+(options.watch?'示范不计入个人最佳':!run.valid?run.reason+'，本次不计入最佳成绩':run.record?'个人最佳　✓':'个人最佳　'+fmt(run.best))+'</p>'+
      '<div class="actions">'+b('reset','R　再跑一次','primary')+b('cars','V　换车')+b('auto','O　示范驾驶')+'<a href="../Garage/index.html#karussell">返回车库</a></div>';
  }else if(page==='cars'){
    title.textContent='选择赛车';
    body.innerHTML='<p>更换赛车后从起点出发</p><div id="cars">'+catalog.map(([key,brand,n,year])=>b('car:'+key,'<small>'+brand+' · '+year+'</small>'+n,key===model?'active':'')).join('')+
      '</div><div class="actions">'+b('return','返回')+'<a href="../Garage/index.html#karussell">打开车库</a></div>';
  }else{
    title.textContent=options.watch?'示范暂停':'暂停';
    body.innerHTML='<p class="touchHelp">左手控制转向，右手给油或制动，停稳后按住制动倒车。轻触右上角机位按钮切换视角。</p>'+
    '<p class="keyHelp">W 加速，S 制动，停稳后按住 S 倒车。A / D 转向，也可以使用方向键。空格为手刹。Shift 与 X 沿用所选车型的空气动力和动力控制。</p>'+
    '<p class="keyHelp">C 切换跟车、驾驶舱、场边和俯视机位。驾驶舱内拖动鼠标或按 Q / E 环顾，按住 Z 查看仪表。</p>'+
    '<div id="settings">'+b('brake','<kbd>G</kbd>制动辅助<b>'+(assist?'开':'关')+'</b>')+b('line','<kbd>L</kbd>参考线<b>'+(lineOn?'开':'关')+'</b>')+
    b('audio','<kbd>M</kbd>声音<b>'+(options.sound?'开':'关')+'</b>')+b('graphics','<kbd>K</kbd>画质<b>'+['流畅','均衡','摄影'][quality]+'</b>')+
    b('steer','转向响应<b>'+['柔和','标准','直接'][speedProfile]+'</b>')+b('fullscreen','<kbd>F</kbd>全屏')+b('photo','<kbd>J</kbd>赛道摄影')+
    '</div><p class="policy">制动辅助会在持续给油时提前减速，转向由你控制。成绩按车型和辅助模式分别保存。四轮驶离赛道、跳过计时点或途中切换辅助会使本次成绩失效。</p>'+
    '<div class="actions">'+b('resume','Esc　继续','primary')+b('reset','R　重新开始')+b('cars','V　选择赛车')+b('auto',options.watch?'O　手动驾驶':'O　示范驾驶')+
    '<a href="'+toVale()+'">Vale Dourado ↗</a><a href="../Garage/index.html#karussell">返回车库</a></div>'+
    '<p class="mini">H 隐藏仪表　·　<a style="display:inline;padding:0;border:0;font:inherit" href="../Nordschleife/Karussell/index.html">查看实测模型与航片</a>　·　<a style="display:inline;padding:0;border:0;font:inherit" href="../Nordschleife/Karussell/game/README.md">资料与署名</a></p>';
  }
  if(touchLayout.matches){
    for(const btn of body.querySelectorAll('.actions button'))btn.textContent=btn.textContent.replace(/^(Esc|[VOR])　/,'');
    body.querySelector('button[data-do=resume]')?.focus({preventScroll:true});
  }else (body.querySelector('button.primary')||body.querySelector('button'))?.focus({preventScroll:true});
  sheet.querySelector('.panel').scrollTop=0;
}
function resume(){
 if(run.ended){menu('finish');return}
 el('sheet').hidden=true;syncPaused(false);el('race').focus({preventScroll:true})
}
function action(a){
 if(switching)return;
 if(a.startsWith('car:'))return swap(a.slice(4));
 if(a==='return')return run.ended?menu('finish'):resume();
 if(a==='reset')return restart();
 if(a==='cars')return menu('cars');
 if(a==='auto'){if(options.sound)audio.start();return restart(run.ended||!options.watch)}
 if(a==='resume')return resume();
 if(a==='photo')return finder.open();
 if(a==='pause')return options.paused?resume():menu();
 if(a==='view')return changeCamera();
 if(a==='hud'){options.hud=!options.hud;el('ui').hidden=!options.hud;dirty=true;return}
 if(a==='fullscreen')return fullscreen();
 if(run.ended)return;
 if(a==='audio')return toggleAudio();
 if(a==='line')return toggleGuide();
 if(a==='brake')return toggleAssist();
 if(a==='graphics')return nextQuality();
 if(a==='steer'){speedProfile=(speedProfile+1)%3;state.steeringMode=speedProfile;storeSetting('turn',speedProfile);menu()}
}
function setupControls(){
 const shortcuts={KeyJ:'photo',KeyO:'auto',KeyC:'view',KeyR:'reset',KeyV:'cars',KeyK:'graphics',KeyM:'audio',KeyG:'brake',KeyL:'line',KeyH:'hud',KeyF:'fullscreen',Escape:'pause',KeyP:'pause'};
 const drive=new Set(['KeyW','KeyS','ArrowUp','ArrowDown','KeyQ','KeyE','KeyZ','Space','KeyX','ShiftLeft','ShiftRight']);
 function press(code,down,time){
   if(options.paused)return;
   if(options.watch&&(turnKeys.has(code)||drive.has(code)&&!['KeyZ','KeyQ','KeyE'].includes(code)))return;
   if(turnKeys.has(code))steerEvent({code,timeStamp:time},down);
   else if(down)held.add(code);else held.delete(code);
   if(down&&options.sound&&['KeyW','ArrowUp','KeyS','ArrowDown'].includes(code))audio.start()
 }
 addEventListener('keydown',e=>{
    if(e.metaKey||e.altKey||e.ctrlKey)return;
    if(finder.active){finder.key(e);return}
    if(shortcuts[e.code]){e.preventDefault();if(!e.repeat)action(shortcuts[e.code]);return}
    if(e.code==='Enter'&&run.ended&&el('sheet').dataset.kind==='finish'&&document.activeElement===document.body){action('reset');return}
    if(options.paused)return;
    if(turnKeys.has(e.code)||drive.has(e.code)){
      e.preventDefault();if(!e.repeat){keysDown.add(e.code);press(e.code,true,e.timeStamp)}
    }
 });
 addEventListener('keyup',e=>{keysDown.delete(e.code);if(!Array.from(contacts.values()).includes(e.code))press(e.code,false,e.timeStamp)});
 addEventListener('blur',()=>{releaseInputs();if(!options.paused&&state.started&&!run.ended)menu()});
 document.addEventListener('visibilitychange',()=>{if(document.hidden){releaseInputs();if(!options.paused&&state.started&&!run.ended)menu()}});
 el('sheet').onclick=e=>{
    const button=e.target.closest('button[data-do]');
    if(button)action(button.dataset.do);else if(e.target===el('sheet'))resume()
 };
 for(const [k,a] of [['pick','cars'],['demo','auto'],['view','view'],['pause','pause']]){
   el(k).onclick=e=>{e.currentTarget.blur();action(a)}
 }
 for(const bt of document.querySelectorAll('[data-key]')){
   const code=bt.dataset.key;
   bt.onpointerdown=e=>{
      e.preventDefault();if(options.paused)return;
      bt.setPointerCapture(e.pointerId);bt.classList.add('pressed');contacts.set(e.pointerId,code);press(code,true,e.timeStamp)
   };
   bt.onlostpointercapture=bt.onpointercancel=bt.onpointerup=e=>{
      if(!contacts.has(e.pointerId))return;
      contacts.delete(e.pointerId);
      if(!Array.from(contacts.values()).includes(code)){bt.classList.remove('pressed');if(!keysDown.has(code))press(code,false,e.timeStamp)}
   };
 }
 addEventListener('resize',()=>{if(finder.active){finder.size();return}film.resize(quality);dirty=snap=true});
}
