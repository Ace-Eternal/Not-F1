// Uses the actual JS in the published game. Reuse the circuit's assisted/manual pit regression.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..')
const file=path.join(root,'index.html'),code=fs.readFileSync(file,'utf8')
const pitSuite=fs.readFileSync(path.join(root,'Circuit/source/check_pit.cjs'),'utf8')
const body=pitSuite.slice(pitSuite.indexOf('const h=1/120;'),pitSuite.indexOf('// Sample the final bend at three different headings.'))
assert(body.includes('for(const [car,args] of Object.entries(fleet))'))
function cut(a,b){
 let start=code.indexOf(a),end=code.indexOf(b,start+a.length);assert(start>=0&&end>start)
 return code.slice(start,end)
}
const js=[cut('var VD_ENGINE=','</script>'),cut('const {THREE,RoundedBoxGeometry','// Garage additions begin'),cut('// Audi R26 end','const scene=new THREE.Scene()'),cut('let racingLine;','const signClearings=')].join('\n')
const reads=[]
const env=new Function('localStorage',js+';return {makePhysics,relative,sample,wrap,pitPath,PIT,trackLength}')({getItem(k){reads.push(k);return null},setItem(){throw Error('Unexpected save')}})
const fleet=Object.fromEntries(['r26','r26-27'].map(key=>[key,[true,true,false,false,false,false,false,false,key]]))
new Function('assert','fleet',...Object.keys(env),body)(assert,fleet,...Object.values(env))
for(const [model,args] of Object.entries(fleet)){
 const d=env.makePhysics(...args),p=d.state
 assert(reads.at(-1).endsWith('.'+model))
 for(let j=0;j<120;j++)d.step(1/120,new Set(['ShiftLeft']))
 assert.equal(p.drs,1)
 const gas=new Set(['KeyW','ShiftLeft','KeyX'])
 let burst=0,aero=0
 for(let j=0;j<120*6;j++){
   d.step(1/120,gas);burst=Math.max(burst,p.boost);aero=Math.max(aero,p.drs)
   if(p.speed<120/3.6)assert.equal(p.drs,0)
 }
 const speed=p.speed,before=p.energy
 for(let j=0;j<90;j++)d.step(1/120,new Set(['KeyS']))
 assert.equal(p.drs,0);assert.equal(aero,1);assert(burst>250&&burst<=350);assert(p.energy>before);assert(p.speed<speed)
 console.log(model,'peak boost',burst.toFixed(2),'kW, 6s speed',(speed*3.6).toFixed(1),'km/h, braking recovered',(p.energy-before).toFixed(3),'MJ')
 const auto=[...args];auto[2]=true
 const drive=env.makePhysics(...auto),s=drive.state
 let peak=0,impact=0,off=0
 for(let i=0;i<120*900&&s.lap<13;i++){
   drive.step(1/120,new Set());peak=Math.max(peak,s.speed);impact=Math.max(impact,s.impact);off+=s.surface!=='road'
   assert(s.energy>=0&&s.energy<=4&&Number.isFinite(s.speed))
 }
 console.log(model,'pro laps',s.lap-1,'peak',(peak*3.6).toFixed(1),'last lap',s.lastLap.toFixed(3),'impact',impact)
 assert.equal(s.lap,13);assert.equal(off,0);assert.equal(impact,0)
}
