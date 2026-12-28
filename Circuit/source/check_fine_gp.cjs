/* Real-time, offline Grand Prix check. Preserve the game's RAF, fixed step,
   adaptive resolution, director and HUD. The seed only fixes driver behaviour.
   VD_STAGE=lights skips formation before sampling. Default: start from the grid.
   Stress options affect only this throwaway page. Extra drivers have independent
   physics, AI, wheels and paint. The setup UI remains the normal five slots.
   VD_FIELD can name up to twenty entries. VD_COPIES repeats the list.
   VD_DENSE=1 increases tessellation of the trackside construction meshes. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {withGame,edit}=require('./browser.cjs');
const {stats,rounded}=require('./frame_stats.cjs');
const env=process.env;
const field=(env.VD_FIELD||'sf26,rb22,rb20,r26,w11').split(',');
const test={copies:Number(env.VD_COPIES||1),dense:env.VD_DENSE==='1',seed:Number(env.VD_SEED||42),stage:env.VD_STAGE||'grid',
  seconds:Number(env.VD_SECONDS||0),sound:env.VD_SOUND==='1',
  view:env.VD_VIEW===undefined?null:Number(env.VD_VIEW),seat:Number(env.VD_SEAT||1)};
function observe(test){
 const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 const label=document.querySelector('#vd97 .graphics span'),rows=[];
 options.sound=test.sound;options.music=false;
 let previous,previousFrame,begin,started,resolve,reject;
 // Only this test page wraps tick, before its first RAF is scheduled.
 // Measure synchronous work through draw submission, without a GPU fence.
 const runTick=tick;
 let tickStamp,callbackLagMs,tickMs;
 tick=function(t){
   const entered=performance.now();
   runTick(t);
   tickMs=performance.now()-entered;
   callbackLagMs=entered-t;tickStamp=t
 };
 const done=new Promise((ok,bad)=>{resolve=ok;reject=bad});
 window.vdTool={done,device:{renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),
   browser:navigator.userAgent,css:[innerWidth,innerHeight],dpr:devicePixelRatio},
   // Do the optional accelerated pre-roll before the last async boundary
   // of race preparation. Doing it in start() can backdate the first RAF
   // timestamp by the entire time spent simulating the formation lap.
   advance(gp){
     for(let i=0;gp.phase!=='lights'&&i<24000;i++){
       gp.step(1/120,held);clock+=1/120
     }
     if(gp.phase!=='lights')throw Error('Formation did not finish')
   },
   start(){
     const gp=grandPrix;
     renderer.info.autoReset=false;
     if(test.view!==null){options.view=test.view;gp.auto=false}
     if(test.seat!==1)gp.auto=false;
     if(gp.me.index+1!==test.seat)throw Error('Wrong initial grid seat');
     started=performance.now();requestAnimationFrame(sample)
   }
 };
 function sample(t){
   const gp=grandPrix;
   if(tickStamp!==t)return reject(Error('Sampler and game tick used different RAF timestamps'));
   if(!gp||quality!==2||label.textContent!=='FINE'||document.hidden||gl.isContextLost())
     return reject(Error('Interrupted FINE run'));
   if(previous===undefined)begin=t;
   else{
     if(frame!==previousFrame+1||state!==gp.state||carKeys[selection]!==gp.me.model)
       return reject(Error('Missed paint or wrong camera subject'));
     rows.push([+(t-previous).toFixed(3),+state.s.toFixed(2),gp.phase,film.viewport.z,film.viewport.w,
       fineLoad,options.view,gp.me.model,+(performance.now()-started).toFixed(2),gp.me.index+1,
       renderer.info.render.calls,renderer.info.render.triangles,
       renderer.info.programs.length,renderer.info.memory.geometries,renderer.info.memory.textures,
       +callbackLagMs.toFixed(3),+tickMs.toFixed(3)]);
   }
   renderer.info.reset();previous=t;previousFrame=frame;
   if(gp.phase==='results'||test.seconds&&t-begin>=1000*test.seconds)
     return resolve({rows,output:[canvas.width,canvas.height],error:gl.getError(),
       phase:gp.phase,finish:gp.field.map(a=>a.finish),field:gp.field.map(a=>a.model)});
   if(t-begin>350000)return reject(Error('Race did not finish'));
   requestAnimationFrame(sample)
 }
}
async function main(){
 assert(field.length>=2&&field.every(k=>/^[a-z0-9-]+$/.test(k)));
 const editable=field.slice(0,5);
 assert(Number.isInteger(test.copies)&&test.copies>=1&&field.length*test.copies<=20);
 const expected=Array(test.copies).fill(field).flat();
 assert(Number.isInteger(test.seat)&&test.seat>=1&&test.seat<=expected.length);
 assert(Number.isSafeInteger(test.seed)&&['grid','lights'].includes(test.stage));
 assert([null,0,1,2,4].includes(test.view)&&test.seconds>=0);
 await withGame({width:Number(env.VD_WIDTH||1512),height:Number(env.VD_HEIGHT||945),
  deviceScaleFactor:Number(env.VD_DPR||2),hash:'#spectate',
  init:()=>localStorage.setItem('vale-dourado.1997.graphics','fine'),
  modify:src=>{
    let s=env.VD_GAME?fs.readFileSync(env.VD_GAME,'utf8'):src;
    if(expected.length>editable.length){
      const anchor='// Compact, single-file editions decode only requested cars.';
      const extra=JSON.stringify(expected.slice(editable.length));
      // Feed the extra cars through the same asset loader, physics and AI.
      // Reuse the first five driver profiles, with distinct driver IDs.
      s=edit(s,anchor,'for(const model of '+extra+')entries.push({...entries[entries.length%'+
        editable.length+'],model,driver:entries.length+5});\n     '+anchor);
      if(test.seat>editable.length)
        s=edit(s,'gp.me=gp.field[first];','gp.me=gp.field['+(test.seat-1)+'];')
    }
    if(test.dense){
      s=edit(s,'tube=new T.CylinderGeometry(.5,.5,1,7)','tube=new T.CylinderGeometry(.5,.5,1,14)');
      s=edit(s,'drum=new T.CylinderGeometry(.5,.5,1,20)','drum=new T.CylinderGeometry(.5,.5,1,40)');
      s=edit(s,'ball=new T.SphereGeometry(.5,9,6)','ball=new T.SphereGeometry(.5,18,10)')
    }
    s=edit(s,'makeGrandPrix(entries,laps,Math.floor(Math.random()*0x7fffffff))','makeGrandPrix(entries,laps,'+test.seed+')');
    if(test.stage==='lights'){
      const anchor='old??={selection,dynamics,view:options.view,hud:options.hud};';
      const prepare='await raceCars.prepare(gp);';
      if(s.includes(prepare))s=edit(s,prepare,'vdTool.advance(gp);'+prepare);
      else s=edit(s,anchor,'vdTool.advance(gp);await new Promise(requestAnimationFrame);'+anchor)
    }
    s=edit(s,'dismiss()\n   }catch(e){','dismiss();vdTool.start()\n   }catch(e){');
    return edit(s,'tick(0);','('+observe.toString()+')('+JSON.stringify(test)+');tick(0);')
  }},async page=>{
    const device=await page.evaluate(()=>vdTool.device);
    console.log(JSON.stringify({device,field,test}));
    await page.selectOption('#gpCount',String(editable.length));
    await page.selectOption('#gpLaps','1');
    for(const [i,key] of editable.entries()){
      await page.locator('.gpModel').nth(i).selectOption(key,{timeout:5000})
    }
    if(test.seat>1&&test.seat<=editable.length)await page.click('[data-pos="'+(test.seat-1)+'"] [data-do=position]');
    const launch=Date.now();
    await page.click('.gpStart');
    await page.waitForFunction(()=>document.getElementById('gpPanel').hidden,undefined,{timeout:90000});
    const prepareMs=Date.now()-launch;
    const {rows,...info}=await page.evaluate(()=>vdTool.done);
    assert(!info.error&&rows.length>1);assert.deepEqual(info.field,expected);
    if(!test.seconds)assert(info.finish.every(t=>t>0));
    const sizes={},phases={};
    for(const row of rows){
      const key=row[3]+'x'+row[4];sizes[key]=(sizes[key]||0)+1;
      (phases[row[2]]??=[]).push(row)
    }
    const avg=i=>Math.round(rows.reduce((total,r)=>total+r[i],0)/rows.length);
    const report={...info,prepareMs,measured:stats(rows),sizes,calls:avg(10),triangles:avg(11),
      fullPercent:rounded(100*(sizes[info.output.join('x')]||0)/rows.length),
      phases:Object.fromEntries(Object.entries(phases).filter(([,v])=>v.length>1).map(([k,v])=>[k,stats(v)]))};
    console.log(JSON.stringify(report));
    if(env.VD_LOG)fs.writeFileSync(env.VD_LOG,JSON.stringify({device,test,report,
      columns:['ms','station','phase','sceneWidth','sceneHeight','load','view','model','wallMs','seat','calls','triangles',
        'programs','geometries','textures','callbackLagMs','tickMs'],rows}));
    if(env.VD_MIN_FPS){
      const minimum=Number(env.VD_MIN_FPS);
      assert(report.measured.low1s>=minimum&&(minimum!==60||!report.measured.below60),
        'Worst rolling second '+report.measured.low1s+' FPS')
    }
  })
}
main().catch(e=>{console.error(e);process.exitCode=1});
