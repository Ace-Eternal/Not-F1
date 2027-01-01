// 只在 work 内的本地测试副本中使用。正式页面不暴露此接口。
window.amrTest={
 get car(){return car},get state(){return state},get clock(){return clock},scene,camera,options,paint,garage,inspection,carKeys,nextVehicle,renderer,actions,
 read(){
   const rig=car.rig||{},s=state;
   return {model:carKeys[selection],loaded:car.ready,view:options.view,started:s.started,paused:options.paused,
    inspect:options.inspect,studio:options.studio,watch:options.watch,pit:s.pit?.practice,practice:s.pit,track:s.s,
    aero:s.drs,wing:rig.drs_flap?.rotation.x,flap:rig.front_flap?.rotation.x,links:rig.front_linkage?.children[0].morphTargetInfluences,
    speed:s.speed*3.6,power:s.boost,steer:s.steer,rack:rig.steering_wheel?.rotation.z,fl:rig.steer_fl?.rotation.y,fr:rig.steer_fr?.rotation.y,
    spin:rig.SpinFL?.parent.rotation.x,suspension:rig.suspension?.children[0].morphTargetInfluences,
    gear:s.gear,rpm:s.rpm,display:car.display?.report?.(),fov:camera.fov,
    mirrors:car.mirrors?.faces?.map(m=>[m.passes,m.ray.toArray(),m.center.toArray()]),frame,quality,
    lod:car.detailLevel,calls:renderer.info.render.calls,tri:renderer.info.render.triangles,gl:renderer.getContext().getError(),lost:renderer.getContext().isContextLost()}
 }
};
