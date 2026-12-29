// Apply the showcase driver's pedal and steering requests to every installed chassis.
const fs=require('node:fs');
const {names:carKeys,guide,runFinish,start}=require('./runtime.cjs');
const report=[];
for(let selection=0;selection<carKeys.length;selection++){
 const model=carKeys[selection],dyn=start(selection,false).dynamics,p=dyn.state;
 const held=new Set();
 let high=0,bank=0,dev=0,off=0,count=0,slab=0,turn=0,entry=0,mean=0,maxTravel=0;
 for(;count<120*55 && p.s<runFinish;count++){
   const cmd=guide.command(p,dyn.chassis);
   dyn.step(1/120,held,cmd);
   if(!Number.isFinite(p.s+p.y+p.x+p.speed+p.bank))throw Error(model+' numerical error '+count);
   high=Math.max(high,p.speed);bank=Math.max(bank,p.bank);
   maxTravel=Math.max(maxTravel,...p.wheels.map(w=>Math.abs(w.travel)));
   if(p.s>=202&&p.s<345){
     if(!entry)entry=p.speed;
     turn++;if(p.material==='concrete')slab++;
     dev=Math.max(dev,Math.abs(p.d-guide.at(p.s).d));mean+=p.speed;
   }
   if(p.offWheels>0)off++;
   if(process.argv[2]===model&&count%24===0)console.log([count/120,p.s,p.d,guide.at(p.s).d,p.speed,p.steer,cmd.steer,p.bank,p.railHits].map(x=>x.toFixed(3)).join(' '));
 }
 let r={model,s:p.s,seconds:count/120,top:high*3.6,slabKmh:mean/turn*3.6,slabPct:100*slab/turn,dev,bank:bank*180/Math.PI,rail:p.railHits,off,travel:maxTravel};
 report.push(r);
 console.log(model,Object.values(r).slice(1).map(x=>x.toFixed(3)).join(' '));
}
fs.writeFileSync('../checks/demonstration.json',JSON.stringify(report,null,2)+'\n');
if(report.some(r=>r.s<runFinish||r.rail>0||r.off>0||r.slabPct<88))process.exitCode=1;
