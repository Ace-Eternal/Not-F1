// Before publishing, replay identical controls on the current and staged game
// documents. The 11 other cars should give identical floating point results.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const candidates=['w11','rb20','mp421','x01','w17','mac26','w14','e20','rb22','r26','r26-27'];
function load(file){
 const src=fs.readFileSync(file);
 function part(a,b){
  const i=src.indexOf(a),j=src.indexOf(b,i+a.length);
  assert.ok(i>=0&&j>i);return src.toString('utf8',i,j)
 }
 const body=['const window={},location={hash:""};',part('var VD_ENGINE=','</script>'),part('const {THREE,RoundedBoxGeometry','const scene=new THREE.Scene()'),part('let racingLine;','const signClearings=')].join('\n');
 let mk=new Function('localStorage',body+';return makePhysics')({getItem(){return null},setItem(){}});
 return {make:mk,hash:crypto.createHash('sha256').update(src).digest('hex')}
}
const current=load(process.env.BASELINE||'../index.html'),staged=load(process.env.ENTRY||'work/site/index.html');
function sample(make,k,demo){
 const imported=['w17','mac26','w14','e20','rb22','r26','r26-27'].includes(k);
 const model=make(true,true,demo,k==='w11',['rb20','w17','mac26','w14'].includes(k),['e20','mp421'].includes(k),false,k==='x01',imported?k:'');
 const p=model.state,H=crypto.createHash('sha256'),keys=new Set(),vector=new Float64Array(20);
 H.update(JSON.stringify(model.chassis));
 for(let n=0;n<9600;n++){
   const a=n%812;keys.clear();
   if(a>24&&a<644)keys.add('KeyW');
   if(a>646)keys.add('KeyS');if(a>200&&a<491)keys.add('ShiftLeft');
   if(a>334&&a<612)keys.add('KeyX');if(a<23||a>386&&a<446)keys.add('KeyA');
   if(a>494&&a<581)keys.add('KeyD');
   model.step(1/120,keys);
   vector.set([p.x,p.y,p.z,p.yaw,p.s,p.d,p.speed,p.steer,p.rpm,p.gear,p.wet,p.impact,p.pitch,p.roll,p.throttle,p.brake,p.drs||0,p.energy||0,p.boost||0,p.lap]);
   assert.ok(vector.every(Number.isFinite));H.update(vector)
 }
 return H.digest('hex')
}
const results={baseline:current.hash,preview:staged.hash,stepsPerCar:19200,hz:120,otherCars:{}};
for(const id of candidates){
 const row={};
 for(const auto of [false,true]){
   const a=sample(current.make,id,auto),b=sample(staged.make,id,auto);
   assert.equal(a,b,id);row[auto?'proDriver':'manual']=a
 }
 results.otherCars[id]=row;console.log(id,'OK')
}
results.passed=true;
if(!process.env.NO_WRITE)fs.writeFileSync('checks/isolation.json',JSON.stringify(results,null,2));
console.log('Matched',candidates.length,'cars')
