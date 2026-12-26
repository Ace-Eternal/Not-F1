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
const asset=JSON.parse(section('<script id="mp421-data" type="application/json">','</script>',true));
assert(asset.normal16.includes('WingMirror')&&!asset.plain.includes('WingMirror'));
assert(asset.wingTrace.count>0&&asset.wingTrace.triangles>0);
assert.equal(Buffer.from(asset.wingTrace.values,'base64').length,16*asset.wingTrace.width*asset.wingTrace.height);
assert.equal(section('// W11:renderer','// /W11:renderer',true).trim(),src('../../W11/source/w11.js').trim());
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
  const colours=['Deck_L','Deck_R','Body_L','Body_R','Nose','Markings','Carbon','Glove1','Microfibre','Nomex1','Sidewall','Slick'];
  for(const [name,img] of Object.entries(maps.images)){
    assert.equal(img.colorSpace,colours.includes(name)?'srgb':'linear',name);
  }
  console.log('Paint and data colour spaces OK');
}).catch(e=>{console.error(e);process.exitCode=1});
let tris=0;
for(const level of asset.lod){
  let total=0;
  // Independent checks on the actual quantised buffers. In each
  // longitudinal band the physical red skin ends inboard, below the rim.
  const bands=Array.from({length:10},()=>({rim:0,skin:0}));
  const tips=[0,0];
  for(const [name,material,n,lo,span,payload,motion] of level){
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
    const stride=asset.normal16.includes(material)?17:14,bytes=Buffer.from(payload,'base64'),start=(stride*n+3)&~3,step=n>65535?4:2;
    assert(bytes.subarray((stride-1)*n,stride*n).every(k=>k>=40&&k<=255));
    if(name==='Chassis'&&(material==='WingMirror'||material==='Palette')){
      const isMirror=material==='WingMirror';
      const value=(i,c)=>lo[c]+span[c]*bytes.readUInt16LE((c*n+i)*2)/65535;
      const signal=asset.plain.indexOf('Signal');
      for(let i=0;i<n;i++){
        const z=-value(i,2);
        if(z<2.36||z>2.52)continue;
        const x=value(i,0),y=value(i,1),side=Number(x>0);
        if(Math.abs(x)<.474)continue;
        if(!isMirror){
          if(Math.floor(value(i,3)*asset.plain.length)!==signal)continue;
          tips[side]=Math.max(tips[side],Math.abs(x));
        }
        const j=Math.floor((z-2.39)/.022);
        if(j>=0&&j<5){
          const bin=bands[5*side+j];
          if(isMirror)bin.rim=Math.max(y,bin.rim);
          else bin.skin=Math.max(y,bin.skin)
        }
      }
    }
    if(name==='Chassis'&&material==='WingMirror'){
      // Check the decoded game mesh in every LOD. The two skins remain
      // plumb even after quantisation. Exclude the rolled top and bottom.
      const surfaces=[0,0,0,0],peak=[0,0],shoulder=[0,0];
      const value=(i,c)=>lo[c]+span[c]*bytes.readUInt16LE((c*n+i)*2)/65535;
      for(let i=0;i<n;i++){
        const x=value(i,0),y=value(i,1),z=value(i,2),side=Number(x>0);
        if(Math.abs(x)<.43)continue;
        peak[side]=Math.max(peak[side],y);
        if(z< -2.43||z> -2.284||y<.323||y>.387)continue;
        const d=Math.abs(x)-(.5125-.21*(z+2.395));
        const outside=Number(d>.0056);
        if(!outside||z> -2.391){
          assert(Math.abs(d-outside*.0112)<.00004,'tilted or collapsed mirror');
        }else{
          assert(d>.0111&&d<.0201);
          shoulder[side]=Math.max(shoulder[side],d);
        }
        surfaces[side*2+outside]++;
      }
      assert(surfaces.every(n=>n>55)&&peak.every(y=>y>.42&&y<.422));
      assert(shoulder.every(w=>w>.016));
      console.log('Two upright, double-sided chrome walls',surfaces);
    }
    assert.equal((bytes.length-start)%(step*3),0);
    for(let i=start;i<bytes.length;i+=step)assert(bytes.readUIntLE(i,step)<n);
    total+=(bytes.length-start)/(step*3)
  }
  assert(tips.every(x=>x>.531&&x<.537),'Middle flap extends into its own reflection');
  for(const band of bands)assert(band.skin>.29&&band.rim-band.skin>.031,JSON.stringify(band));
  console.log('Intermediate tip offsets (mm)',tips.map(v=>(1000*v).toFixed(1)));
  assert(total>tris);tris=total;
  assert(level.some(m=>m[0]==='Chassis'&&m[1]==='WingMirror'));
  for(const node of ['Rack','SleeveL','SleeveR','MirrorL','MirrorR','SpinFL','SpinFR','SpinRL','SpinRR','AnkleL','AnkleR','HandL','HandR','PedalL','PedalR','LCD','Rev14']){
    assert(level.some(m=>m[0]===node),node)
  }
  for(const tag of ['FL','FR','RL','RR']){
    assert.equal(asset.groups['Rotor'+tag][0],'King'+tag);
    assert(level.some(m=>m[0]==='Rotor'+tag&&m[1]==='Brake'));
    assert(!level.some(m=>m[0]==='Spin'+tag&&m[1]==='Brake'));
    assert(level.some(m=>m[0]==='Spin'+tag&&m[1]==='Slick'));
  }
  console.log('Geometry',level.length,'batches,',total,'triangles')
}
const glb=fs.readFileSync(path.join(__dirname,'../MP421.glb'));
assert.equal(glb.toString('ascii',0,4),'glTF');assert.equal(glb.readUInt32LE(8),glb.length);
const manifest=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
assert.equal(manifest.images.length,36);
// GlTF contains separate, neutral metal, rather than a copy of the wordmark.
const mirrors=manifest.nodes.filter(n=>n.name.startsWith('Side fence • polished face'));
assert.equal(mirrors.length,2);
for(const n of mirrors){
  const parts=manifest.meshes[n.mesh].primitives;
  assert.deepEqual(parts.map(p=>manifest.materials[p.material].name).sort(),['Markings','WingMirror']);
  const printed=parts.find(p=>manifest.materials[p.material].name==='Markings');
  assert(manifest.accessors[printed.attributes.POSITION].max[1]<.323);
  const p=parts.find(p=>manifest.materials[p.material].name==='WingMirror');
  const m=manifest.materials[p.material],metal=m.pbrMetallicRoughness;
  assert.equal(m.name,'WingMirror');
  assert(!metal.baseColorTexture&&!metal.metallicRoughnessTexture);
  assert((metal.metallicFactor??1)>.98&&metal.roughnessFactor<.09);
}
const traced=manifest.nodes.filter(n=>/^(Front • (Emirates cascade|intermediate flap|dished nickel mainplane)|Flap • (gap adjuster|lower flange|carbon fold|gap separator)|Mainplane • composite leading edge|Side fence • (middle seal|root seal|flange seal)|Mainplane • seat seal|Long keel • nose and forward tub|Nose support • radius|Nose • pylon web|Flap • inboard socket|Socket • hem)/.test(n.name));
assert.equal(traced.length,39);
assert.deepEqual(asset.wingTrace.surfaces,['Markings','Signal','Ruby','Satin','Titanium','Enamel','Silver','Nickel','Carbon','Nose','WingMirror']);
assert.equal(traced.flatMap(n=>manifest.meshes[n.mesh].primitives).reduce((n,p)=>n+manifest.accessors[p.indices].count/3,0),asset.wingTrace.triangles);
for(const part of ['Deck_L','Deck_R','Body_L','Body_R','Nose','Markings']){
  for(const suffix of ['','_N','_MR'])assert(asset.textures[part+suffix]);
  const m=manifest.materials.find(m=>m.name===part);
  assert(m.normalTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture);
}
assert(manifest.images.every(i=>i.bufferView!==undefined&&!i.uri));
assert.equal(manifest.meshes.flatMap(m=>m.primitives).reduce((sum,p)=>sum+manifest.accessors[p.indices].count/3,0),tris);
console.log('GLB',manifest.meshes.length,'meshes,',manifest.materials.length,'materials,',manifest.images.length,'images');
// Check rig/physics agreement and the separate paint UV domains.
const pivots=asset.groups;
const expected={KingFL:[-.724,.33,-1.68],KingFR:[.724,.33,-1.68],
 KingRL:[-.7095,.33,1.48],KingRR:[.7095,.33,1.48],
 Tub:[0,-.057,.275],Rack:[0,.573,-.855]};
assert(!pivots.DRS&&!pivots.Ram&&pivots.LCD[0]==='Tub');
for(const [key,v] of Object.entries(expected))assert.deepEqual(pivots[key][1],v);
for(const mat of ['Nose','Body_L','Body_R','Markings','Slick','Carbon','Sidewall','Nomex1','Glove1']){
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
const d=makePhysics(true,true,false,false,false,true),s=d.state;
assert(s.mp421&&!s.hybrid&&records.size===5&&[...records].some(k=>k.endsWith('.mp421')));
advance(d,.45,'ShiftRight','KeyX');
assert(!s.started&&s.drs===undefined&&s.energy===undefined);
advance(d,6.3,'KeyW','ShiftLeft','KeyX');
assert(s.speed>120/3.6&&s.drs===undefined);
const fastGear=s.gear;
advance(d,.3,'KeyS','ShiftLeft','KeyX');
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
d.reset();assert(s.gear===1&&s.speed===0&&!s.das&&!s.drs);
console.log('Controls, reverse, recovery and separate records OK');
const demo=makePhysics(true,true,true,false,false,true),p=demo.state,laps=[];
const peak={speed:0,gear:0,rpm:0};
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
  assert(!p.energy&&!p.drsReady&&!p.das&&p.rpm<=19500);
  if(p.lap>lap){
    assert(p.lastLap>0);
    laps.push(p.lastLap)
  }
}
assert.equal(laps.length,20);assert.equal(peak.gear,7);console.log(peak);
assert.equal(up.size,6);assert(down.size>=5&&down.has(7)&&down.has(4));
console.log('Upshift and downshift checks OK',up.size,down.size);
assert(peak.speed>80&&peak.rpm>18500);
console.log('Passed',laps.length,'laps,',(trackLength*laps.length*.001).toFixed(2),'km, best',Math.min(...laps).toFixed(3),
            's, peak',(peak.speed*3.6).toFixed(1),'km/h, no impacts or off-track steps.');
