// Paused, physical lens sampling of the running scene. The physics clock,
// profile and camera preference are restored together when the session ends.
function makePhotoMode(){
 const T=THREE,view=el('finder'),canvas=el('race'),status=el('developing'),save=el('expose');
 const center=vec(),eye=vec(),aim=vec(),side=vec(),up=vec(),mount=vec();
 const targets=Array.from({length:2},()=>new T.WebGLRenderTarget(4,4,{type:hdr,depthBuffer:false}));
 const mixPass=new T.ShaderMaterial({depthTest:false,depthWrite:false,
   uniforms:{prev:{value:null},now:{value:null},fraction:{value:1}},
   vertexShader:'varying vec2 tc;void main(){tc=uv;gl_Position=vec4(position.xy,0.,1.);}',
   fragmentShader:`varying vec2 tc;uniform float fraction;uniform sampler2D prev,now;
    void main(){
      vec3 sampleColor=min(texture2D(now,tc).rgb,vec3(28.));
      if(fraction<1.)sampleColor=mix(texture2D(prev,tc).rgb,sampleColor,fraction);
      gl_FragColor=vec4(sampleColor,1.);
    }`
 });
 const lens=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),mixPass);
 const poses=['迎面','路肩','追焦','高位'];
 const apertures=[2.8,5.6,11];
 let previous=null,pass=0,total=0,printing=false,entry=0,aperture=1,down=null;
 let distance=10,az=0,elevation=0,mm=50,preview=0,lastActivity=0;
 const coarse=matchMedia('(pointer:coarse)').matches;
 function halton(n,base){
   let h=0,t=1;
   while(n>0){t/=base;h+=t*(n%base);n=Math.floor(n/base)}
   return h
 }
 function accumulate(image){
    const [dst,src]=pass%2?[targets[1],targets[0]]:targets;
    dst.setSize(image.width,image.height);
    const u=mixPass.uniforms;
    u.prev.value=src.texture;u.now.value=image.texture;u.fraction.value=1/(pass+1);
    renderer.setRenderTarget(dst);renderer.render(quad,lens);
    return dst.texture;
 }
 function begin(high=false){
   printing=high;
   pass=0;total=high?48:coarse?12:24;
   lastActivity=performance.now();
   view.classList.toggle('printing',printing);
   save.disabled=printing;
   status.textContent=printing?'正在渲染…':'';
   dirty=snap=true;
 }
 function size(high=false){
   // Render at the exact aspect of the exported frame even in a tall window.
   preview=Math.max(960,Math.min(coarse?1440:2400,Math.round(Math.min(innerWidth,innerHeight*16/9)*(devicePixelRatio||1)/16)*16));
   film.resize(2,high?Math.min(3840,Math.floor(renderer.capabilities.maxTextureSize/16)*16):preview);
   begin(high);
 }
 function choose(next){
   entry=(next+poses.length)%poses.length;
   const v=state;
   const track=(delta,d,z)=>{
     const s=clamp(v.s+delta,12,513),p=sample(s);
     eye.set(p.x+p.rx*d,roadY(s,d)+z,p.z+p.rz*d)
   };
   center.set(v.x,v.y+.57,v.z);
   const bend=v.s>202&&v.s<341;
   const front=v.s<485?1:-1,back=v.s>44?-1:1;
   if(entry===0)track(20*front,bend?3.45:1.97,bend?.46:.86);
   if(entry===1)track(18*front,bend?-5.7:-3.0,bend?.82:1.17);
   if(entry===2)track(23*back,bend?-5.2:-3.4,1.12);
   if(entry===3)track(16*back,bend?6.25:3.0,7.65);
   mount.subVectors(eye,center);
   distance=Math.max(3.6,mount.length());
   elevation=Math.asin(clamp(mount.y/distance,-1,1));
   az=Math.atan2(mount.x,mount.z);
   mm=clamp(36*distance/([5.46,8.12,8.35,13.8][entry]),20,260);
   el('photoPose').textContent=poses[entry]+'  ›';
   describe();begin();
 }
 function describe(){
   el('photoLens').textContent=Math.round(mm)+' mm';
   el('photoStop').textContent='ƒ/'+apertures[aperture];
 }
 function place(){
   const r=distance*Math.cos(elevation);
   eye.set(r*Math.sin(az),distance*Math.sin(elevation),r*Math.cos(az)).add(center);
   const q=nearRoad(eye.x,eye.z);
   eye.y=Math.max(eye.y,roadY(q.s,q.d)+.16);
   aim.copy(center).addScaledVector(side.set(Math.sin(state.yaw),0,-Math.cos(state.yaw)),entry===0?.12:0);
   camera.position.copy(eye);camera.up.set(0,1,0);camera.lookAt(aim);
   camera.near=.062;camera.fov=2*Math.atan(18/mm/camera.aspect)*180/Math.PI;
   camera.updateProjectionMatrix();camera.updateMatrixWorld();
   if(pass){
     // Sample a circular entrance pupil. Translate the eye, then move the
     // frustum in the opposite direction to preserve the in-focus plane.
     const radius=mm*.0005/apertures[aperture]*Math.sqrt(halton(pass,5));
     const theta=pass*2.39996322972865,dx=Math.cos(theta)*radius,dy=Math.sin(theta)*radius;
     const depth=Math.max(.4,eye.distanceTo(aim));
     const proj=camera.projectionMatrix,m=proj.elements;
     side.setFromMatrixColumn(camera.matrixWorld,0);up.setFromMatrixColumn(camera.matrixWorld,1);
     camera.position.addScaledVector(side,dx).addScaledVector(up,dy);
     m[8]=-dx*m[0]/depth+(2*halton(pass,2)-1)/canvas.width;
     m[9]=-dy*m[5]/depth+(2*halton(pass,3)-1)/canvas.height;
     camera.projectionMatrixInverse.copy(proj).invert();camera.updateMatrixWorld();
   }
 }
 function expose(){
    const filename='Karussell-'+model+'-'+Math.round(state.s)+'m-'+Math.round(mm)+'mm.png';
    canvas.toBlob(blob=>{
      if(!blob){status.textContent='照片保存失败';return}
      const a=document.createElement('a');a.download=filename;
      a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
    },'image/png');
    printing=false;save.disabled=false;view.classList.remove('printing');
    status.textContent=canvas.width+' × '+canvas.height+'   已生成';
 }
 function tick(){
   if(pass>=total || (pass>0&&(down||performance.now()-lastActivity<75)))return;
   if(pass===0){
     renderDrive(0)
   }else{
     place();
     const old=scene.matrixWorldAutoUpdate;
     scene.matrixWorldAutoUpdate=false;
     try{renderer.shadowMap.needsUpdate=false;film.render(0)}finally{scene.matrixWorldAutoUpdate=old}
   }
   pass++;
   if(printing)status.textContent='正在渲染  '+Math.floor(100*pass/total)+'%';
   if(pass===total&&printing)expose()
 }
 function open(){
   if(previous)return;
   previous={view:options.view,hud:options.hud,quality,paused:options.paused};
   syncPaused(true);options.view=0;options.hud=false;quality=2;
   document.body.classList.add('taking-picture');
   el('sheet').hidden=true;el('ui').hidden=true;view.hidden=false;
   view.classList.remove('quiet');
   choose(0);
   size();canvas.focus({preventScroll:true});
 }
 function close(){
   if(!previous)return;
   const back=previous;previous=null;printing=false;down=null;
   options.view=back.view;options.hud=back.hud;quality=back.quality;
   document.body.classList.remove('taking-picture');el('ui').hidden=!back.hud;view.hidden=true;
   for(const rt of targets)rt.dispose();
   mixPass.uniforms.prev.value=mixPass.uniforms.now.value=null;
   film.resize(quality);dirty=snap=true;
   if(back.paused)menu(run.ended?'finish':'pause');else resume();
 }
 function zoom(factor){
    mm=clamp(mm*factor,18,300);describe();begin()
 }
 function photoAction(action){
   if(action==='close'){close();return}
   if(printing)return;
   if(action==='pose')choose(entry+1);
   if(action==='wider')zoom(.86);
   if(action==='tighter')zoom(1/.86);
   if(action==='aperture'){aperture=(aperture+1)%apertures.length;describe();begin()}
   if(action==='export'){size(true)}
   if(action==='ui')view.classList.toggle('quiet')
 }
 function key(e){
   const cmd={KeyJ:'close',Escape:'close',KeyP:'close',KeyH:'ui',KeyC:'pose',KeyB:'aperture',
              KeyS:'export',Minus:'wider',Equal:'tighter'}[e.code];
   if(cmd){e.preventDefault();if(!e.repeat)photoAction(cmd)}
 }
 view.addEventListener('click',e=>{
   const button=e.target.closest('[data-photo]');if(button)photoAction(button.dataset.photo)
 });
 canvas.addEventListener('pointerdown',e=>{
   if(!previous||printing||e.button!==0)return;
   canvas.setPointerCapture(e.pointerId);
   down=[e.clientX,e.clientY,az,elevation,e.pointerId]
 });
 canvas.addEventListener('pointermove',e=>{
   if(!previous||printing||!down||e.pointerId!==down[4])return;
   az=down[2]-(e.clientX-down[0])*4.5/innerWidth;
   elevation=clamp(down[3]+(e.clientY-down[1])*1.65/innerHeight,-.12,1.42);
   begin()
 });
 const end=e=>{if(down&&down[4]===e.pointerId)down=null};
 canvas.addEventListener('lostpointercapture',end);canvas.addEventListener('pointerup',end);canvas.addEventListener('pointercancel',end);
 canvas.addEventListener('wheel',e=>{
   if(!previous||printing)return;
   e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-120,120)*.0017));
 },{passive:false});
 return {get active(){return !!previous},open,close,tick,accumulate,place,key,size};
}
let finder;
