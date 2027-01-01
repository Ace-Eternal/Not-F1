function makeHUD(){
 const map=el('minimap'),ctx=map.getContext('2d');
 const trace=guide.path.filter(p=>p.s>=runStart&&p.s<=runFinish);
 // Orient the hairpin toward the left, so both approaches remain legible on a small screen.
 const transform=(x,z)=>[.78*x-.625*z,.625*x+.78*z];
 const line=trace.map(p=>transform(p.x,p.z));
 const X=line.map(p=>p[0]),Y=line.map(p=>p[1]);
 const xlo=Math.min(...X),xhi=Math.max(...X),ylo=Math.min(...Y),yhi=Math.max(...Y);
 const k=Math.min((map.width-36)/(xhi-xlo),(map.height-30)/(yhi-ylo));
 const convert=([x,y])=>[map.width*.5+k*(x-(xlo+xhi)/2),map.height*.5+k*(y-(ylo+yhi)/2)];
 const coords=line.map(convert);
 const tracePath=new Path2D();
 for(const [x,y] of coords)tracePath.lineTo(x,y);
 ctx.lineCap='round';ctx.lineJoin='round';
 function drawMap(p){
   ctx.clearRect(0,0,map.width,map.height);
   ctx.strokeStyle='#0a110ed9';ctx.lineWidth=17;ctx.stroke(tracePath);
   ctx.strokeStyle='#ffffffc9';ctx.lineWidth=8;ctx.stroke(tracePath);
   const at=clamp(Math.round((p.s-runStart)*2),0,coords.length-1);
   ctx.beginPath();for(let i=0;i<=at;i++)ctx.lineTo(...coords[i]);
   ctx.lineWidth=8;ctx.strokeStyle='#d9ff69';ctx.stroke();
   const [x,y]=convert(transform(p.x,p.z));
   ctx.beginPath();ctx.arc(x,y,10,0,Math.PI*2);ctx.fillStyle='#d9ff69';ctx.fill();ctx.strokeStyle='#122019';ctx.lineWidth=5;ctx.stroke();
   const [tx,ty]=coords[coords.length-1];
   for(let i=0;i<4;i++)for(let j=0;j<4;j++){
     ctx.fillStyle=(i+j)%2?'#080c0b':'white';ctx.fillRect(tx+i*5-10,ty+j*5-10,5,5)
   }
 }
 const labels={grass:'草地',asphalt:'沥青',kerb:'路肩',concrete:'混凝土'};
 const text=(id,v)=>{const item=el(id);if(item.textContent!==v)item.textContent=v};
 text('carName',carMeta[1]+' · '+carMeta[2]);
 let latest=0;
 return (v,ms)=>{
    if(!options.hud||ms-latest<20&&!dirty&&!run.ended)return;
    latest=ms;drawMap(v);
    text('speed',String(Math.round(Math.abs(v.speed)*3.6)));text('gear',v.started?(v.gear<0?'R':String(v.gear)):'N');
    text('camName',padNames[options.view]);text('elapsed',fmt(run.elapsed));
    text('remaining',Math.max(0,Math.ceil(runFinish-v.s))+' m');
    text('mode',options.watch?'示范驾驶':assist?'制动辅助 · G':'手动驾驶 · G');
    text('personal',run.valid?'最佳 '+(run.best?fmt(run.best):'—'):'本次无效');
    text('bank','横坡 '+(Math.abs(v.bank)*180/Math.PI).toFixed(1)+'°');
    text('material',labels[v.material]??'沥青');
    text('zone',v.s<38?'起点':v.s<175?'上坡接近':v.s<203.88?'入弯':v.s<344.52?v.material==='concrete'?'混凝土槽':v.material==='asphalt'?'外侧沥青':'大回旋弯':v.s<395?'出弯':'终点直道');
    el('rev').style.transform='scaleX('+clamp(v.rpm/dynamics.chassis.limitRPM,0,1)+')';
    el('gas').style.width=Math.round(v.throttle*100)+'%';el('brake').style.width=Math.round(v.brake*100)+'%';
    el('timeBar').style.width=clamp((v.s-runStart)/(runFinish-runStart)*100,0,100)+'%';
    el('pilot').hidden=v.started||options.watch;
    let msg=ms<helpUntil?help:'';
    if(v.rail||v.impact>.34)msg='碰到护栏　·　R 重跑';
    else if(v.wrongWay)msg='行驶方向相反　·　R 重跑';
    else if(!msg&&v.offWheels===4)msg='驶离赛道　·　R 重跑';
    else if(!msg&&options.watch)msg='示范驾驶　·　O 切回手动';
    else if(!msg&&v.started&&!assist&&v.speed>guide.at(v.s+4).speed+1.5&&v.s<341)msg='减速　·　S';
    else if(!msg&&v.started&&v.s>=167&&v.s<201)msg='左转进入混凝土槽';
    else if(!msg&&v.s>10&&v.s<16)msg='已到路段起点　·　R 重跑';
    if(touchLayout.matches)msg=msg.replace('R 重跑','暂停可重跑').replace('O 切回手动','暂停可返回手动驾驶').replace('减速　·　S','请制动减速');
    el('hint').hidden=!msg;text('hint',msg);
 };
}
function runStep(h){
 const v=state,prev=v.s;
 const auto=options.watch?guide.command(v,dynamics.chassis):null;
 // Braking assistance is controlled by the saved preference. It adds no steering or positional snaps.
 held.krBrake=0;held.krPower=1;
 if(assist&&!auto&&v.speed>4&&(held.has('KeyW')||held.has('ArrowUp'))){
   const goal=guide.at(v.s+v.speed*.21).speed;
   held.krPower=clamp(.17+(goal-v.speed)*.52,0,1);
   held.krBrake=clamp((v.speed-goal)*.24,0,.8);
 }
 dynamics.step(h,held,auto);
 if(!v.started)return;
 const crossed=s=>prev<s&&v.s>=s;
 const at=s=>run.elapsed+clamp((s-prev)/(v.s-prev),0,1)*h;
 if(v.offWheels===4&&run.valid){run.valid=false;run.reason='四轮离开赛道'}
 if((Math.abs(v.s-prev)>3||v.s>run.next+4)&&run.valid){run.valid=false;run.reason='跳过计时点'}
 if(crossed(run.next))run.next+=30;
 if(run.enter==null&&crossed(K.joints[0]))run.enter=at(K.joints[0]);
 if(run.exit==null&&crossed(K.joints[K.joints.length-1]))run.exit=at(K.joints[K.joints.length-1]);
 run.top=Math.max(run.top,v.speed);
 const end=crossed(runFinish);
 run.elapsed=end?at(runFinish):run.elapsed+h;
 v.lapTime=run.elapsed;
 if(end){
   if(run.next<=runFinish||run.enter==null||run.exit==null){run.valid=false;run.reason='跳过计时点'}
   run.ended=true;run.record=run.valid&&!options.watch&&(!run.best||run.elapsed<run.best);
   if(run.record){storeSetting(recordName(),run.elapsed);run.best=run.elapsed}
   menu('finish')
 }
}
function renderDrive(dt){
 const v=state;
 car.root.position.set(v.x,v.y,v.z);
 car.root.rotation.set(v.slope,-v.yaw,v.bank,'YXZ');
 car.update(dt,v,clock);
 if(model==='sf26')sf26Track.value=.21;
 if(car.helmet)car.helmet.visible=!car.hideHead&&options.view!==1;
 if(car.cabin)car.cabin.update(dt,v,clock,options.view===1);
 if(finder.active)finder.place();else placeCamera(v,options.view,dt,snap);
 followLight(v);
 site.update(camera,quality,v);overlay.update(v,lineOn&&options.hud);
 barriers.update?.(camera,quality,frame);
 forest.update(camera,quality,frame);
 scene.updateMatrixWorld();updateTangent(car.root);
 renderer.shadowMap.needsUpdate=snap||frame%(quality===0?4:quality===1?2:1)===0;
 const old=scene.matrixWorldAutoUpdate;
 scene.matrixWorldAutoUpdate=false;
 try{
   karMirror?.update(snap);
   if(car.reflect)car.reflect(v,snap,quality===2?1:quality?4:7);
   car.mirrors?.(options.view===1,snap,quality===2?2:quality?3:5,!snap&&quality===0&&frame%2!==0);
   film.render(dt,0);
 }finally{scene.matrixWorldAutoUpdate=old}
 drawHUD(v,performance.now());audio.update(v,clock,options);frame++;snap=dirty=false;
}
let drawHUD;
function tick(ms){
 if(finder.active){finder.tick();requestAnimationFrame(tick);return}
 const delta=lastTime?Math.min(.15,Math.max(0,(ms-lastTime)*.001)):0;lastTime=ms;
 if(!options.paused){
   acc+=delta;clock+=delta;
   while(acc+1e-10>=1/120&&!options.paused){
     acc-=1/120;readTurn(acc<1/120?Infinity:ms-acc*1000);
     runStep(1/120)
   }
   renderDrive(delta);
 }else if(dirty)renderDrive(0);
 requestAnimationFrame(tick);
}
async function bootSection(){
 await loadResources();
 guide=makeGuide();site=makeKarussellSite();overlay=makeGuides(guide);
 barriers=makeKarussellRails(scene);forest=await makeKarussellForest(scene);
 forest.setCastShadow(false);
 delete krRuntime.maps;delete krRuntime['vd-woodland'];delete krRuntime['vd-materials'];
 dynamics=carPhysics();state=dynamics.state;
 state.steeringMode=speedProfile;
 audio=makeAudio();film=makeFilm();film.resize(quality);placeCamera=makeCameras();
 tell('正在装配 '+carMeta[2]+' 与林间光照');
 car=garage[selection]=factories[selection]();scene.add(car.root);
 if(car.ready===false||model==='e20'){
   const until=performance.now()+45000;
   while(!car.ready){
     if(car.loadError||performance.now()>until)throw car.loadError??Error('车辆加载超时');
     await new Promise(resolve=>setTimeout(resolve,20))
   }
 }
 useSF26Finish(car.root);useBodyLight(car.root);
 finder=makePhotoMode();
 const shoot=location.hash.endsWith('-photo');
 drawHUD=makeHUD();setupControls();restart(shoot||location.hash.endsWith('-demo'));
 if(shoot){
   // Advance the actual driving controller to the entry of the concrete
   // trough. This is a demonstration and can never submit a lap record.
   for(let i=0;i<4800&&state.s<234&&!run.ended;i++){clock+=1/120;runStep(1/120)}
   finder.open();finder.tick()
 }else renderDrive(0);
 storeSetting('car',model);
 boot.remove();boot=null;
 window.dispatchEvent(new Event('karussell-ready'));
 requestAnimationFrame(tick);
}
