const run=require('./rigtest.cjs');
run('pit','sf26',async({p,status,key,down,up,shot,frames,assert,wait})=>{
 const sample=()=>p.evaluate(()=>{
   const a=sf.state.pit,model=sf.car,c=sf.contactFor(sf.state);
   const wheels=sf.serviceWheelSites(c).map(q=>{
     const hub=model.rig['Spin'+q.tag],spin=model.rig['Carrier'+q.tag],king=model.rig['King'+q.tag];
     const spare=model.root.getObjectByName('Reserve '+q.tag);
     return {tag:q.tag,seated:spin.position.length(),spare:!!spare?.visible,nominal:[king.position.x,king.position.z],rotor:hub.position.length(),brake:hub.children.some(o=>o.material?.name==='CC • friction face'),rubber:spin.children.some(o=>!!o.unloadedRubber),onlyWheel:spin.parent===hub&&!spin.children.some(o=>o.material?.name==='Brake'),shoes:spare?.children.length,station:[q.x,q.z]}
   });
   return {wheels,stops:a.stops,done:a.done,lift:sf.serviceLift(sf.state),lane:a.lane,assist:a.guiding,damage:sf.state.impact,board:document.querySelector('.pitBoard')?.innerText};
 });
 await key('b');await wait(()=>sf.state.pit.practice);const start=await sample();
 assert.ok(start.wheels.every(o=>o.brake&&o.rubber&&o.onlyWheel));console.log('B • arrived',JSON.stringify(start));
 await key('b');assert.ok(!(await status()).pit);await key('b');
 await down('w');await wait(()=>sf.state.pit.lane&&sf.state.d>9);
 await shot('pit-approach');await key('c');
 await wait(()=>sf.state.pit.service>.48,90000);
 const hold=await sample();assert.ok(hold.lift>.048&&hold.assist);
 await key('c');await wait(()=>sf.state.pit.service>1.26);
 const change=await sample();
 console.log('service',JSON.stringify(change));assert.ok(change.wheels.every(w=>w.spare&&w.seated>.58&&w.rotor<1e-6&&w.brake&&w.shoes>0));
 await shot('pit-service',0);await wait(()=>sf.state.pit.stops===1);
 const leave=await sample();
 console.log('installed',JSON.stringify(leave));assert.ok(leave.wheels.every(w=>w.seated<.001&&w.rotor<1e-6&&w.brake&&w.rubber));
 await shot('pit-go',0);await key('c');
 await wait(()=>sf.state.s>190&&sf.state.s<260&&sf.state.d<4&&!sf.state.pit.guiding,85000);
 await up('w');const merge=await sample();console.log('exit',JSON.stringify(merge));
 assert.ok(merge.stops===1&&merge.damage<.05&&!merge.lane&&merge.wheels.every(w=>w.seated<.001&&!w.spare));
 await shot('pit-merge',0)
}).catch(e=>{console.error(e);process.exitCode=1})
