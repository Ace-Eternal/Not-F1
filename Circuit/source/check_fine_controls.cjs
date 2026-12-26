/* Deterministic coverage for the adaptive parts of FINE. These synthetic
   intervals exercise the controller only. Use check_fine.cjs for real FPS. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {edit,withGame}=require('./browser.cjs');
function controls(){
 const gl=renderer.getContext(),draw=renderer.render.bind(renderer);
 let mirrors=0,reflections=0,cubes=0;
 renderer.render=(object,eye)=>{
   if(object===scene&&eye!==camera){
     const target=renderer.getRenderTarget();
     if(eye===mirrorCamera)reflections++;
     else if(target?.isWebGLCubeRenderTarget)cubes++;
     else if(target?.width<512)mirrors++
   }
   draw(object,eye)
 };
 options.hud=options.sound=options.music=false;
 function frameAtSpeed(){
   dynamics.step(1/120,held);dynamics.step(1/120,held);
   clock+=1/60;paint(1/60)
 }
 function read(){
   if(gl.isContextLost()||gl.getError())throw Error('WebGL failed');
   return {quality,load:fineLoad,mode:document.querySelector('.graphics span').textContent,
     size:[film.viewport.z,film.viewport.w],output:[canvas.width,canvas.height],mirrors,reflections,cubes}
 }
 window.vdTool=([operation,n,dt])=>{
   mirrors=reflections=cubes=0;
   if(operation==='drive'){
     mountCar(n);options.view=1;options.watch=true;clearInput();startProLap();
     let i=0;
     while((!state.timing||state.s<560)&&i++<24000)dynamics.step(1/120,held);
     if(i>=24000)throw Error('Missed forest');
     snap=true;clock=i/120;performanceControl.sample(1/60);frameAtSpeed()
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
  await test('drive',4);
  full(await test('sample',200,1/60));
  full(await test('sample',1,.08));
  full(await test('sample',20,1/60));
  high(await test('sample',18,.028));
  full(await test('sample',420,1/120));
  high(await test('sample',16,1/30));
  full(await test('grid'));
  for(const id of [5,4,3,2,1,0]){
    await test('drive',id);
    const straight=await test('look','');
    if(id===5)assert(straight.cubes&&straight.mirrors&&straight.reflections);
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
  console.log('FINE pressure, recovery, six mirror rigs, probe scheduling, resize and mode changes OK')
}).catch(error=>{console.error(error);process.exitCode=1})
