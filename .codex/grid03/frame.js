 const lead=t<9.1?(t-5.6)*30:105+(t-9.1)*18
 const dt=t<=9.1?1/48:(t<9.12?.92/48:.6/48)
 for(const [i,{key,model,p}] of roster.entries()){
 const st=lead-lag[i],x=xs[i],a=sample(st),b=at(st,x,0)
 Object.assign(p,{x:b.x,y:b.y,z:b.z,s:wrap(st),d:x,yaw:Math.atan2(a.tx,-a.tz),slope:a.slope,bank:a.bank,speed:30,started:true,gear:3,rpm:10700,throttle:.77})
 // 仅在长焦机位模拟热浪地平线遮挡，起点线处恢复完整车身。
 model.root.visible=st>-94
 b.y-=1.46*Math.pow(Math.min(1,Math.max(0,-st/94)),1.45)
 model.root.position.copy(b)
 model.root.rotation.set(p.slope,-p.yaw,p.bank,'YXZ')
 if(t===0||t===9){
 const wheels=['FL','FR','RL','RR'].map(n=>model.rig?.['Spin'+n]||model.root.getObjectByName('Spin'+n))
 const before=wheels.map(w=>w?.rotation.x)
 model.update(dt,p,t)
 const rotation=wheels.map((w,j)=>w?Math.abs(Math.atan2(Math.sin(w.rotation.x-before[j]),Math.cos(w.rotation.x-before[j]))).toFixed(3):'na')
 console.log('wheel',t,key,rotation.join('/'))
 }else model.update(dt,p,t)
 }
 const dLook=Math.max(9,132-Math.max(lead,-50)+9),side=6.30,pan=smooth(8.85,10.7,t)
 const focal=2*Math.atan(8.25/(dLook*camera.aspect))*180/Math.PI
 const fov=3.62+Math.max(0,focal-3.62)*smooth(6.85,9.45,t)
 eye(132,side,.14,132-dLook,1.5*pan,-.55+1.19*smooth(6.3,10.35,t),fov)
 let v=roster[0].p
 streamGround(v,true);trimStrips(v.s,true);followLight(v);nature(t,camera,quality,0);paddock(t,true,camera);districts.update(t,camera,quality,0);lightAt(v.s)
 roadUniforms.reflectStrength.value=0;renderer.shadowMap.needsUpdate=t>=7.6||t===0
 scene.updateMatrixWorld();renderer.render(scene,camera)
 ctx.drawImage(renderer.domElement,0,0,768,322)

 if(t<7.6){
 const a=ctx.getImageData(0,101,768,60),b=ctx.getImageData(0,101,768,60)
 for(let y=1;y<59;y++)for(let x=0;x<768;x++){
 const power=(1-smooth(4,7,t))*Math.exp(-Math.pow((y-43)/12,2))
 const h=Math.min(58.99999,Math.max(0,y+power*(1.35*Math.sin(35*t+x*.085+y*.44)+.63*Math.cos(x*.26+y*.79-18*t))))
 const j=Math.floor(h),f=h-j,k=4*(y*768+x),q=4*(j*768+x)
 for(let c=0;c<3;c++)b.data[k+c]=(a.data[q+c]*(1-f)+f*a.data[q+3072+c])*(1-power*.16)+power*32
 b.data[k+3]=255
 }
 ctx.putImageData(b,0,101)
 }




