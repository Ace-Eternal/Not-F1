const run=require('./rigtest.cjs');
run('fleet','e20',async({p,wait,key,status,frames,assert,requests})=>{
 const order=['e20','sf26','rb22','r26','r26-27','w11','x01','rb20','mp421','w17','mac26','w14','e20'];
 const visited=[];
 for(const id of order){
   if(visited.length)await key('v');
   await p.waitForFunction(k=>sf.status().id===k&&sf.car.ready!==false&&![...document.body.children].some(e=>e.innerText?.endsWith('LOADING')&&e.offsetWidth),id);
   await frames(6);
   const state=await status();
   assert.equal(state.id,id);assert.equal(!!state.model,id==='sf26');
   assert.equal(!!state.hybrid,['r26','r26-27','rb22','sf26','w17','mac26'].includes(id));
   const gl=await p.evaluate(()=>sf.renderer.getContext().getError());assert.equal(gl,0,id);
   visited.push(id);console.log(id,gl,state.model,state.hybrid,state.ready)
 }
 assert.deepEqual(visited,order)
}).catch(e=>{console.error(e);process.exitCode=1})
