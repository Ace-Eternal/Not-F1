let lastReflection=false,lastShadow=-1,lastRoadTime=-1,fineLoad=0;
const roadEye=vec();
function paint(dt,vehicle=state){
 if(grandPrix?.spectating){raceUI.direct();vehicle=grandPrix.state}
 const state=vehicle.x01&&options.inspect&&options.studio?x01Portrait(vehicle):vehicle;
 // Static exports read each complete index buffer directly after paint().
 const onTrack=state.started&&!options.inspect&&!woodlandTrip;
 const fineDrive=onTrack&&quality===2&&!options.paused;
 const load=fineDrive?fineLoad:0;
 streamGround(state,onTrack);
 trimStrips(wrap(state.s),onTrack);
 alignCar(dt,state);
 raceCars.driverShadow(onTrack);
 if(options.inspect)inspection.orbit(state,dt);else placeCamera(state,options.view,dt,snap);
 if(grandPrix)raceCars.update(dt);
 if(state.rb14&&options.inspect&&options.studio){
   (rb14Studio??=makeRB14Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.w17&&options.inspect&&options.studio){
   (w17Studio??=makeW17Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.mac26&&options.inspect&&options.studio){
   (mac26Studio??=makeMAC26Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.w14&&options.inspect&&options.studio){
   (w14Studio??=makeW14Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.sf26&&options.inspect&&options.studio){
   (sf26Studio??=makeSF26Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.rb22&&options.inspect&&options.studio){
   (rb22Studio??=makeRB22Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.rb20&&options.inspect&&options.studio){
   (rb20Studio??=makeRB20Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.mp421&&options.inspect&&options.studio){
   (mp421Studio??=makeMP421Studio())();
   lastReflection=false;lastShadow=-1;
 }else{
 followLight(state);
 nature(clock,camera,quality,load);
 paddock(clock,state.started,camera);effects(dt,state,clock,camera);
 const grid=!grandPrix&&!state.started&&!options.inspect&&!woodlandTrip&&raceCars.prepareGrid();
 const matricesReady=districts.update(clock,camera,quality,load);
 const dist=Math.abs(relative(state.s));
 lightAt(state.s);
 const planar=dist<178||quality>0;
 roadUniforms.reflectStrength.value=planar?1:0;
 renderer.shadowMap.needsUpdate=snap||lastShadow<0||frame-lastShadow>=(state.started?(quality?1:2):4);
 if(renderer.shadowMap.needsUpdate)lastShadow=frame;
 // A camera cut invalidates the projection immediately. During motion the
 // matrix stored with the road texture reprojects it between captures.
 const cut=options.view===2&&roadEye.distanceToSquared(camera.position)>16;
 // The chrome car has a third secondary view. During a cockpit run put
 // the cube face, road and rear-view feed on three consecutive frames.
 const cycle=fineDrive&&car.reflect&&options.view===1?3:2;
 const due=fineDrive
   ?frame%cycle===1&&clock-lastRoadTime>=[.023,.042,.057,.074][load]
   :frame%(state.started?[6,4,2][quality]:6)===(state.started?1:0);
 // No object moves between the reflection and beauty passes. Reuse the
 // world matrices, including the driver's joints and all static buildings.
 if(!matricesReady)scene.updateMatrixWorld();
 const auto=scene.matrixWorldAutoUpdate;
 scene.matrixWorldAutoUpdate=false;
 try{
   if(car.reflect)car.reflect(state,snap,quality===2?cycle:undefined);
   if(car.mirrors){
     const cockpit=!options.inspect&&options.view===1;
     const defer=cockpit&&!snap&&fineDrive&&(due||state.x01&&frame%cycle!==2);
     if(!defer||carKeys[selection]!=='f97')car.mirrors(cockpit,snap,cycle,defer)
   }
   if(planar&&(snap||!lastReflection||cut||(options.inspect&&frame%(quality?2:4)===0)||due)){
     if(load>=2)mirrorCamera.layers.disable(5);else mirrorCamera.layers.enable(5);
     capturePlane();roadEye.copy(camera.position);lastRoadTime=clock
   }
   lastReflection=planar;
   paddock.primary();
   if(grandPrix)raceCars.primary();
   film.render(dt,load)
 }finally{
   if(grid)scene.remove(grid);
   scene.matrixWorldAutoUpdate=auto
 }
 }
 if(boot){boot.remove();boot=null}
 drawHUD(state,clock,options);raceUI.draw();audio.update(state,clock,options);
 frame++;snap=dirty=false;
}
function tick(ms){
 let elapsed=lastTime?Math.max(0,(ms-lastTime)*.001):0;lastTime=ms;
 if(options.paused){
  if(dirty)paint(0);
 }else{
  let dt=Math.min(.18,elapsed);clock+=dt;acc+=dt;
  while(acc+1e-9>=1/120){
   acc-=1/120;
   // RAF timestamps can predate a key event delivered just before this
   // callback. Sample that input on the last substep of this frame.
   readTurn(acc+1e-9<1/120?Infinity:ms-acc*1000);
   dynamics.step(1/120,held)
  }
  performanceControl.sample(elapsed);
  paint(dt);
 }
 requestAnimationFrame(tick);
}

// Keep a stable driving budget. Moving the camera over a parked car always
// restores the full inspection mesh. The timing loop itself stays at 120 Hz.
function makePerformanceControl(){
 const key='vale-dourado.1997.graphics',choices=['auto','fast','fine'];
 let mode=0;
 try{mode=Math.max(0,choices.indexOf(localStorage.getItem(key)))}catch{}
 const tools=document.querySelector('#vd97 .tools');
 const button=document.createElement('button'),style=document.createElement('style');
 style.textContent=`
 #vd97 .tools .graphics{position:absolute;right:0;top:calc(100% + 7px);width:auto;height:27px;border-radius:4px;padding:0 9px;display:flex;gap:7px;align-items:center;color:#f4f1e7;font:bold 10px Arial;letter-spacing:.7px;white-space:nowrap}
 #vd97 .graphics kbd{color:#ffc050;font:bold 11px Arial}
 #vd97 .graphics small{color:#c6dad8;font:10px Menlo,monospace;letter-spacing:0}
 #vd97 .tools .graphics:hover{background:#162025}
 `;
 document.head.append(style);
 button.className='graphics';button.type='button';button.setAttribute('aria-keyshortcuts','K');
 button.innerHTML='<kbd>K</kbd><span></span><small></small>';tools.append(button);
 const label=button.querySelector('span'),readout=button.querySelector('small');
 let elapsed=0,count=0,missed=0,driving=-1,automatic=1,cooldown=0,good=0;
 let span=0,frames=0,late=0,fast=0,longest=0,highHz=0,settled=0;
 function resetBudget(){span=frames=late=fast=longest=highHz=settled=fineLoad=0}
 // Respond to sustained pressure before the slower FPS readout catches up.
 // A single long frame (e.g. changing a camera) must not soften the picture.
 function budget(dt){
   const interval=Math.min(.042,dt);
   span+=interval;frames++;longest=Math.max(longest,interval);
   if(dt>.021)late++;if(dt<.012)fast++;
   if(span<.133||frames<4)return;
   const mean=span/frames,trimmed=(span-longest)/(frames-1);
   // Reserve a little time on high-refresh displays. Learn the cadence
   // from actual short frames, so a steady 60 Hz panel keeps full detail.
   highHz=fast>=3?2.4:Math.max(0,highHz-span);
   if(late>=2&&mean>.0149||highHz&&trimmed>.0147){
     fineLoad=Math.min(3,fineLoad+(mean>.0215?2:1));settled=0
   }else if(fineLoad){
     if(mean<.0134||!highHz&&mean<.01698&&!late)settled+=span;
     else settled=0;
     // A 60 Hz screen cannot report more headroom even with a fast GPU.
     if(settled>=(mean<.0134?.64:3.2)){fineLoad--;settled=0}
   }
   span=frames=late=fast=longest=0
 }
 function reset(){elapsed=count=missed=0}
 function use(q){
   if(q===quality)return;
   quality=q;film.resize(q);dirty=snap=true;lastReflection=false;lastShadow=-1;
   reset();good=0
 }
 function select(){
   const inspecting=options.inspect||!!woodlandTrip;
   use(inspecting?2:mode===2?2:mode===1?0:automatic);
   label.textContent=['AUTO','FAST','FINE'][mode];
   button.title=['自动调节','优先流畅','优先画质'][mode]+' · 点击或按 K 切换';
   button.setAttribute('aria-label',button.title)
 }
 function cycle(){
   mode=(mode+1)%choices.length;
   try{localStorage.setItem(key,choices[mode])}catch{}
   automatic=1;good=cooldown=0;reset();resetBudget();select();button.blur()
 }
 button.onclick=cycle;
 addEventListener('keydown',e=>{
   if(e.code==='KeyK'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.repeat&&!options.inspect&&!woodlandTrip)cycle()
 });
 function sample(dt){
   const active=options.inspect||woodlandTrip?2:state.started?1:0;
   if(active!==driving){
     driving=active;reset();resetBudget();select();return
   }
   if(!dt||document.hidden){reset();resetBudget();return}
   if(mode===2&&active===1)budget(dt);
   elapsed+=dt;count++;missed+=dt>.023?1:0;
   if(elapsed<.72)return;
   const fps=count/elapsed;
   readout.textContent=Math.round(fps)+' FPS';
   if(mode===0&&active!==2){
     // Hysteresis prevents level changes on every other corner.
     cooldown=Math.max(0,cooldown-elapsed);
     if(automatic===1&&(fps<50||missed>count*.24)){
       automatic=0;cooldown=8;use(0)
     }else if(automatic===0){
       good=fps>58&&missed<=1?good+elapsed:0;
       if(!cooldown&&good>=6){automatic=1;use(1)}
     }
   }
   reset()
 }
 return {sample}
}
const performanceControl=makePerformanceControl();
