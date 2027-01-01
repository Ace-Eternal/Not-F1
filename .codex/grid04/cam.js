const dt=1/48
for(const [i,{key,model,p}] of roster.entries()){
 const [st,x]=pose(i,t),[old,ox]=pose(i,t-dt),[next,nx]=pose(i,t+dt),a=sample(st),b=at(st,x,0)
 const speed=Math.hypot(st-old,x-ox)/dt,turn=Math.atan2(nx-ox,next-old)
 const steer=Math.atan2(nx-x,next-st)-Math.atan2(x-ox,st-old)
 Object.assign(p,{x:b.x,y:b.y,z:b.z,s:wrap(st),d:x,yaw:Math.atan2(a.tx,-a.tz)+turn,slope:a.slope,bank:a.bank,speed,started:true,gear:speed>18?3:speed>10?2:1,rpm:3900+speed*235,throttle:speed>22?.6:.06,brake:speed<23?.32:0,steer:Math.max(-.22,Math.min(.22,steer*3.4/(dt*speed+.01)))})
 model.root.visible=true;model.root.position.copy(b);model.root.rotation.set(p.slope,-p.yaw,p.bank,'YXZ')
 model.update(dt,p,t)
}
const lead=pose(0,t)[0],u=smooth(0,7.8,t),spread=smooth(3.45,8.4,t)
if(t<8.2)eye(lead+22.5+spread*6,5.7-10.3*u,12.4+spread*4.7,lead-10-spread*4,0,.38,32+spread*2.7)
else eye(lead+14.0,4.6-(t-8.2)*.71,3.65+(t-8.2)*.63,lead-5.2,0,.36,31.4+(t-8.2)*1.12)
let v=roster[0].p
streamGround(v,true);trimStrips(v.s,true);followLight(v);nature(t,camera,quality,0);paddock(t,true,camera);districts.update(t,camera,quality,0);lightAt(v.s)
roadUniforms.reflectStrength.value=0;renderer.shadowMap.needsUpdate=true
scene.updateMatrixWorld();renderer.render(scene,camera)
ctx.drawImage(renderer.domElement,0,0,768,322)



