/* Offline validation of tree geometry, view-dependent streaming, clearance and
   wheel animation. Run in Node with the same browser as check_pit_browser.cjs. */
'use strict';
const {edit,withGame}=require('./browser.cjs');
const assert=require('node:assert/strict');
function tests(){
 const T=THREE,{trunkMeshes,middle,mirrorTrees,plants,woods,understory,grasses,rocks,debris,buffers}=nature.layout();
 options.sound=false;
 function verify(){
   const invalid=[],counts=plants.map(()=>0),q=vec(),normal=vec();
   let nearest=9.3,minStation=-1,checked=0;
   for(const [i,plant] of plants.entries()){
     if(plant.levels.length!==2||plant.levels[0].index.count<=plant.levels[1].index.count)invalid.push('detail '+i);
     for(const g of plant.levels){
       const {position:p,normal:n,uv,color}=g.attributes;
       if(![n,uv,color].every(a=>a.count===p.count)||!g.index.array.every(k=>k<p.count))invalid.push('indices '+i);
       for(let j=0;j<n.count;j++){
         const l=normal.fromBufferAttribute(n,j).length();
         if(!Number.isFinite(l)||Math.abs(l-1)>.022){invalid.push('normal '+i+' at '+j+' '+l);break}
       }
       if(g.groups.length&&g.groups.reduce((sum,a)=>sum+a.count,0)!==g.index.count)invalid.push('ranges '+i);
     }
   }
   for(const plant of [...woods,...understory]){
     const {x,z,model,m}=plant;
     counts[model]++;
     if(!m.elements.every(Number.isFinite)||m.determinant()<=0)invalid.push('transform '+model);
     const h=nearRoad(x,z),d=Math.abs(h.d),r=plant.radius||2;
     if(d-r>10)continue;
     const ref=sample(h.s),side=Math.sign(h.d);
     for(const g of plants[model].levels){
       const pos=g.attributes.position;
       for(let i=0;i<pos.count;i++){
         q.fromBufferAttribute(pos,i).applyMatrix4(m);
         if(q.y>ref.y+6||side*((q.x-ref.x)*ref.rx+(q.z-ref.z)*ref.rz)>11.5)continue;
         const p=nearRoad(q.x,q.z);
         if(Math.abs(p.d)>9.3)continue;
         const y=q.y-roadY(p.s,p.d);
         if(y>3.58||y<-.18)continue;
         checked++;
         if(Math.abs(p.d)<nearest){nearest=Math.abs(p.d);minStation=p.s}
         if(Math.abs(p.d)<7.55 && invalid.length<10)invalid.push(['lane',model,p.s,p.d,y])
       }
     }
   }
   if(middle.length!==mirrorTrees.length)throw Error('Incomplete reflection tree set');
   for(const [i,main] of middle.entries()){
     const reflected=mirrorTrees[i],a=main.geometry,b=reflected.geometry;
     if(a.attributes.position!==b.attributes.position||a.index!==b.index||main.material!==reflected.material||
        main.instanceMatrix===reflected.instanceMatrix||main.instanceColor===reflected.instanceColor||
        a.attributes.lodDistance===b.attributes.lodDistance||main.layers.mask!==(1<<4)||reflected.layers.mask!==(1<<5))
       invalid.push('tree buffers '+main.name)
   }
   let peaks=Array.from(buffers,()=>0),mirrored=0;
   for(let quality=0;quality<=2;quality++)for(let i=0;i<192;i++){
     const s=trackLength*i/192,p=sample(s);
     camera.position.set(p.x,p.y+1,p.z);camera.lookAt(p.x+p.tx,p.y+1,p.z+p.tz);
     camera.fov=i%4===0?95:69;camera.updateProjectionMatrix();camera.updateMatrixWorld();nature(s,camera,quality);
     mirrorCamera.position.set(p.x,p.y-1,p.z);mirrorCamera.lookAt(p.x+p.tx,p.y-1,p.z+p.tz);
     mirrorCamera.fov=camera.fov+3;mirrorCamera.aspect=camera.aspect;
     mirrorCamera.updateProjectionMatrix();mirrorCamera.updateMatrixWorld();
     nature.prepareReflection(mirrorCamera);
     for(const mesh of mirrorTrees)mirrored+=mesh.count;
     for(const [index,mesh] of buffers.entries()){
       if(mesh.visible!==(mesh.count>0)||mesh.count>mesh.instanceMatrix.count)invalid.push('capacity '+mesh.name);
       peaks[index]=Math.max(peaks[index],mesh.count/mesh.instanceMatrix.count)
     }
   }
   if(!mirrored)invalid.push('empty road reflection');
   // Keep the car stationary. Resizing and looking directly down must both
   // widen the visible set without waiting for a driving movement.
   const saved={aspect:camera.aspect,fov:camera.fov,position:camera.position.clone(),orientation:camera.quaternion.clone()};
   const p=sample(1221),horizon=buffers.find(o=>o.name==='Woodland / horizon');
   camera.position.set(p.x,p.y+1,p.z);camera.lookAt(p.x+p.tx,p.y+1,p.z+p.tz);camera.fov=61;
   const survey=ratio=>{
     camera.aspect=ratio;camera.updateProjectionMatrix();camera.updateMatrixWorld();
     nature(0,camera,2);return horizon.userData.primary
   };
   const portrait=survey(.5),wide=survey(2.44);
   camera.lookAt(p.x,p.y,p.z);const overhead=survey(2.44);
   if(!(portrait<wide&&wide<overhead))invalid.push(['lens',portrait,wide,overhead]);
   camera.fov=saved.fov;camera.aspect=saved.aspect;
   camera.position.copy(saved.position);camera.quaternion.copy(saved.orientation);
   camera.updateProjectionMatrix();camera.updateMatrixWorld();
   return {counts,checked,nearest,minStation,portrait,wide,overhead,invalid,peak:Math.max(...peaks),wood:woods.length,under:understory.length,
     grasses:grasses.length,rocks:rocks.length,debris:debris.length,assets:plants.map(a=>a.name)}
 }
 async function select(key){
   if(key==='sf26')await prepareSF26();
   if(key==='rb22')await prepareRB22();
   if(key.startsWith('r26'))await prepareAudi(key);
   if(!carKeys.includes(key))throw Error('Missing car '+key);
   mountCar(carKeys.indexOf(key))
 }
 async function testCar(carId){
   await select(carId);dynamics=carPhysics();state=dynamics.state;
   options.inspect=false;options.watch=false;options.view=1;
   const points=[];
   for(const v of [0,11,38,73]){
     Object.assign(state,{started:v>0,speed:v,steer:v?.053:0,roll:v?.012:0,pitch:v?-.008:0});
     snap=true;paint(1/60);
     const err=renderer.getContext().getError();
     if(err)throw Error('Graphics error '+err+' on car '+carId+' at '+v+' m/s');
     const data=[];
     for(const suffix of ['FL','FR','RL','RR']){
       const spin=car.root.getObjectByName('Spin'+suffix);
       const body=spin.children.find(o=>o.isMesh&&o.customDepthMaterial);
       const hub=car.root.getObjectByName('King'+suffix);
       // Two rigs spin the rotor and its child rim together.
       const axle=car.rig?.['Spin'+suffix]||spin;
       const width=contactFor(state).r-hub.position.y;
       data.push([suffix,+width.toFixed(5),+axle.rotation.x.toFixed(4),!!body?.customDepthMaterial]);
     }
     points.push(data)
   }
   return points
 }
 async function drive(i,s,q,view){
   await select(i);startProLap();options.watch=true;options.view=view;quality=q;film.resize(q);
   let steps=0;
   while((!state.timing||state.s<s)&&steps++<14000)dynamics.step(1/120,held);
   clock=steps/120;snap=true;
   for(let k=0;k<5;k++){dynamics.step(1/120,held);paint(1/60)}
   const gl=renderer.getContext(),pixel=new Uint8Array(4);
   gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
   return [state.s,state.impact,gl.getError(),trunkMeshes.filter(t=>t.visible).length,renderer.info.memory.textures]
 }
 window.vdTool={verify,testCar,drive}
}
async function run(){
 await withGame({width:1280,height:720,hash:'#rb20',modify:s=>edit(s,'tick(0);','('+tests.toString()+')();')},async page=>{
   const result=await page.evaluate(()=>vdTool.verify());
   console.log('Survey',JSON.stringify(result));
   assert.equal(result.invalid.length,0);
   assert.equal(result.counts.length,21);assert(result.counts.every(n=>n>0));assert(result.wood>14000&&result.under>3000&&result.peak<=1);
   for(const id of ['rb20','mp421','w11','sf26','rb22']){
     const points=await page.evaluate(id=>vdTool.testCar(id),id);
     console.log('Axles',id,JSON.stringify(points[2]));
     for(let i=0;i<points.length;i++){
       for(const [tag,drop,angle,shadow] of points[i]){
         assert(drop>.002&&drop<.017&&shadow,tag+' '+drop+' '+shadow);
         if(i)assert(angle!==points[i-1].find(t=>t[0]===tag)[2])
       }
     }
     assert(points.at(-1)[0][1]>points.at(-1)[1][1])
   }
   for(const task of [['rb20',680,2,0],['mp421',1207,2,1],['w11',2701,1,0],['x01',630,2,1],
     ['r26',732,0,1],['r26-27',2654,1,0],['sf26',1225,0,1],['rb22',423,1,1],
     ['rb20',2245,2,2],['rb20',1991,2,1],['rb20',1160,2,0],['rb20',1226,2,4]]){
     const sample=await page.evaluate(a=>vdTool.drive(...a),task);
     console.log('Stream',...task,'at',...sample);
     assert(Math.abs(sample[0]-task[1])<11&&sample[1]===0&&sample[2]===0)
   }
 })
}
run().catch(err=>{console.error(err);process.exitCode=1});
