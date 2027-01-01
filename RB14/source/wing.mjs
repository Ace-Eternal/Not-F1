// Only the upper rear element pivots. The actuator body is parented to the chassis.
let flapGoal=0,opening=0,lastFrame=0,frame=0
function articulate(){
 const flap=current.RearFlap
 flap.rotation.x=.625*opening
 const [a,b]=current.LinkDRS.userData.pickups
 const base=new THREE.Vector3().fromArray(a)
 const tip=new THREE.Vector3().fromArray(b)
 const axis=tip.clone().sub(base)
 const next=tip.clone().sub(flap.position).applyQuaternion(flap.quaternion).add(flap.position).sub(base)
 const ratio=next.length()/axis.length()
 axis.normalize();next.normalize()
 const node=current.LinkDRS
 node.matrixAutoUpdate=false
 const q0=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1,0,0),axis)
 const q1=new THREE.Quaternion().setFromUnitVectors(axis,next).multiply(q0)
 node.matrix.makeRotationFromQuaternion(q1).scale(new THREE.Vector3(ratio,1,1))
 node.matrix.multiply(new THREE.Matrix4().makeRotationFromQuaternion(q0.invert()))
 node.matrix.setPosition(base.clone().sub(base.clone().applyMatrix4(node.matrix)))
 node.matrixWorldNeedsUpdate=true
 canvas.dataset.drs=String(opening)
 renderer.shadowMap.needsUpdate=true
 draw()
}
function runFlap(now){
 frame=0
 if(!current||!visible)return
 const delta=Math.min(.06,(now-lastFrame)/1000)
 lastFrame=now
 opening=flapGoal?Math.min(1,opening+delta*3.75):Math.max(0,opening-delta*5)
 articulate()
 if(opening!==flapGoal)frame=requestAnimationFrame(runFlap)
}
function drs(){
 if(!current)return
 if(view!=='tail')pose('tail')
 flapGoal=1-flapGoal
 document.querySelector('#drs').setAttribute('aria-pressed',String(!!flapGoal))
 lastFrame=performance.now()
 if(!frame)frame=requestAnimationFrame(runFlap)
}
