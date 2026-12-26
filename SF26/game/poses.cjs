// Use the live game decoder and deformation code. Compare a fixed sample of
// every sleeve batch against the independent native-arm calculation in audit.py.
const run=require('./rigtest.cjs'),fs=require('node:fs');
run('poses','sf26-controls',async({p,wait,key,shot,assert,frames,down,up})=>{
 await wait(()=>sf.car.ready&&sf.options.inspect);
 await key('l');await key('h');await shot('controls-live',20);
 const table=await p.evaluate(()=>{
   const c=sf.car,r=c.rig,V=r.Rack.position.constructor;
   const pieces=[-1,1].flatMap(s=>r[s<0?'SleeveL':'SleeveR'].children.map(o=>({s,o})));
   const rest=[],samples=[],fingers=[];
   let minNormal=10,maxNormal=0,vertices=0,maxBindingDrift=0;
   for(const {s,o} of pieces){
     const {position}=o.geometry.attributes,ref=o.userData.rest;
     const n=Math.max(1,Math.floor(position.count/23));vertices+=position.count;
     for(let i=0;i<position.count;i+=n)rest.push([s,...ref.subarray(i*3,i*3+3)])
   }
   for(let step=-36;step<=36;step++){
     const deg=step/2,steer=deg*Math.PI/180,drs=(step+36)/72;
     c.update(1/120,{...sf.state,steer,drs,throttle:drs,brake:1-drs},0);
     c.root.updateMatrixWorld(true);
     const points=[];
     for(const {s,o} of pieces){
       const {position:P,normal:N}=o.geometry.attributes;
       const n=Math.max(1,Math.floor(P.count/23));
       for(let j=0;j<P.count;j++){
         const x=P.getX(j),y=P.getY(j),z=P.getZ(j);
         const len=Math.hypot(N.getX(j),N.getY(j),N.getZ(j));
         if(!Number.isFinite(x+y+z+len)||Math.abs(x)>.35||Math.abs(z)>.68||y<.26||y>.92)
           throw Error('Sleeve outside working volume '+[deg,s,o.name,j,x,y,z,len]);
         if(step===0)maxBindingDrift=Math.max(maxBindingDrift,Math.abs(x-o.userData.rest[j*3]),Math.abs(y-o.userData.rest[3*j+1]),Math.abs(z-o.userData.rest[3*j+2]));
         minNormal=Math.min(minNormal,len);maxNormal=Math.max(maxNormal,len);
         if(!(j%n))points.push(x,y,z)
       }
     }
     for(const letter of ['L','R']){
       const hand=r['Hand'+letter].matrixWorld;
       if(hand.elements.some((v,i)=>Math.abs(v-r.Rack.matrixWorld.elements[i])>1e-7))throw Error('Glove attachment');
     }
     samples.push([deg,r.Rack.rotation.z,r.FrontFlap.rotation.x,r.RearFlap.rotation.x,r.KingFL.rotation.y,r.KingFR.rotation.y,points])
   }
   const gl=sf.renderer.getContext();
   return {rest,samples,minNormal,maxNormal,vertices,maxBindingDrift,gl:gl.getError()}
 });
 console.log('Sleeves',JSON.stringify({...table,rest:table.rest.length,samples:table.samples.length}));
 fs.writeFileSync('work/poses.json',JSON.stringify(table));
 assert.ok(table.maxBindingDrift<1e-6&&table.minNormal>.995&&table.maxNormal<1.005&&table.gl===0);
 await down('d');await down('Shift');const s=await shot('controls-turn',47);
 await up('Shift');await up('d');await frames(30);
 assert.ok(Math.abs(s.rack)>.58&&s.drs>.9&&!s.helmet);
 await key('c');await frames(4);assert.ok(await p.evaluate(()=>sf.car.helmet.visible))
}).catch(e=>{console.error(e);process.exitCode=1})
