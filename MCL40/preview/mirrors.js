/* 2026-12-26 · Codex。由 W17/game/decoder.js 的镜心反射扩展至双侧原件曲面。 */
import * as T from 'three'

const v=a=>new T.Vector3(...a)

export function mirrors(root,world,axes) {
  const {renderer,scene}=world
  const mirrorList=['L','R'].map(side=>{
    const data=axes.mirrors[side],shell=root.getObjectByName('Mirror'+side)
    let screen
    shell.traverse(o=>{if(o.isMesh && o.material.name==='Mirror '+side)screen=o})
    if(!screen)throw Error('缺少镜面 '+side)
    const g=screen.geometry
    const c=v(data.center),n=v(data.normal).normalize()
    const target=new T.WebGLRenderTarget(896,224,{
      type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
      depthBuffer:true,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter
    })
    const camera=new T.PerspectiveCamera(10,4,.075,45)
    camera.layers.enable(2)
    const feed=new T.MeshBasicMaterial({map:target.texture,color:0xeef4ff,side:T.DoubleSide})
    feed.name='MCL40 · Rear vision '+side
    const p=g.attributes.position
    const uv=new T.BufferAttribute(new Float32Array(2*p.count),2)
    g.setAttribute('uv',uv)
    const plate=screen.material
    screen.castShadow=false
    screen.updateWorldMatrix(true,false)
    const map=new T.Matrix3().getNormalMatrix(screen.matrixWorld)
    const vertices=Array.from({length:p.count},(_,i)=>({
      position:new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(screen.matrixWorld),
      normal:new T.Vector3().fromBufferAttribute(g.attributes.normal,i).applyNormalMatrix(map),
      point:new T.Vector3()
    }))
    return {side,screen,c,n,plate,vertices,camera,feed,target,uv,direction:new T.Vector3(),frames:0}
  })

  const calc=new T.Vector3(),frustum=new T.Frustum(),proj=new T.Matrix4()
  const lastEye=new T.Vector3(999,999,999)
  let counter=0
  function project(m,eye) {
    const {camera,c,n,direction,vertices,uv}=m
    direction.copy(c).sub(eye).normalize().reflect(n)
    camera.position.copy(c).addScaledVector(n,.005)
    camera.lookAt(calc.copy(camera.position).add(direction))
    camera.updateMatrixWorld(true)
    let half=.04,minU=1,maxU=0,minV=1,maxV=0
    for(const {position,normal,point} of vertices){
      // 投影到后轴深度，补偿镜心与单个顶点间的视差。保留原件外凸曲率。
      calc.copy(position).sub(eye).normalize().reflect(normal)
      const z=Math.abs(calc.z)>.1?(axes.rear.z-position.z)/calc.z:3
      point.copy(position).addScaledVector(calc,z>0?T.MathUtils.clamp(z,1,4.5):3)
      calc.copy(point).applyMatrix4(camera.matrixWorldInverse)
      half=Math.max(half,Math.abs(calc.x/camera.aspect/calc.z),Math.abs(calc.y/calc.z))
    }
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(1.05*half))
    camera.updateProjectionMatrix()
    for(const [i,{point}] of vertices.entries()){
      calc.copy(point).project(camera)
      const x=.5+.5*calc.x,y=.5+.5*calc.y
      uv.setXY(i,x,y)
      minU=Math.min(minU,x)
      maxU=Math.max(maxU,x)
      minV=Math.min(minV,y)
      maxV=Math.max(maxV,y)
    }
    uv.needsUpdate=true
    m.range=[minU,minV,maxU,maxV]
  }

  function update(camera,force=false,animate=false) {
    const eye=camera.position
    frustum.setFromProjectionMatrix(proj.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
    const moved=lastEye.distanceToSquared(eye)>1e-11
    lastEye.copy(eye)
    const needed=[]
    for(const m of mirrorList){
      const {screen,c,n}=m
      const viewing=screen.visible && c.distanceToSquared(eye)<8 &&
        calc.copy(eye).sub(c).normalize().dot(n)>.08 && frustum.intersectsObject(screen)
      const changed=screen.material!==m.feed
      screen.material=viewing?m.feed:m.plate
      if(!viewing)continue
      if(moved || changed || !m.frames)project(m,eye)
      if(force || moved || changed || !m.frames || animate)needed.push(m)
    }
    if(!needed.length)return
    const previous=renderer.getRenderTarget(),shadow=renderer.shadowMap.needsUpdate
    const vis=mirrorList.map(m=>m.screen.visible)
    try{
      renderer.shadowMap.needsUpdate=false
      for(const m of mirrorList)m.screen.visible=false
      const jobs=!force&&!moved&&animate&&needed.length===2?[needed[counter++%2]]:needed
      for(const m of jobs){
        renderer.setRenderTarget(m.target)
        renderer.render(scene,m.camera)
        m.frames++
      }
    }finally{
      mirrorList.forEach((m,i)=>{m.screen.visible=vis[i]})
      renderer.shadowMap.needsUpdate=shadow
      renderer.setRenderTarget(previous)
    }
  }

  function stats() {
    return mirrorList.map(m=>({
      side:m.side,projectedVertices:m.vertices.length,normal:m.n.toArray(),
      active:m.screen.material===m.feed,frames:m.frames,
      direction:m.direction.toArray(),range:m.range
    }))
  }

  function verify(camera) {
    // 仅供本地离线验收。拍摄原图后，在车尾方向短暂放置一对只对后视相机可见的色靶。
    // 读取实际屏幕像素，核对世界左侧仍在成像左侧，恢复原场景再返回。
    camera.updateMatrixWorld(true)
    update(camera,true)
    const m=mirrorList.filter(item=>item.screen.material===item.feed)
      .sort((a,b)=>Math.abs(calc.copy(a.c).project(camera).x)-Math.abs(calc.copy(b.c).project(camera).x))[0]
    if(!m)throw Error('请先选择车手眼位的左镜或右镜')
    const gl=renderer.getContext(),W=gl.drawingBufferWidth,H=gl.drawingBufferHeight
    let x0=W,y0=H,x1=0,y1=0
    for(const {position} of m.vertices){
      calc.copy(position).project(camera)
      const x=(calc.x+1)*W/2,y=(calc.y+1)*H/2
      x0=Math.min(x0,Math.floor(x))
      y0=Math.min(y0,Math.floor(y))
      x1=Math.max(x1,Math.ceil(x))
      y1=Math.max(y1,Math.ceil(y))
    }
    x0=Math.max(0,x0)
    y0=Math.max(0,y0)
    const w=Math.min(W,x1)-x0,h=Math.min(H,y1)-y0
    if(w<=0 || h<=0)throw Error('后视镜不在画面中')
    function pixels(){
      update(camera,true)
      renderer.render(scene,camera)
      const buffer=new Uint8Array(4*w*h)
      gl.readPixels(x0,y0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buffer)
      return buffer
    }
    // 先外移同侧真实后轮，验证镜中确有该轮的动态成像。采样在同一帧内完成并恢复原始轮位。
    const baseline=pixels()
    const rear=root.getObjectByName('CarrierR'+m.side)
    const atRest=rear.position.x
    let wheelPixels=0
    try{
      rear.position.x=(m.side==='L'?-1:1)*axes.service*.78
      const moved=pixels()
      for(let i=0;i<moved.length;i+=4){
        const delta=Math.abs(moved[i]-baseline[i])+Math.abs(moved[i+1]-baseline[i+1])+Math.abs(moved[i+2]-baseline[i+2])
        if(delta>48)wheelPixels++
      }
    }finally{
      rear.position.x=atRest
      rear.updateWorldMatrix(true,true)
    }
    const geometry=new T.SphereGeometry(.017,16,10)
    const material=new T.MeshBasicMaterial({color:0x00ff73,depthTest:false,depthWrite:false})
    const target=new T.Mesh(geometry,material)
    target.layers.set(2)
    target.renderOrder=150
    scene.add(target)
    function measure(sign){
      target.position.copy(m.c).addScaledVector(m.direction,1.08)
      target.position.x+=sign*.078
      const actual=pixels()
      let x=0,count=0
      for(let i=0;i<actual.length;i+=4){
        const delta=Math.abs(actual[i]-baseline[i])+Math.abs(actual[i+1]-baseline[i+1])+Math.abs(actual[i+2]-baseline[i+2])
        if(delta<120)continue
        x+=x0+(i/4)%w
        count++
      }
      return {x:x/count,count}
    }
    try{
      const left=measure(-1),right=measure(1)
      let energy=0,colour=0
      for(let i=0;i<baseline.length;i+=4){
        energy+=baseline[i]+baseline[i+1]+baseline[i+2]
        if(baseline[i]-baseline[i+2]>35)colour++
      }
      return {side:m.side,region:[x0,y0,w,h],baselineBrightness:energy/(3*w*h),warmPixels:colour,wheelPixels,
        leftPatchPx:left.count,rightPatchPx:right.count,leftX:left.x,rightX:right.x}
    }finally{
      scene.remove(target)
      material.dispose()
      geometry.dispose()
      update(camera,true)
      renderer.render(scene,camera)
    }
  }
  return {update,stats,verify}
}

