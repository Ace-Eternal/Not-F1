const run=require('./rigtest.cjs'),keyboard=require('./keyboard.cjs')
function session(keyboard){
 let keys;
 window.sf.advance=(goal,at=0)=>{
   const gp=grandPrix;
   keys??=keyboard(gp,{sample,trackLength,gpRoute,makeDriver});
   let n=0;
   for(;n<60000;n++){
     if(gp.phase==='results'||(gp.phase===goal&&(goal==='lights'?gp.lights>=at:goal==='race'?gp.time>=at:gp.me.s>=at)))break;
     gp.step(1/120,keys());clock+=1/120
   }
   if(n==60000)throw new Error('Stage did not advance '+goal);
   snap=true;paint(1/60);
   const gl=renderer.getContext(),other=scene.children.filter(o=>o.name.startsWith('GP · ')&&!o.name.includes('guide'));
   return {phase:gp.phase,lights:gp.lights,t:gp.time,cars:gp.field.map(a=>[a.model,a.p.sf26,a.tour,a.finish,a.contacts,Math.round(a.s)]),
    motors:other.map(o=>[o.name,o.getObjectByName('RotorFL')?.rotation.x,o.getObjectByName('SpinRR')?.children.length]),gl:gl.getError(),lost:gl.isContextLost()}
 }
}
run('gp','sf26',async({p,wait,key,down,up,shot,assert,status})=>{
 await key('j');await p.waitForSelector('#gpCount');
 await p.selectOption('#gpCount','2');await p.selectOption('#gpLaps','1');
 for(let i=0;i<2;i++)await p.locator('.gpModel').nth(i).selectOption('sf26');
 await shot('lineup',2);
 await p.click('.gpStart');await wait(()=>sf.gp?.phase==='ready'&&document.getElementById('gpPanel').hidden);
 const grid=await shot('two-grid',7);assert.ok(grid.model&&grid.view===1);
 await down('w');await wait(()=>sf.gp.phase==='formation'&&sf.state.speed>3);await up('w');
 await key('c');await shot('two-rolling',3);
 const advance=async(s,t)=>{
    const q=await p.evaluate(args=>sf.advance(...args),[s,t]);console.log(s,JSON.stringify(q));
    assert.ok(q.cars.every(x=>x[0]==='sf26'&&x[1]));
    assert.ok(q.gl===0&&!q.lost&&q.motors[0][2]>0);
    assert.equal(q.phase,s);return q
 };
 await advance('lights',5);await shot('two-lights',0);
 await advance('race',1.95);await shot('two-start',0);
 await key('c');await advance('race',4.7);await shot('two-racing',0);
 const result=await advance('results',0);
 assert.ok(result.cars.every(x=>x[2]===1&&x[3]>0));await shot('two-result',0)
},s=>s.replace('tick(0);\n\n\n})','('+session.toString()+')('+keyboard.toString()+');\ntick(0);\n\n\n})')).catch(e=>{console.error(e);process.exitCode=1})
