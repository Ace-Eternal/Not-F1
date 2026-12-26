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
const asset=JSON.parse(section('<script id="rb20-data" type="application/json">','</script>',true));
assert.equal(section('// W11:renderer','// /W11:renderer',true).trim(),src('../../W11/source/w11.js').trim());
assert.equal(section('// RB20:lighting','// /RB20:lighting',true).trim(),src('studio.js').trim());
assert.equal(asset.version,'RB20 • 2024 launch');
assert.deepEqual(asset.normal16,['FrontWing','Markings','Nose','Body_L','Body_R','Carbon']);
assert.deepEqual(Object.keys(asset.textures).sort(),
  fs.readdirSync(path.join(__dirname,'../textures')).filter(n=>n.endsWith('.png')).map(n=>n.slice(0,-4)).sort());
for(const img of Object.values(asset.textures)){
  assert(img.startsWith('data:image/webp;base64,'));
  assert.equal(Buffer.from(img.split(',')[1],'base64').toString('ascii',8,16),'WEBPVP8L');
}
// Exercise the game's colour-space routing without requiring a GPU.
const prepare=new Function('THREE','document','renderer',
  section('function prepareHybrid(id){','function makeW11()')+';return prepareHybrid("sample")');
const sample={materials:asset.materials,textures:Object.fromEntries(Object.keys(asset.textures).map(n=>[n,n]))};
const maps=prepare({SRGBColorSpace:'srgb',TextureLoader:class{async loadAsync(){return {colorSpace:'linear'}}}},
  {getElementById:()=>({textContent:JSON.stringify(sample)})},{capabilities:{getMaxAnisotropy:()=>8}});
maps.ready.then(()=>{
  const colours=['Body_L','Body_R','Nose','Markings','FrontWing','Carbon','Glove1','Microfibre','Nomex1','Sidewall','Slick'];
  for(const [name,img] of Object.entries(maps.images)){
    assert.equal(img.colorSpace,colours.includes(name)?'srgb':'linear',name);
  }
  console.log('Paint and data colour spaces OK');
}).catch(e=>{console.error(e);process.exitCode=1});
// Execute the embedded browser decoder before constructing Three.js objects.
// This catches cases where quantisation would turn a valid UV island in
// the original GLB into a single row of texels in the standalone game.
const decodeCoordinates=new Function('part','T','unpack',
  section('function decode([name,id,n,lo,span,payload,motion,uvDetail]){',
          "geom.setAttribute('position',new T.BufferAttribute(xyz,3))")+
  'return {xyz,uv}} return decode(part);');
const geometryStub={BufferGeometry:class{}};
const unpackPart=x=>Uint8Array.from(Buffer.from(x,'base64'));
function checkUV(part,bytes,start,step){
  const [name,material,n,,,,,detail]=part;
  const {uv,xyz}=decodeCoordinates(part,geometryStub,unpackPart);
  if(detail){
    const samples=new Float32Array(unpackPart(detail).buffer);
    assert.equal(samples.length%3,0);
    for(let i=0;i<samples.length;i+=3){
      const index=samples[i];
      assert(Number.isInteger(index)&&index>=0&&index<n);
      assert.equal(uv[2*index],samples[i+1]);
      assert.equal(uv[2*index+1],samples[i+2]);
    }
  }
  assert(uv.every(Number.isFinite)&&xyz.every(Number.isFinite));
  let valid=0;
  for(let pos=start;pos<bytes.length;pos+=3*step){
    const a=bytes.readUIntLE(pos,step),b=bytes.readUIntLE(pos+step,step),c=bytes.readUIntLE(pos+2*step,step);
    const ux=xyz[b*3]-xyz[a*3],uy=xyz[b*3+1]-xyz[a*3+1],uz=xyz[b*3+2]-xyz[a*3+2];
    const vx=xyz[c*3]-xyz[a*3],vy=xyz[c*3+1]-xyz[a*3+1],vz=xyz[c*3+2]-xyz[a*3+2];
    if((uy*vz-uz*vy)**2+(uz*vx-ux*vz)**2+(ux*vy-uy*vx)**2<=1e-24)continue;
    const area=(uv[2*b]-uv[2*a])*(uv[2*c+1]-uv[2*a+1])-(uv[2*b+1]-uv[2*a+1])*(uv[2*c]-uv[2*a]);
    if(Math.abs(area)<1e-13)throw Error('Collapsed UV on '+name+' '+material+' triangle '+(pos-start)/(step*3));
    ++valid;
  }
  return valid
}
let tris=0;
for(const level of asset.lod){
  let total=0,textured=0;
  for(const part of level){
    const [name,material,n,lo,span,payload,motion]=part;
    if(name==='HandL'||name==='HandR'){
      assert.equal(material,'Glove1');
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
    const stride=asset.normal16.includes(material)?17:14;
    const bytes=Buffer.from(payload,'base64'),start=(stride*n+3)&~3,step=n>65535?4:2;
    assert(bytes.subarray((stride-1)*n,stride*n).every(k=>k>=40&&k<=255));
    assert.equal((bytes.length-start)%(step*3),0);
    for(let i=start;i<bytes.length;i+=step)assert(bytes.readUIntLE(i,step)<n);
    if(asset.textures[material])textured+=checkUV(part,bytes,start,step);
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
  assert(textured>80000);
  console.log('Geometry',level.length,'batches,',total,'triangles,',textured,'textured triangles passed UV checks')
}
const glb=fs.readFileSync(path.join(__dirname,'../RB20.glb'));
assert.equal(glb.toString('ascii',0,4),'glTF');assert.equal(glb.readUInt32LE(8),glb.length);
const manifest=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
assert.equal(manifest.images.length,33);
for(const part of ['Body_L','Body_R','Nose','Markings','FrontWing']){
  for(const suffix of ['','_N','_MR'])assert(asset.textures[part+suffix]);
  const m=manifest.materials.find(m=>m.name===part);
  assert(m.normalTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture);
}
assert(manifest.images.every(i=>i.bufferView!==undefined&&!i.uri));
assert.equal(manifest.meshes.flatMap(m=>m.primitives).reduce((sum,p)=>sum+manifest.accessors[p.indices].count/3,0),tris);
console.log('GLB',manifest.meshes.length,'meshes,',manifest.materials.length,'materials,',manifest.images.length,'images');
// Check rig/physics agreement and the separate paint UV domains.
const pivots=asset.groups;
const expected={KingFL:[-.845,.36,-1.9],KingFR:[.845,.36,-1.9],
 KingRL:[-.7975,.36,1.7],KingRR:[.7975,.36,1.7],
 DRS:[0,.935,2.372],Ram:[0,.887,2.134],Rack:[0,.573,-.855]};
for(const [key,v] of Object.entries(expected))assert.deepEqual(pivots[key][1],v);
for(const mat of ['Nose','Body_L','Body_R','Markings','FrontWing','Slick','Carbon','Sidewall','Nomex1','Glove1']){
 assert(asset.textures[mat]);
 assert(asset.lod.every(level=>level.some(g=>g[1]===mat)),mat)
}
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
const d=makePhysics(true,true,false,false,true),s=d.state;
assert(s.hybrid&&s.rb20&&!s.w11&&records.size===5&&[...records].some(k=>k.endsWith('.rb20')));
advance(d,.45,'ShiftRight','KeyX');
assert(!s.started&&s.drs===1&&s.das===0);
advance(d,.4);assert.equal(s.drs+s.das,0);
advance(d,1.2,'KeyW','ShiftLeft','KeyX');assert.equal(s.drs+s.das,0);
advance(d,3,'KeyW','ShiftLeft','KeyX');
assert(s.drs===1&&s.das===0&&s.speed>120/3.6&&s.energy<4);
advance(d,2.2,'KeyW','ShiftLeft');
const energy=s.energy;
const fastGear=s.gear;
advance(d,.3,'KeyS','ShiftLeft','KeyX');
assert(s.drs===0&&s.das===0&&s.energy>energy);
assert(fastGear>=4,'unexpected speed or gear '+fastGear);
let slowGear=fastGear;
for(let i=0;i<240&&s.speed>80/3.6;i++){
  advance(d,dt,'KeyS');
  slowGear=Math.min(s.gear,slowGear);
}
assert(s.speed<=80/3.6&&s.speed>0&&slowGear>=1&&slowGear<=2,'brake downshift');
console.log('Braking, gear',fastGear,'to',slowGear);
d.reset();advance(d,.92,'KeyS');
assert(s.speed<0&&s.gear===-1&&!s.drsReady);
d.reset();assert(s.gear===1&&s.speed===0&&s.das===0&&s.drs===0);
console.log('Controls, reverse, recovery and separate records OK');
const demo=makePhysics(true,true,true,false,true),p=demo.state,laps=[];
const peak={speed:0,gear:0,drs:0,das:0,boost:0,recovered:0,deployed:0};
const up=new Set(),down=new Set();
for(let i=0;i<120*1500&&p.lap<21;i++){
  const lap=p.lap,previous=p.gear;
  demo.step(dt,none);
  if(p.gear!==previous){
    assert(Math.abs(p.gear-previous)===1&&p.shifting>0);
    (p.gear>previous?up:down).add(previous);
  }
  if(p.speed<110/3.6)assert(p.gear<=3,'unexpected gear in low speed corner');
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
assert.equal(laps.length,20);assert.equal(peak.gear,8);assert.equal(peak.drs,1);assert.equal(peak.das,0);
assert.equal(up.size,7);assert(down.size>=5&&down.has(8)&&down.has(4));
console.log('Upshift and downshift checks OK',up.size,down.size);
assert(peak.speed>80&&peak.boost>100&&peak.recovered>0);
console.log('Passed',laps.length,'laps,',(trackLength*laps.length*.001).toFixed(2),'km, best',Math.min(...laps).toFixed(3),
            's, peak',(peak.speed*3.6).toFixed(1),'km/h, no impacts or off-track steps.');
