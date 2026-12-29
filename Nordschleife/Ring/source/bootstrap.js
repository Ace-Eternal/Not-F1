async function loadResources(){
 tell('正在读取北环测绘数据与 '+carMeta[2]);
 await Promise.all([
   ...['kar-trees','ring-road','ring-land'].map(async key=>{await loadScript(key);await decodeKar(key)}),
   ...['vd-woodland','vd-materials','vd-gloves','vd-engines','kar-maps','ring-maps','sectors','driver'].map(loadScript)
 ]);
 sectorList=krRuntime.names;
 Object.assign(krRuntime.maps,krRuntime.ringMaps);delete krRuntime.ringMaps;
 tell('装配车辆、轮胎与驾驶舱');
 await Promise.all([prepareVehicle(),unpackMaps(krRuntime['vd-materials']).then(t=>scans=t),unpackMaps(krRuntime.maps).then(t=>maps=t)]);
 tell('正在生成森林与护栏');
}
async function launchRing(){
 await loadResources();
 site=makeRingSite();
 guide=makeGuide();overlay=makeGuides(guide);mountTelephotos();
 barriers=makeKarussellRails(scene);forest=await makeKarussellForest(scene);
 forest.setCastShadow(false);
 delete krRuntime.maps;delete krRuntime['vd-woodland'];delete krRuntime['vd-materials'];
 dynamics=carPhysics();state=dynamics.state;
 state.steeringMode=speedProfile;
 audio=makeAudio();film=makeFilm();film.resize(quality);placeCamera=makeCameras();
 tell('正在准备 '+carMeta[2]+' 和赛道环境光');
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
 const shoot=location.hash.endsWith('-photo')||ringQuery.get('view')==='photo';
 const initial=initialPoint();
 if(ringQuery.get('view')==='trackside')options.view=2;
 if(ringQuery.get('view')==='air')options.view=4;
 drawHUD=makeHUD();setupControls();restart(shoot||location.hash.endsWith('-demo'),initial.s);
 if(shoot){
   // Use the actual 120 Hz driver to reach the selected photographic section.
   let aim=ringQuery.has('m')?initial.s:initial.where.photo;
   const advance=wrapStation(aim-initial.s);
   if(advance<550)for(let i=0;i<6300&&stationDelta(state.s,initial.s)<advance-.001;i++){clock+=1/120;runStep(1/120)}
   finder.open();finder.tick()
 }else renderDrive(0);
 storeSetting('car',model);
 boot.remove();boot=null;
 window.dispatchEvent(new Event('nordschleife-ready'));
 requestAnimationFrame(tick);
}
