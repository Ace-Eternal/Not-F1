// Fixed 120 Hz drive on the released, unshortened circuit. Run outside the
// browser to verify timing and clearance independently from frame throughput.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const code=fs.readFileSync(path.resolve(process.env.ENTRY||'work/site/index.html'),'utf8');
function cut(a,b){
 const i=code.indexOf(a),j=code.indexOf(b,i+a.length);assert.ok(i>=0&&j>i);return code.slice(i,j)
}
const physics=['const window={},location={hash:""};',cut('var VD_ENGINE=','</script>'),cut('const {THREE,RoundedBoxGeometry','const scene=new THREE.Scene()'),cut('let racingLine;','const signClearings=')].join('\n');
const read=[],writes=new Map();
const {makePhysics,trackLength,makeDriver,relative}=new Function('localStorage',physics+';return {makePhysics,trackLength,makeDriver,relative}')({getItem(k){read.push(k);return writes.get(k)},setItem(k,v){writes.set(k,v)}});
const sim=(demo,key='sf26')=>makePhysics(true,true,demo,false,false,false,false,false,key);
const d=sim(true),p=d.state;
const results={sampling:120,trackLength,base:d.chassis,lapSeconds:[],gears:new Set(),minEnergy:4,maxImpact:0,largestOffset:0,peakKmh:0,wetMax:0,active:0,boost:0,regen:0,surface:{}};
let last=p.lap;
const empty=new Set();
for(let step=0;step<120*145*20&&results.lapSeconds.length<20;step++){
 d.step(1/120,empty);
 if(last!==p.lap){results.lapSeconds.push(p.lastLap);last=p.lap;console.log(last-1,p.lastLap,p.d)}
 results.gears.add(p.gear);results.minEnergy=Math.min(results.minEnergy,p.energy);results.maxImpact=Math.max(results.maxImpact,p.impact);results.largestOffset=Math.max(results.largestOffset,Math.abs(p.d));results.peakKmh=Math.max(results.peakKmh,p.speed*3.6);
 results.wetMax=Math.max(results.wetMax,p.wet);results.active+=+(p.drs>.99);results.boost=Math.max(results.boost,p.boost);results.regen=Math.max(results.regen,p.harvest||0);
 results.surface[p.surface]=(results.surface[p.surface]||0)+1;
 assert.ok(Number.isFinite(p.x+p.y+p.yaw+p.energy+p.speed+p.d+p.rpm))
}
results.gears=[...results.gears].sort();
assert.equal(writes.size,0);
const solo=sim(false),drive=makeDriver(solo.state);
let n=0;
while(!solo.state.best&&n++<24000){
 const input=drive();solo.step(1/120,empty,{...input,drs:Math.abs(input.steer)<.011})
}
const best=sim(false).state.best;
results.soloBest=best;results.keys=[...writes.keys()];
results.otherBests=['rb22','r26','r26-27'].map(key=>sim(false,key).state.best);
console.log(JSON.stringify(results));
fs.writeFileSync('checks/laps.json',JSON.stringify(results,null,2));
assert.equal(results.lapSeconds.length,20);assert.ok(results.lapSeconds.every(n=>n>30&&n<130));
assert.ok(best>0&&results.otherBests.every(v=>v===0)&&results.keys.length===1&&results.keys[0].endsWith('.sf26'));
assert.deepEqual(Object.keys(results.surface),["road"]);assert.ok(results.wetMax>.1);
assert.ok(results.maxImpact<.05&&results.active>0&&results.boost>205&&results.regen>0);
console.log('20 LAPS OK')
