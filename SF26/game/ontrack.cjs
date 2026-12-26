// Run with the actual browser RAF clock to include mirrors, water, HUD, GPU
// passes and keyboard mode changes. No simulation step is supplied here.
const fs=require('node:fs'),run=require('./rigtest.cjs');
run('ontrack','sf26',async({p,wait,key,shot,status,assert,frames})=>{
 await wait(()=>sf.car.ready);
 if(process.env.FINE){await key('k');await key('k');await wait(()=>sf.status().quality===2)}
 await key('o');await wait(()=>sf.status().watch);
 await key('c');await wait(()=>sf.options.view===1);
 const r=await p.evaluate(async()=>new Promise((resolve,reject)=>{
   const t=performance.now(),gl=sf.renderer.getContext();
   const sets={frames:0,viewport:[innerWidth,innerHeight],active:0,drivingMode:document.querySelector('.graphics span').textContent,
      highestSpeedKmh:0,maxImpact:0,ground:{},levels:{},rates:[],maxWet:0,maxSteer:0,maxRack:0,
      up:0,down:0,brake:0,throttle:0,maxFront:0,maxRear:0,peakDeploy:0,peakRecovery:0,
      tyres:{},helmetVisible:0,gears:[],maxFrameMs:0};
   for(const corner of Object.keys(sf.car.patches))sets.tyres[corner]={min:10,max:0,water:0,sweep:0};
   let last=t,lastCheck=t,cc=0;
   function loop(){
     const car=sf.car,v=sf.state,r=car.rig,now=performance.now(),it=sets.frames++;
     sets.maxFrameMs=Math.max(sets.maxFrameMs,now-last);last=now;
     if(now-lastCheck>1000){sets.rates.push(Math.round((it-cc)*10000/(now-lastCheck))/10);lastCheck=now;cc=it}
     if(gl.isContextLost()||!car.ready||!v.sf26||now-t>230000)return reject(Error('Lap interrupted at '+v.s));
     sets.active+=+(v.drs>.94);
     sets.helmetVisible+=+car.helmet.visible;
     sets.highestSpeedKmh=Math.max(sets.highestSpeedKmh,v.speed*3.6);
     sets.maxImpact=Math.max(sets.maxImpact,v.impact);
     if(!sets.gears.includes(v.gear))sets.gears.push(v.gear);
     const q=sf.status().quality;
     sets.levels[q]=(sets.levels[q]||0)+1;sets.ground[v.surface]=(sets.ground[v.surface]||0)+1;
     for(const [k,a] of Object.entries({maxWet:v.wet,maxSteer:v.steer,maxRack:r.Rack.rotation.z,up:r.PaddleR.rotation.y,
       down:r.PaddleL.rotation.y,brake:r.PedalL.rotation.x,throttle:r.PedalR.rotation.x,maxFront:r.FrontFlap.rotation.x,
       maxRear:r.RearFlap.rotation.x,peakDeploy:v.boost||0,peakRecovery:v.harvest||0}))sets[k]=Math.max(sets[k],Math.abs(a));
     for(const [corner,patch] of Object.entries(car.patches)){
       const it=sets.tyres[corner],press=patch.hub.value.z;
       it.min=Math.min(it.min,press);it.max=Math.max(it.max,press);
       it.water=Math.max(it.water,patch.film.value);it.sweep=Math.max(it.sweep,patch.angular.value);
     }
     if(v.lap>2){
       const time=(now-t)/1000;
       return resolve({...sets,lapsCompleted:v.lap-1,time,avgRenderFPS:+(sets.frames/time).toFixed(2),lap:v.lastLap,glError:gl.getError()})
     }
     requestAnimationFrame(loop)
   }
   requestAnimationFrame(loop)
 }));
 console.log(JSON.stringify(r));
 fs.writeFileSync('checks/'+(process.env.FINE?'fine':'ontrack')+'.json',JSON.stringify(r,null,2));
 assert.ok(r.lapsCompleted===2&&r.highestSpeedKmh>285&&r.maxImpact===0&&r.glError===0&&r.helmetVisible===0&&r.maxSteer>.06);
 assert.ok(r.active>0&&r.maxFront>.12&&r.maxRear>.34&&r.peakDeploy>205&&r.peakRecovery>100);
 assert.ok(r.up>.11&&r.down>.11&&r.throttle>.06&&r.brake>.025&&r.gears.includes(8));
 assert.deepEqual(Object.keys(r.ground),['road']);assert.ok(r.lap>60&&r.lap<81);
 assert.ok(Object.values(r.tyres).every(d=>d.min>0&&d.max>.006&&d.max<.015&&d.sweep>.75&&d.water>.3));
 await shot('lap-end',2);await key('o');await frames(4);
 assert.ok(!(await status()).watch)
}).catch(e=>{console.error(e);process.exitCode=1})
