/* Deterministic coverage for the adaptive parts of FINE. These synthetic
   intervals exercise the controller only. Use check_fine.cjs for real FPS. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {edit,withGame}=require('./browser.cjs');
function controls(){
 const gl=renderer.getContext(),draw=renderer.render.bind(renderer);
 const stands=paddock.layout(),shapes=new Set(),spectators=new Set();
 for(const {mesh,geom,far} of stands){
   shapes.add(geom.attributes.position);shapes.add(far.attributes.position);
   for(const key of ['jersey','faceTone','denim']){
     const colour=geom.attributes[key];
     if(!colour||colour.count!==mesh.count||far.attributes[key]!==colour||spectators.has(colour))
       throw Error('Invalid spectator attribute '+key);
     spectators.add(colour)
   }
 }
 if(!stands.length||shapes.size>=stands.length)throw Error('Missing shared spectator geometry');
 let traversals=0;
 const updateWorld=scene.updateMatrixWorld.bind(scene);
 scene.updateMatrixWorld=force=>{traversals++;return updateWorld(force)};
 const direct=renderer.renderBufferDirect.bind(renderer);
 let mirrors=0,reflections=0,cubes=0,samples=0,contact=false,forest=0,vehicle=0;
 renderer.renderBufferDirect=(eye,world,geometry,material,mesh,group)=>{
   if(mesh.layers.mask===(1<<6)){
     if(!material.isMeshDepthMaterial)throw Error('Sun caster in colour pass: '+mesh.name);
     if(mesh.isInstancedMesh&&mesh.count>0)forest++;
     if(mesh.name==='Sun silhouette'&&geometry.drawRange.count>0)vehicle++
   }
   return direct(eye,world,geometry,material,mesh,group)
 };
 renderer.render=(object,eye)=>{
   if(object===scene&&eye===camera)samples=renderer.getRenderTarget()?.samples||0;
   if(!renderer.getRenderTarget()&&object.material?.uniforms?.contactEnabled)
     contact=object.material.uniforms.contactEnabled.value===1;
   if(object===scene&&eye!==camera){
     const target=renderer.getRenderTarget();
     if(eye===mirrorCamera)reflections++;
     else if(target?.isWebGLCubeRenderTarget)cubes++;
     else if(target?.width<=512)mirrors++
   }
   draw(object,eye)
 };
 options.hud=options.sound=options.music=false;
 function frameAtSpeed(){
   dynamics.step(1/120,held);dynamics.step(1/120,held);
   traversals=0;clock+=1/60;paint(1/60);
   if(traversals!==1)throw Error('Expected one scene transform update per frame, saw '+traversals)
 }
 function checkWing(){
   const flap=car.root.getObjectByName('Servo flap'),rods=[];
   car.root.traverse(m=>{if(m.isMesh&&m.userData.independentTransform)rods.push(m)});
   if(!flap||rods.length!==2)throw Error('Missing X01 wing actuators');
   for(const wing of [-1,0,1]){
     car.update(0,{...state,wing},clock);
     flap.updateMatrix();
     for(const rod of rods){
       rod.updateMatrix();
       const x=Math.sign(rod.position.x)*.258;
       const base=vec(0,-.25,0).applyMatrix4(rod.matrix);
       const end=vec(0,.25,0).applyMatrix4(rod.matrix);
       const anchor=vec(x,.014,.123).applyMatrix4(flap.matrix);
       if(!rod.visible||!rod.castShadow||base.distanceTo(vec(x,.644,1.744))>1e-6||
          end.distanceTo(anchor)>1e-6)throw Error('Detached X01 actuator at wing '+wing)
     }
   }
   car.update(0,state,clock)
 }
 function read(){
   if(gl.isContextLost()||gl.getError())throw Error('WebGL failed');
   if(camera.layers.isEnabled(6))throw Error('Sun layer still active after paint');
   if(quality===2&&hdr===THREE.HalfFloatType&&(!contact||samples<2))
     throw Error('Missing FINE multisampling or contact shadows');
   return {quality,load:fineLoad,mode:document.querySelector('.graphics span').textContent,
     size:[film.viewport.z,film.viewport.w],output:[canvas.width,canvas.height],mirrors,reflections,cubes,forest,vehicle}
 }
 window.vdTool=async ([operation,n,dt])=>{
   mirrors=reflections=cubes=forest=vehicle=0;
   if(operation==='drive'){
     if(n==='sf26')await prepareSF26();
     if(n==='rb22')await prepareRB22();
     if(n==='rb14'||n==='rb14d')await prepareRB14(n);
     if(n==='w17')await prepareW17();
     if(n==='w14')await prepareW14();
     if(n==='mac26')await prepareMAC26();
     if(n==='r26'||n==='r26-27')await prepareAudi(n);
     if(!carKeys.includes(n))throw Error('Missing car '+n);
     mountCar(carKeys.indexOf(n));options.view=1;options.watch=true;clearInput();startProLap();
     let i=0;
     while((!state.timing||state.s<560)&&i++<24000)dynamics.step(1/120,held);
     if(i>=24000)throw Error('Missed forest');
     snap=true;clock=i/120;performanceControl.sample(1/60);frameAtSpeed();
     if(n==='x01')checkWing()
   }else if(operation==='arms'){
     const sleeves=[];
     car.root.traverse(m=>{
       if(m.isMesh&&m.parent.name.startsWith('Sleeve')&&m.userData.binding)sleeves.push(m)
     });
     if(sleeves.length<2)throw Error('Missing sleeves for '+carKeys[selection]);
     const parked=sleeves.map(m=>m.geometry.attributes.position.array.slice());
     let travel=0;
     for(const steer of [-.21,0,.21]){
       car.update(1/120,{...state,steer},clock);
       for(const [k,m] of sleeves.entries()){
         const {position,normal}=m.geometry.attributes;
         if(normal.normalized||!(normal.array instanceof Float32Array))throw Error('Packed live normal');
         for(let i=0;i<normal.array.length;i+=3){
           const len=Math.hypot(normal.array[i],normal.array[i+1],normal.array[i+2]);
           if(!(len>.99&&len<1.01))throw Error('Invalid sleeve normal '+len+' on '+carKeys[selection]);
           travel=Math.max(travel,Math.abs(position.array[i]-parked[k][i]))
         }
       }
     }
     if(!(travel>.005))throw Error('Static sleeve on '+carKeys[selection]);
     car.update(1/120,state,clock)
   }else if(operation==='sample'){
     for(let i=0;i<n;i++)performanceControl.sample(dt);
     frameAtSpeed()
   }else if(operation==='look'){
     clearInput();if(n)held.add(n);
     for(let i=0;i<18;i++){
       const before=mirrors+reflections+cubes;
       frameAtSpeed();
       if(state.mp421&&!n&&mirrors+reflections+cubes>before+1)throw Error('Overlapping MP4-21 secondary views')
     }
   }else if(operation==='grid'){
     clearInput();options.watch=false;options.view=0;
     dynamics=carPhysics();state=dynamics.state;snap=true;
     performanceControl.sample(1/60);paint(0)
   }else paint(0);
   return read()
 }
}
withGame({hash:'#rb20',width:1512,height:945,deviceScaleFactor:2,
  init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
  modify:src=>edit(process.env.VD_GAME?fs.readFileSync(process.env.VD_GAME,'utf8'):src,
    'tick(0);','('+controls.toString()+')()')},async page=>{
  await page.waitForFunction(()=>!!window.vdTool);
  const test=(...args)=>page.evaluate(args=>vdTool(args),args);
  const full=r=>{assert.equal(r.load,0);assert.deepEqual(r.size,r.output)};
  const high=r=>{
    assert.equal(r.quality,2);assert.equal(r.mode,'FINE');assert.equal(r.load,3);
    assert(r.size[0]<r.output[0]&&r.size[0]*r.size[1]>1600000)
  };
  const forest=await test('drive','rb20');
  assert(forest.forest&&forest.vehicle,'Missing tree or driver shadows');
  full(await test('sample',200,1/60));
  full(await test('sample',1,.08));
  full(await test('sample',20,1/60));
  high(await test('sample',18,.028));
  full(await test('sample',420,1/120));
  high(await test('sample',16,1/30));
  full(await test('grid'));
  for(const id of ['mp421','rb20','w11','x01','sf26','rb22','rb14','rb14d','w17','w14','mac26','r26','r26-27']){
    await test('drive',id);
    if(id!=='x01')await test('arms');
    const straight=await test('look','');
    if(id==='mp421')assert(straight.cubes&&straight.mirrors&&straight.reflections);
    for(const key of ['KeyQ','KeyE'])assert((await test('look',key)).mirrors>0,'Mirror '+id+' '+key);
    await test('look','KeyZ');
  }
  high(await test('sample',16,1/30));
  await page.setViewportSize({width:1250,height:760});
  await page.waitForFunction(()=>document.getElementById('race').width===Math.round(Math.sqrt(3184000*1250/760)));
  for(const mode of ['AUTO','FAST','FINE']){
    await page.keyboard.press('k');
    const selected=await test('paint');assert.equal(selected.mode,mode);full(selected)
  }
  console.log('FINE recovery, MSAA, shadows, shared crowd geometry, world transforms, thirteen mirror rigs, X01 actuators, sleeves, probes, resize and mode changes OK')
}).catch(error=>{console.error(error);process.exitCode=1})
