/* No npm dependencies. Test the embedded meshes and the game's actual fixed-step
   physics in Node, including a twenty-lap watch run. Does not write lap records. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const html=src('../../index.html');
function section(start,end,skip=false){
  const a=html.indexOf(start),b=html.indexOf(end,a+start.length);
  assert(a>=0&&b>a,'Missing block '+start);
  return html.slice(a+(skip?start.length:0),b)
}
const asset=JSON.parse(section('<script id="w11-data" type="application/json">','</script>',true));
assert.equal(section('// W11:renderer','// /W11:renderer',true).trim(),src('w11.js').trim());
assert.deepEqual(Object.keys(asset.textures).sort(),
  fs.readdirSync(path.join(__dirname,'../textures')).filter(n=>n.endsWith('.png')).map(n=>n.slice(0,-4)).sort());
for(const img of Object.values(asset.textures)){
  assert(img.startsWith('data:image/webp;base64,'));
  assert.equal(Buffer.from(img.split(',')[1],'base64').toString('ascii',8,12),'WEBP');
}
let tris=0;
for(const level of asset.lod){
  let total=0;
  for(const [name,material,n,lo,span,payload,motion] of level){
    if(name==='HandL'||name==='HandR'){
      assert.equal(material,'Glove44');
      assert.equal(motion.length,4);
      for(const [k,data] of motion.entries()){
        const rows=Buffer.from(data,'base64');
        assert.equal(rows.length%14,0);
        if(k<3||name==='HandR')assert(rows.length>0);
        for(let i=0;i<rows.length;i+=14)assert(rows.readUInt16LE(i)<n)
      }
    }
    assert(asset.groups[name]&&n>0);
    assert(asset.materials[material]||/^(Palette|Lamp[0-2])$/.test(material));
    assert(lo.concat(span).every(Number.isFinite));
    const bytes=Buffer.from(payload,'base64'),start=(14*n+3)&~3,step=n>65535?4:2;
    assert(bytes.subarray(13*n,14*n).every(k=>k>=40&&k<=255));
    assert.equal((bytes.length-start)%(step*3),0);
    for(let i=start;i<bytes.length;i+=step)assert(bytes.readUIntLE(i,step)<n);
    total+=(bytes.length-start)/(step*3)
  }
  assert(total>tris);tris=total;
  for(const node of ['DRS','Ram','Rack','DRSButton','SleeveL','SleeveR','MirrorL','MirrorR','SpinFL','SpinFR','SpinRL','SpinRR','AnkleL','AnkleR','HandL','HandR','PedalL','PedalR','LCD','Rev14']){
    assert(level.some(m=>m[0]===node),node)
  }
  for(const tag of ['FL','FR','RL','RR']){
    // During a wheel change, the brake rotates with the hub and stays
    // on the upright while the detachable rim travels to the stand.
    assert.deepEqual(asset.groups['Rotor'+tag],['King'+tag,[0,0,0]]);
    assert(level.some(m=>m[0]==='Rotor'+tag&&m[1]==='Brake'));
    assert(!level.some(m=>m[0]==='Spin'+tag&&m[1]==='Brake'));
    assert(level.some(m=>m[0]==='Spin'+tag&&m[1]==='Slick'));
  }
  console.log('Geometry',level.length,'batches,',total,'triangles')
}
const glb=fs.readFileSync(path.join(__dirname,'../W11.glb'));
assert.equal(glb.toString('ascii',0,4),'glTF');assert.equal(glb.readUInt32LE(8),glb.length);
const manifest=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
assert.equal(manifest.images.length,27);
assert(manifest.images.every(i=>i.bufferView!==undefined&&!i.uri));
assert.equal(manifest.meshes.flatMap(m=>m.primitives).reduce((sum,p)=>sum+manifest.accessors[p.indices].count/3,0),tris);
console.log('GLB',manifest.meshes.length,'meshes,',manifest.materials.length,'materials,',manifest.images.length,'images');
const source=[section('var VD_ENGINE=','</script>'),
              section('const {THREE,RoundedBoxGeometry','const scene=new THREE.Scene()'),
              section('let racingLine;','const signClearings=')].join('\n');
const records=new Set();
const {makePhysics,trackLength}=new Function('localStorage',source+';return {makePhysics,trackLength}')({
  getItem(k){records.add(k);return null},
  setItem(){assert.fail('unexpected record update')}
});
const dt=1/120,none=new Set();
function advance(drive,duration,...codes){
  const keys=new Set(codes);
  for(let i=0;i<Math.round(duration/dt);i++)drive.step(dt,keys)
}
for(const [sport,formula,hybrid] of [[false,false,false],[true,false,false],[true,true,false],[true,true,true]]){
  const car=makePhysics(sport,formula,false,hybrid);
  advance(car,3.5,'KeyW');
  assert(car.state.started&&car.state.speed>3&&car.state.surface==='road');
  assert.equal(car.state.energy!==undefined,hybrid)
}
assert.equal(records.size,4);assert([...records].some(k=>k.endsWith('.w11')));
const d=makePhysics(true,true,false,true),s=d.state;
advance(d,.45,'ShiftRight','KeyX');
assert(!s.started&&s.drs===1&&s.das===1);
advance(d,.4);assert.equal(s.drs+s.das,0);
advance(d,1.2,'KeyW','ShiftLeft','KeyX');assert.equal(s.drs+s.das,0);
advance(d,3,'KeyW','ShiftLeft','KeyX');
assert(s.drs===1&&s.das===1&&s.speed>120/3.6&&s.energy<4);
const energy=s.energy;
advance(d,.3,'KeyS','ShiftLeft','KeyX');
assert(s.drs===0&&s.das===0&&s.energy>energy);
d.reset();advance(d,.92,'KeyS');
assert(s.speed<0&&s.gear===-1&&!s.drsReady);
d.reset();assert(s.gear===1&&s.speed===0&&s.das===0&&s.drs===0);
console.log('Controls, reverse, recovery and separate records OK');
const demo=makePhysics(true,true,true,true),p=demo.state,laps=[];
const peak={speed:0,gear:0,drs:0,das:0,boost:0,recovered:0,deployed:0};
for(let i=0;i<120*1500&&p.lap<21;i++){
  const lap=p.lap;
  demo.step(dt,none);
  for(const k of Object.keys(peak))peak[k]=Math.max(peak[k],p[k]);
  assert(p.s>=0&&p.s<trackLength&&Number.isFinite(p.speed));
  assert.equal(p.surface,'road');assert.equal(p.impact,0);assert(!p.wrongWay);
  assert(p.energy>=0&&p.energy<=4&&p.boost>=0&&p.boost<=120.000001);
  assert(p.deployed>=0&&p.deployed<=4.000001&&p.recovered>=0&&p.recovered<=2.000001);
  if(p.lap>lap){
    assert.equal(p.recovered+p.deployed,0);
    assert(p.lastLap>0);
    laps.push(p.lastLap)
  }
}
assert.equal(laps.length,20);assert.equal(peak.gear,8);assert.equal(peak.drs,1);assert.equal(peak.das,1);
assert(peak.speed>80&&peak.boost>100&&peak.recovered>0);
console.log('Passed',laps.length,'laps,',(trackLength*laps.length*.001).toFixed(2),'km, best',Math.min(...laps).toFixed(3),
            's, peak',(peak.speed*3.6).toFixed(1),'km/h, no impacts or off-track steps.');
