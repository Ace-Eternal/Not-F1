import {Walk,ground,boundary,safe,positions,rad,localPoint} from './walk.mjs'
import {strict as assert} from 'node:assert'
import fs from 'node:fs'
const report={stairs:[],landings:[],rings:[],safety:[],paths:[]}
for(const [i,p] of positions.entries())for(const q of positions.slice(i+1)){
 if(p.base===q.base && p.base===0)assert(Math.hypot(p.x-q.x,p.z-q.z)>p.disc+q.disc+.05,'central stand overlap')
}
const normalize=(x,z)=>[x/Math.hypot(x,z),z/Math.hypot(x,z)]
for(const fps of [12,24,30,60,120,144]){
  for(const side of [-1,1]){
    for(const run of [true,false]){
      const w=new Walk();w.yaw=rad*50*side;w.keys.add('KeyW')
      if(run)w.keys.add('ShiftLeft')
      const floors=new Set()
      let peak=0
      for(let j=0;j<Math.ceil(fps*(run?5.25:10.7));j++){
        const old=w.base
        w.advance(1/fps)
        if([0,1.36,3.16].includes(w.base))floors.add(w.base)
        peak=Math.max(Math.abs(w.base-old),peak)
        assert(safe(w.x,w.z))
      }
      assert.deepEqual([...floors],[0,1.36,3.16])
      w.keys.delete('KeyW');w.keys.add('KeyS')
      for(let j=0;j<Math.ceil(fps*(run?5.25:10.7));j++)w.advance(1/fps)
      assert.equal(w.base,0)
      assert(Math.hypot(w.x,w.z)<1.4)
      report.stairs.push({fps,side,speed:run?'fast':'normal',upAndDown:true})
    }
  }
}
for(let i=0;i<3;i++){
  const w=new Walk();w.floor(i)
  assert(safe(w.x,w.z));assert.equal(w.base,[0,1.36,3.16][i])
  report.landings.push([w.x,w.z,w.base])
}
for(let i=0;i<positions.length;i++){
  const p=positions[i],w=new Walk()
  w.beside(i)
  assert.equal(w.base,p.base);assert(safe(w.x,w.z))
  w.yaw=Math.atan2(p.x-w.x,w.z-p.z);w.keys.add('KeyW');w.keys.add('ShiftLeft')
  for(let j=0;j<28;j++){
    w.advance(.088);assert(safe(w.x,w.z));assert.equal(w.base,p.base)
  }
  report.safety.push(p.key)
  // Test a closed, walkable rectangular loop outside all four tyre corners.
  let loop=[],ok=true
  for(let [u,v] of [[-1,1],[1,1],[1,-1],[-1,-1],[-1,1]]){
    const [x,y,z]=localPoint(p,u*(p.w/2+.395),0,v*(p.l/2+.395))
    if(!loop.length)w.place(x,z,0,0)
    else{
       let count=Math.ceil(Math.hypot(w.x-x,w.z-z)/.035)
       let dx=(x-w.x)/count,dz=(z-w.z)/count
       for(let j=0;j<count;j++){
         w.step(dx,dz)
         if(!safe(w.x,w.z)||Math.abs(w.base-p.base)>.01)ok=false
       }
       if(Math.hypot(w.x-x,w.z-z)>.025)ok=false
    }
    loop.push([x,z])
  }
  assert(ok,'obstructed path '+p.key)
  report.rings.push(p.key)
}
// Both side stairs connect to the long curved promenades inwards of each row.
for(let r of [14.5,18.61,28.48,36.85]){
 const w=new Walk(),pt=a=>[Math.sin(a*rad)*r,-Math.cos(a*rad)*r]
 w.place(...pt(-50),0,0)
 for(let i=0;i<=2500;i++){
   const [x,z]=pt(-50+.04*i)
   w.step(x-w.x,z-w.z)
   assert(Math.hypot(x-w.x,z-w.z)<.01,'arc '+r+' angle '+i)
 }
 report.paths.push({radius:r,testedDegrees:100})
}
fs.writeFileSync(new URL('../checks/walking.json',import.meta.url),JSON.stringify(report,null,2))
console.log('PASS',report.stairs.length,'stair runs,',report.rings.length,'closed loops,',report.paths.length,'promenades')

