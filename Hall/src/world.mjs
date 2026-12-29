import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import shots from './cameras.json' with {type:'json'}
import cars from './collection.json' with {type:'json'}
import {buildRoom,studio} from './room.mjs'
import {positions,Walk,localPoint,clamp,rad,ground} from './walk.mjs'
const V=(...a)=>new T.Vector3(...a), loader=new GLTFLoader()
const pending=new Map()
const yieldFrame=()=>new Promise(done=>requestAnimationFrame(done))
const getData=name=>new Promise((resolve,reject)=>{
 const js=document.createElement('script')
 js.src='assets/'+name+'.js'
 js.onload=js.onerror=()=>{
    js.remove()
    if(pending.delete(name))reject(new Error('缺少模型 '+name))
 }
 pending.set(name,resolve);document.head.appendChild(js)
})
window.__vdExhibit=(name,str)=>{
 const cb=pending.get(name);pending.delete(name)
 if(cb)cb(str)
}
async function payload(name){
 const str=await getData(name)
 const data=Uint8Array.fromBase64?Uint8Array.fromBase64(str):Uint8Array.from(atob(str),x=>x.charCodeAt(0))
 return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
async function carModel(i,near){
 const p=positions[i]
 const {scene}=await loader.parseAsync(await payload(p.key+(near?'-detail':'-hall')),'')
 scene.position.set(p.x,p.y,p.z)
 scene.rotation.y=p.yaw
 scene.traverse(o=>{
    if(!o.isMesh)return
    o.layers.set(1)
    const m=o.material,n=m.name
    if(m.map)m.map.anisotropy=near?8:4
    if(m.transparent){
       if(m.map&&!/glass|windscreen|canopy/i.test(n)){
         m.alphaTest=.39;m.transparent=false;m.depthWrite=true
         m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-1
       }else{
         m.depthWrite=false;m.forceSinglePass=true;o.renderOrder=5
       }
    }
    if(/carbon|woven|rubber|tread|sidewall|slick|bead/i.test(n))m.roughness=Math.max(m.roughness??0,.38)
    if(/tyre|slick|sidewall|tread/i.test(n))m.metalness=0
    if(/_paint|^body$|decal|wccarbody/i.test(n)&&m.roughness!=null)m.roughness=clamp(m.roughness,.18,.38)
    if(m.envMapRotation)m.envMapRotation.y=p.yaw
    if(/carbon|graphite|satin|slick|tread/i.test(n)&&m.clearcoat)m.clearcoatRoughness=Math.max(.28,m.clearcoatRoughness)
    if(/carbon|woven|satin|graphite/i.test(n)&&m.envMapRotation)m.envMapRotation.y+=.14
    if(!near&&m.normalMap)m.normalMap=null
    o.geometry.computeBoundingSphere()
 })
 scene.name=p.key+(near?' · HD':' · hall')
 scene.updateMatrixWorld(true)
 return scene
}
function release(obj){
 const textures=new Set()
 obj.traverse(o=>{
    if(!o.isMesh)return
    for(const slot of Object.values(o.material))if(slot?.isTexture)textures.add(slot)
    o.material.dispose();o.geometry.dispose()
 })
 textures.forEach(t=>{t.image?.close?.();t.dispose()})
 obj.removeFromParent()
}
function lensFor(lens,aspect){
 return 2*Math.atan(18/lens/Math.max(1.24,Math.min(2.08,aspect)))/rad
}
export class Gallery{
 constructor(canvas,callbacks){
    this.canvas=canvas;this.callbacks=callbacks;this.canvas.dataset.hd=''
    this.scene=new T.Scene()
    this.scene.background=new T.Color(0x111624)
    this.camera=new T.PerspectiveCamera(54,1,.052,148);this.camera.layers.enable(1)
    this.walker=new Walk()
    this.view='walk';this.index=-1;this.low=[];this.high=null;this.hd=-1;this.wanted=-1;this.busy=false
    this.observer=new T.Raycaster();this.observer.layers.set(1)
    this.active=false;this.repaint=true;this.clock=0;this.quality=1
    this.nearest=0;this.focused=-1;this.keys=this.walker.keys
    this.errors=new Set();this.orbit={az:0,el:0,target:V(),d:6,fov:39}
    this.vectors=positions.map(p=>V(p.x,p.y+.45,p.z))
    this.boxes=positions.map(p=>new T.Box3(V(-p.w/2,0,-p.l/2),V(p.w/2,p.h,p.l/2)))
    this.toLocal=positions.map(p=>new T.Matrix4().makeRotationY(-p.yaw).multiply(new T.Matrix4().makeTranslation(-p.x,-p.y,-p.z)))
    this.renderLoop=t=>this.frame(t)
 }
 async load(){
    const r=this.renderer=new T.WebGLRenderer({canvas:this.canvas,antialias:true,powerPreference:'high-performance',alpha:false,stencil:false})
    r.outputColorSpace=T.SRGBColorSpace;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.035
    const gl=r.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
    this.software=/swiftshader|llvmpipe/i.test(info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):'')
    this.small=this.software||navigator.maxTouchPoints>0&&innerWidth<1000
    this.quality=this.small?.78:1
    this.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();this.callbacks.error('图形设备连接中断，已切换到高清摄影。')})
    this.canvas.addEventListener('webglcontextrestored',()=>{this.env=studio(r,this.scene);this.repaint=true})
    const target=this.mirror=new T.WebGLRenderTarget(512,288,{minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true,depthBuffer:true})
    this.reflectionCamera=new T.PerspectiveCamera();this.reflectionCamera.layers.set(1)
    this.polished=new T.Scene()
    this.floorCam=new T.PerspectiveCamera()
    this.polish=target.clone()
    this.uniforms={polishHeight:{value:-3},polish:{value:this.polish.texture},display:{value:new T.Vector2(1,1)},reflectionY:{value:-100},reflection:{value:target.texture}}
    this.resize()
    this.room=await buildRoom(this.scene,await payload('room'),this.uniforms,this.polished)
    this.callbacks.progress(1,cars.length+2)
    this.env=studio(r,this.scene)
    let next=0,done=0
    const fetchOne=async()=>{
       while(next<cars.length){
          const i=next++
          const scene=await carModel(i,false)
          this.scene.add(scene);this.low[i]=scene
          this.callbacks.progress(++done+1,cars.length+2)
          await yieldFrame()
       }
    }
    await Promise.all([fetchOne(),fetchOne(),fetchOne()])
    this.pose()
    await r.compileAsync(this.scene,this.camera)
    this.draw(true)
    this.callbacks.progress(cars.length+2,cars.length+2);this.loaded=true;this.canvas.dataset.exhibits=this.low.length
    return this
 }
 resize(){
    if(!this.renderer)return
    const w=innerWidth,h=innerHeight
    this.camera.aspect=w/h
    const limit=Math.sqrt((this.software?7.5e5:this.small?1.65e6:4.4e6)/(w*h))
    const px=Math.min(Math.max(devicePixelRatio,this.small?1:1.4),this.small?1.3:1.65,limit)*this.quality
    this.renderer.setSize(Math.round(w*px),Math.round(h*px),false)
    this.renderer.getDrawingBufferSize(this.uniforms.display.value)
    this.mirror.setSize(Math.max(128,Math.round(w*px*.48)),Math.max(96,Math.round(h*px*.48)))
    this.polish.setSize(this.mirror.width,this.mirror.height)
    this.repaint=true
 }
 stop(){
    this.walker.stop()
    this.spin=0
 }
 setActive(yes){
    if(yes===this.active)return
    this.active=yes;this.repaint=true;this.stop()
    if(this.id)cancelAnimationFrame(this.id)
    if(yes){this.clock=performance.now();this.id=requestAnimationFrame(this.renderLoop)}
 }
 walk(i=-1,level){
    this.view='walk';this.index=-1;this.tour=false;this.stop()
    if(level!==undefined)this.walker.floor(level)
    else if(i>=0)this.walker.beside(i,this.camera.aspect)
    this.repaint=true
 }
 focus(i,shot='portrait',tour=false){
    this.view='orbit';this.index=i;this.stop();this.tour=tour
    const c=shots[cars[i].key+'_'+shot],p=positions[i]
    const eye=V(...c.eye),dir=V(...c.direction)
    const o=this.orbit
    if(shot==='plan'){
       o.target.set(p.x,p.y+.28,p.z);o.d=5.77;o.az=p.yaw+Math.PI/2;o.el=Math.PI/2-.0001
    }else{
       const aim=this.vectors[i].clone()
       if(shot==='cockpit')aim.set(...localPoint(p,0,.6,.36))
       if(shot==='wing')aim.set(...localPoint(p,0,.22,p.l*.411))
       o.d=Math.max(.5,dir.dot(aim.sub(eye)))
       o.target.copy(eye).addScaledVector(dir,o.d)
       o.az=Math.atan2(-dir.x,-dir.z)
       o.el=Math.asin(-dir.y)
    }
    o.fov=c.lens;this.currentShot=shot
    this.repaint=true;this.nearest=i;this.candidate=i
 }
 rotate(x,y){
    if(this.view==='walk')this.walker.rotate(x,y)
    else{
       this.orbit.az-=x*.005;this.orbit.el=clamp(this.orbit.el+y*.0045,.012,Math.PI/2-.0001)
    }
    this.repaint=true
 }
 pan(dx,dy){
    if(this.view!=='orbit')return
    const o=this.orbit,k=2*o.d*Math.tan(this.camera.fov*rad*.5)/innerHeight
    o.target.addScaledVector(V(1,0,0).applyQuaternion(this.camera.quaternion),-dx*k)
    o.target.addScaledVector(V(0,1,0).applyQuaternion(this.camera.quaternion),dy*k)
    const v=this.vectors[this.index],p=positions[this.index]
    o.target.sub(v).clampLength(0,3).add(v);o.target.y=clamp(o.target.y,p.y+.04,p.y+1.74)
    this.repaint=true
 }
 zoom(amount){
    if(this.view==='walk')this.walker.zoom=clamp(this.walker.zoom*Math.exp(-amount*.0012),.64,3.2)
    else this.orbit.d=clamp(this.orbit.d*Math.exp(amount*.0012),.28,9.8)
    this.repaint=true
 }
 pose(){
    const cam=this.camera,w=this.walker
    if(this.view==='walk'){
       cam.position.set(w.x,w.height,w.z);cam.rotation.set(w.pitch,-w.yaw,0,'YXZ')
       cam.fov=2*Math.atan(Math.tan(51.8*rad/2)*clamp(1.778/cam.aspect,.78,1.63)/w.zoom)/rad
    }else{
       const o=this.orbit
       const x=Math.cos(o.el)*Math.sin(o.az),y=Math.sin(o.el),z=Math.cos(o.el)*Math.cos(o.az)
       const p=positions[this.index]
       const dir=V(x,y,z)
       let len=o.d
       // Pull the eye in front of a wall, a riser or a neighbouring car if they would conceal the subject.
       for(let j=.15;j<len;j+=.09){
          const px=o.target.x+x*j,pz=o.target.z+z*j,py=o.target.y+y*j
          if(Math.hypot(px,pz)>37.57||ground(px,pz)+.04>py||
             positions.some(q=>q!==p&&py<q.y+q.h+.16&&Math.abs((px-q.x)*q.c-(pz-q.z)*q.s)<q.w*.5+.10&&Math.abs((px-q.x)*q.s+(pz-q.z)*q.c)<q.l*.5+.10)){
             len=Math.max(.3,j-.13);break
          }
       }
       cam.position.copy(o.target).addScaledVector(dir,len)
       cam.position.y=Math.max(cam.position.y,p.y+.056)
       cam.lookAt(o.target)
       cam.fov=lensFor(o.fov,cam.aspect)
       if(cam.aspect<1.24)cam.fov=2*Math.atan(18/o.fov/Math.max(cam.aspect,.355))/rad
    }
    cam.updateProjectionMatrix();cam.updateMatrixWorld()
 }
 pick(x=innerWidth/2,y=innerHeight/2){
    this.observer.setFromCamera({x:x/innerWidth*2-1,y:1-y/innerHeight*2},this.camera)
    let nearest=Infinity,which=-1
    for(let i=0;i<this.boxes.length;i++){
       const ray=this.observer.ray.clone().applyMatrix4(this.toLocal[i])
       const hit=ray.intersectBox(this.boxes[i],V())
       if(hit&&hit.distanceTo(ray.origin)<nearest){nearest=hit.distanceTo(ray.origin);which=i}
    }
    return which
 }
 async prepare(car,i){
    // Do not ask the driver to upload every albedo, normal and packed roughness
    // map on the frame on which a visitor reaches the display.
    const maps=new Set()
    car.traverse(o=>{
       if(o.isMesh)for(const value of Object.values(o.material))if(value?.isTexture)maps.add(value)
    })
    await this.renderer.compileAsync(car,this.camera,this.scene)
    let start=performance.now(),pixels=0
    for(const t of maps){
       if(this.wanted!==i)return
       this.renderer.initTexture(t)
       pixels+=t.image.width*t.image.height
       if(pixels>1430000||performance.now()-start>2.35){
         await yieldFrame();start=performance.now();pixels=0
       }
    }
 }
 async detail(i){
    this.wanted=i
    if(this.busy||i===this.hd||this.errors.has(i))return
    this.busy=true
    if(this.high){
       this.low[this.hd].visible=true;release(this.high);this.high=null;this.hd=-1;this.canvas.dataset.hd='';this.repaint=true
    }
    if(i>=0){
       this.callbacks.quality(i,'loading')
       try{
         const car=await carModel(i,true)
         if(this.wanted===i)await this.prepare(car,i)
         if(this.wanted===i){
           this.high=car;this.hd=i;this.canvas.dataset.hd=positions[i].key
           this.scene.add(car);this.low[i].visible=false;this.repaint=true
           this.callbacks.quality(i,'ready')
         }else release(car)
       }catch(e){
         console.error(e);this.errors.add(i);this.callbacks.quality(i,'failed')
       }
    }else this.callbacks.quality(-1,'')
    this.busy=false
    if(this.wanted!==i)this.detail(this.wanted)
 }
 draw(force=false){
    const r=this.renderer,cam=this.camera
    const dist=this.vectors.map(v=>cam.position.distanceTo(v))
    const nearD=Math.min(...dist)
    this.nearest=dist.indexOf(nearD)
    let i=this.index
    if(i<0){
       // The viewer can be standing behind one car while examining the next.
       // Prefer a visible silhouette and keep the existing one near a tie.
       const forward=cam.getWorldDirection(V())
       let score=Infinity
       for(let j=0;j<positions.length;j++){
         const dot=forward.dot(this.vectors[j].clone().sub(cam.position))/dist[j]
         if(dot<.58-1.75/dist[j])continue
         const cost=dist[j]*(1+1.25*(1-dot))*(j===this.hd?.913:1)
         if(cost<score){score=cost;i=j}
       }
    }
    const visible=i>=0
    if(!visible)i=this.nearest
    const p=positions[i],d=dist[i]
    if(!force){
       const running=Math.hypot(this.walker.vx,this.walker.vz)>4
       const inspect=this.view==='orbit'||(visible&&(!running||d<4.15)&&(d<(i===0?9.63:7.45)||(this.walker.zoom>1.25&&d<12)))
       const desired=inspect?i:this.hd>=0&&dist[this.hd]<12?this.hd:-1
       if(this.candidate!==desired){this.candidate=desired;this.since=performance.now()}
       if(this.view==='orbit'||performance.now()-this.since>125)this.detail(desired)
    }
    this.uniforms.reflectionY.value=-100
    this.uniforms.polishHeight.value=-100
    if(!this.small){
       const h=this.view==='walk'?(this.walker.base<.68?0:this.walker.base<2.26?1.36:3.16):p.base
       this.uniforms.polishHeight.value=h
       const f=this.floorCam
       f.position.copy(cam.position);f.position.y=2*h-cam.position.y
       const ray=cam.getWorldDirection(V());ray.y=-ray.y
       f.up.copy(V(0,1,0).applyQuaternion(cam.quaternion));f.up.x*=-1;f.up.z*=-1
       f.lookAt(ray.add(f.position));f.projectionMatrix.copy(cam.projectionMatrix)
       r.setRenderTarget(this.polish);r.setClearColor(0,0);r.render(this.polished,f);r.setRenderTarget(null)
    }
    if(!this.small&&visible&&d<10&&cam.position.y>p.y+.035){
       const mirror=this.reflectionCamera
       mirror.position.copy(cam.position);mirror.position.y=2*p.y-cam.position.y
       const dir=cam.getWorldDirection(V());dir.y*=-1
       mirror.up.copy(V(0,1,0).applyQuaternion(cam.quaternion));mirror.up.x*=-1;mirror.up.z*=-1
       mirror.lookAt(dir.add(mirror.position));mirror.projectionMatrix.copy(cam.projectionMatrix)
       const bg=this.scene.background;this.scene.background=null
       // Only the near vehicle is reflected, using the display LOD in the roughness mip chain.
       const hide=this.low.map(o=>o.visible)
       this.low.forEach((o,index)=>o.visible=index===i)
       if(this.high)this.high.visible=false
       r.setRenderTarget(this.mirror);r.setClearColor(0x000000,0);r.render(this.scene,mirror);r.setRenderTarget(null)
       this.low.forEach((o,index)=>o.visible=hide[index])
       if(this.high)this.high.visible=true
       this.scene.background=bg;this.uniforms.reflectionY.value=p.y
    }
    r.render(this.scene,cam)
    this.repaint=false
    if(this.view==='walk'){
      const hit=this.pick()
      this.callbacks.location(this.walker,hit,this.nearest,nearD)
    }
 }
 frame(t){
    if(!this.active)return
    this.id=requestAnimationFrame(this.renderLoop)
    if(document.hidden)return
    const dt=clamp((t-this.clock)*.001,.001,.1);this.clock=t
    if(this.view==='walk'&&this.walker.advance(dt))this.repaint=true
    if(this.tour)this.callbacks.advance(dt)
    if(this.repaint){
       this.pose();this.draw()
    }else if(this.candidate!==undefined&&this.wanted!==this.candidate&&t-this.since>125)this.detail(this.candidate)
 }
}
