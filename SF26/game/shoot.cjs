const run=require('./rigtest.cjs');
run('inspect','sf26-studio',async({p,wait,key,down,up,frames,shot,status,assert})=>{
 await wait(()=>sf.car.ready&&sf.options.studio&&sf.options.inspect);
 await key('h');
 for(const i of (process.env.SHOTS||Array.from({length:21},(_,n)=>n).join(',')).split(',').map(Number)){
   await p.evaluate(i=>sf.inspection.sf26View(i),i);
   const s=await shot('s'+String(i).padStart(2,'0'),24);
   assert.ok(s.model&&s.studio&&s.inspect&&s.ready)
 }
 if(process.env.SHOTS)return;
 await key('g');await shot('studio-nose',22);
 await down('Shift');await down('d');await frames(15);
 await key('g');const opened=await shot('studio-open',28);
 assert.ok(opened.front>.12&&opened.rear>.34);
 await up('d');await up('Shift');await key('y');await shot('studio-rim',35);
 await key('l');await shot('outdoor-rim',12);
 await key('p');assert.ok(!(await status()).inspect);
}).catch(e=>{console.error(e);process.exitCode=1})
