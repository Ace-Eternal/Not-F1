// Optional deep links leave the normal grid, car preference and lap records
// untouched. Arrivals use the same inspection controls and pro-lap physics.
const detailRequest=/^#(rb14d?|rb20|w11|mp421|x01|r26-27|r26)-(tyre|forest|grove)(?:-([0-9]{1,2}))?$/.exec(location.hash);
let woodlandTrip=null;
function detailCameras(views){
 const carDimensions={r26:[.804,.354,-1.70,.762,1.7],'r26-27':[.804,.354,-1.70,.762,1.7],x01:[.85554,.336,-1.55,.83614,1.49],w11:[.845,.335,-2,.795,1.726],
    rb20:[.845,.36,-1.90,.7975,1.7],mp421:[.724,.33,-1.68,.7095,1.48]};
 for(const [name,[x,h,z,xr,zr]] of Object.entries(carDimensions)){
   const i=carKeys.indexOf(name);
   if(!views[i])continue;
   const scale=h/.36;
   views[i].push(
     [-2.273,.306,9.94*scale,-x,h,z-.023],
     [-2.182,.53,5.605,-x,h+.185*scale,z-.081],
     [-1.038,.27,10.2*scale,-xr,h,zr+.031]
   );
 }
}
function enterDetails(){
 installFieldButtons();
 if(!detailRequest)return;
 if(detailRequest[2]==='tyre'){
   inspection.toggle();inspection.tyre();
   return
 }
 if(detailRequest[2]==='grove'){
   woodlandTrip=openWoodland(Number(detailRequest[3]||1)-1);
   return
 }
 joinWoodlandLap(568)
}
function installFieldButtons(){
 const dock=document.querySelector('#vd97 .broadcast');
 const css=document.createElement('style');
 css.textContent=`
   #vd97 .broadcast:not(.grid) .fieldShortcut{display:none}
   #vd97 .broadcast .fieldShortcut kbd{color:#ffcb73}
   #vd97 .broadcast .trailEntry kbd{color:#c6dc89}
   #vd97.portrait .broadcast.grid button{gap:6px;padding:10px 9px}
 `;
 document.head.append(css);
 function openTrail(){
   if(options.inspect)return;
   woodlandTrip=openWoodland(0)
 }
 function inspectWheel(){
   if(!options.inspect)inspection.toggle();
   inspection.tyre();snap=dirty=true
 }
 function shortcut(key,title,label,fn,cls){
   const button=document.createElement('button');
   button.type='button';button.className='fieldShortcut '+cls;
   button.setAttribute('aria-keyshortcuts',key);button.title=title+' ('+key+')';
   button.innerHTML='<kbd>'+key+'</kbd><span>'+label+'</span>';
   const run=()=>{
     if(woodlandTrip||state.started||options.watch||options.paused)return;
     button.blur();fn()
   };
   button.addEventListener('click',run);
   addEventListener('keydown',e=>{
     if(e.code!=='Key'+key||e.altKey||e.ctrlKey||e.metaKey||e.repeat)return;
     run()
   });
   dock.append(button)
 }
 shortcut('N','Look around the forest','FOREST',openTrail,'trailEntry');
 shortcut('Y','Inspect wheels and tyres','TYRES',inspectWheel,'tyreEntry')
}
function joinWoodlandLap(start){
 // Join the demonstration before the wooded left-hander. O unwinds to the
 // suspended grid state, just as if the driver had started the demo by hand.
 suspendedDrive={dynamics,selection,view:options.view,paused:false};
 options.watch=true;options.view=0;startProLap();
 for(let t=0;t<12500&&(!state.timing||state.s<start);t++)dynamics.step(1/120,held);
 snap=dirty=true
}

// The field cameras live inside the same streamed scene as the racing line.
// A short-lived idle state moves the light and the water reflection to each
// location. Dismiss the viewer to recover the unmodified race on the grid.
function woodlandStations(){
 const site=(s,d,h)=>{
   const p=sample(s);
   return vec(p.x+p.rx*d,roadY(s,d)+h,p.z+p.rz*d)
 };
 const road=(name,s,d,h,span,x,y,fov)=>({name,s,at:site(s,d,h),target:site(s+span,x,y),fov});
 const grove=(name,s,x,y,z,a,b,c,fov)=>({name,s,at:vec(x,y,z),target:vec(a,b,c),fov});
 return [
   road('林间左弯',694,-3.21,.96,34,-.7,1.56,55),
   grove('树冠下的光斑',1230,615.7,22.835,-285.764,609.164,37.42,-311.152,65),
   road('树皮与侧枝',1213,-6.84,1.31,8.5,-15,3.9,41),
   road('树根与地衣',1222,10.57,1.25,5.11,16,1.22,42),
   grove('林下蕨丛',2117.053,469.113,11.018,219.396,467.886,10.225,220.654,47),
   grove('苔藓与枯木',1070.458,592.556,31.909,-424.174,591.365,30.913,-422.633,40),
   road('雨后的直道',1226,-3.48,1.04,36,.82,.77,57),
   road('逆光上坡',189,-3.61,1.19,40,-1,0,52)
 ];
}
function openWoodland(first){
 const stations=woodlandStations();
 const home={dynamics,hud:options.hud,sound:options.sound,view:options.view};
 const signaler=new AbortController(),events={capture:true,signal:signaler.signal};
 const ui=document.createElement('section');ui.id='vdTrail';ui.setAttribute('aria-label','树林环视');
 ui.innerHTML=`
 <style>
 #vd97{display:none!important}
 #race{cursor:grab!important;touch-action:none!important}
 #race:active{cursor:grabbing!important}
 #vdTrail{position:fixed;z-index:999;inset:0;display:flex;flex-direction:column;justify-content:space-between;pointer-events:none;padding:clamp(14px,2.65vw,46px);user-select:none;font:14px/1.45 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;color:#f6f6ee;background:linear-gradient(0deg,#060b0c8a,transparent 28%,transparent 87%,#070b0d3d);text-shadow:0 1px 6px #0006}
 #vdTrail[hidden]{display:none}
 #vdTrail nav,#vdTrail footer,#vdTrail article,#vdTrail .rail{display:flex;align-items:center;gap:8px}
 #vdTrail nav,#vdTrail footer{justify-content:space-between}
 #vdTrail b{font:italic 900 17px/1 Arial,sans-serif;letter-spacing:-.5px}
 #vdTrail i{display:inline-block;transform:skew(-24deg);height:14px;width:20px;margin-right:10px;background:linear-gradient(90deg,#e94b37 24%,transparent 24% 37%,#f5862c 37% 62%,transparent 62% 74%,#ffc043 74%)}
 #vdTrail button{background:#0b1215c2;color:#f7f7ee;border:1px solid #edece82e;border-radius:4px;font:inherit;line-height:1;font-weight:570;height:39px;padding:0 13px;pointer-events:auto;cursor:pointer;backdrop-filter:blur(10px)}
 #vdTrail button:hover{border-color:#ffc043;color:#ffc043}
 #vdTrail button:focus-visible{outline:2px solid #ffc043;outline-offset:3px}
 #vdTrail .go{background:#ffc043;color:#0a1011;border:0;font-weight:650}
 #vdTrail .go:hover{color:#14181b;background:#ffd079}
 #vdTrail article{gap:clamp(12px,2vw,30px);align-items:flex-end}
 #vdTrail .num{font:600 12px/1.5 ui-monospace,Menlo,monospace;color:#ffcf63;letter-spacing:.06em}
 #vdTrail strong{display:block;font-weight:700;font-size:clamp(23px,2.4vw,42px);line-height:1.23;margin-top:5px}
 #vdTrail small{font-size:13px;color:#e1e5df}
 #vdTrail .rail>button{width:41px;padding:0;font:23px/1 Arial}
 #vdTrail .rail>div{display:flex;gap:6px;white-space:nowrap}
 #vdTrail kbd{color:inherit;opacity:.72;margin-left:6px;font:12px Menlo,monospace}
 @media(max-width:810px){#vdTrail small,#vdTrail kbd{display:none}#vdTrail button{padding:0 10px;font-size:13px}#vdTrail nav{flex-wrap:wrap}#vdTrail b{font-size:14px}#vdTrail .rail>button{width:36px}}
 @media(max-width:500px){#vdTrail b{display:none}#vdTrail nav{justify-content:flex-end}#vdTrail article{width:100%;justify-content:space-between}#vdTrail .num{font-size:11px}#vdTrail strong{font-size:21px}}
 @media(max-width:374px){#vdTrail button{font-size:12px;padding:0 6px}#vdTrail .rail{gap:5px}#vdTrail .rail>button{width:33px}}
 </style>
 <nav>
  <b><i></i>VALE DOURADO</b>
  <div class="rail">
   <button data-act="prev" aria-label="上一个机位">‹</button>
   <button data-act="next" aria-label="下一个机位">›</button>
  </div>
 </nav>
 <footer><article>
   <div aria-live="polite"><span class="num"></span><strong></strong></div>
   <div class="rail">
    <button data-act="out" aria-label="缩小画面">−</button>
    <button data-act="in" aria-label="放大画面">+</button>
   </div>
 </article><small>拖动环视　滚轮缩放　C 切换机位　R 复位</small></footer>`;
 const buttons=document.createElement('div');
 buttons.innerHTML='<button data-act="hide">隐藏界面<kbd>H</kbd></button> <button data-act="exit">发车位<kbd>Esc</kbd></button> <button class="go" data-act="drive">观看驾驶<kbd>O</kbd></button>';
 ui.querySelector('nav .rail').prepend(buttons);
 document.body.append(ui);
 const pointers=new Map();
 let index=0,az=0,tilt=0,fov=0,spin=0,pitch=0,field=0,moved=false;
 dynamics=carPhysics();state=dynamics.state;state.steeringMode=steeringMode;
 scene.remove(car.root);options.hud=false;options.sound=false;options.view=0;clearInput();
 function select(n){
   index=(n+stations.length)%stations.length;
   const st=stations[index],dir=st.target.clone().sub(st.at).normalize(),p=sample(st.s);
   Object.assign(state,{s:st.s,x:p.x,y:p.y,z:p.z,yaw:Math.atan2(p.tx,-p.tz)});
   spin=az=Math.atan2(dir.x,-dir.z);pitch=tilt=Math.asin(dir.y);field=fov=st.fov;
   ui.querySelector('strong').textContent=st.name;
   ui.querySelector('.num').textContent=String(index+1).padStart(2,'0')+' / 0'+stations.length+'   ·   '+Math.round(st.s)+' m';
   pointers.clear();snap=dirty=true
 }
 function place(dt,cut){
   const k=cut?1:1-Math.exp(-dt*21);
   az+=(spin-az)*k;tilt+=(pitch-tilt)*k;fov+=(field-fov)*k;
   camera.position.copy(stations[index].at);
   camera.up.set(0,1,0);
   camera.rotation.set(tilt,-az,0,'YXZ');
   camera.fov=Math.min(101,fov*Math.max(1,Math.min(1.45,1.11/camera.aspect)));
   camera.updateProjectionMatrix();camera.updateMatrixWorld()
 }
 function leave(drive){
   const start=stations[index].s;
   signaler.abort();ui.remove();woodlandTrip=null;
   scene.add(car.root);dynamics=home.dynamics;state=dynamics.state;
   options.hud=home.hud;options.sound=home.sound;options.view=home.view;
   clearInput();snap=dirty=true;acc=lastTime=0;
   if(drive)joinWoodlandLap(Math.max(0,start-67));
 }
 function zoom(ratio){field=clamp(field*ratio,14,87)}
 function action(id){
   if(id==='prev'||id==='next')select(index+(id==='prev'?-1:1));
   if(id==='reset')select(index);
   if(id==='hide')ui.hidden=!ui.hidden;
   if(id==='out'||id==='in')zoom(id==='out'?1.18:1/1.18);
   if(id==='exit'||id==='drive')leave(id==='drive')
 }
 ui.addEventListener('click',e=>{
   const b=e.target.closest('button');if(b)action(b.dataset.act)
 },events);
 const hotkeys={KeyC:'next',ArrowRight:'next',ArrowLeft:'prev',KeyH:'hide',KeyR:'reset',
   Escape:'exit',KeyO:'drive',Equal:'in',Minus:'out',ArrowUp:'in',ArrowDown:'out'};
 addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||e.code==='Tab'||e.code==='KeyF')return;
   if((e.code==='Space'||e.code==='Enter')&&e.target.closest?.('#vdTrail button')){
     e.stopImmediatePropagation();return
   }
   e.preventDefault();e.stopImmediatePropagation();
   const id=hotkeys[e.code];
   if(id&&(!e.repeat||id==='in'||id==='out'))action(id)
 },events);
 addEventListener('keyup',e=>e.stopImmediatePropagation(),events);
 canvas.addEventListener('wheel',e=>{
   e.preventDefault();e.stopImmediatePropagation();zoom(Math.exp(.00159*clamp(e.deltaY,-180,180)))
 },{...events,passive:false});
 canvas.addEventListener('pointerdown',e=>{
   if(e.button!==0||pointers.size>=2)return;
   canvas.setPointerCapture(e.pointerId);
   pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
   moved=pointers.size>1;e.stopImmediatePropagation()
 },events);
 canvas.addEventListener('pointermove',e=>{
   const p=pointers.get(e.pointerId);if(!p)return;
   const x=e.clientX,y=e.clientY;
   if(pointers.size===2){
     const b=Array.from(pointers.values()).find(t=>t!==p);
     zoom(Math.max(6,Math.hypot(b.x-p.x,b.y-p.y))/Math.max(6,Math.hypot(b.x-x,b.y-y)))
   }else{
     const amount=camera.fov*Math.PI/180/innerHeight;
     spin-=(x-p.x)*amount;
     pitch=clamp(pitch+(y-p.y)*amount,-1.41,1.49)
   }
   if(Math.abs(x-p.x)+Math.abs(y-p.y)>1)moved=true;
   p.x=x;p.y=y;e.stopImmediatePropagation()
 },events);
 function lift(e){
   if(!pointers.has(e.pointerId))return;
   if(e.type==='pointerup'&&!moved&&ui.hidden)ui.hidden=false;
   pointers.delete(e.pointerId);e.stopImmediatePropagation()
 }
 for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,lift,events);
 canvas.addEventListener('dblclick',e=>{e.stopImmediatePropagation();action('reset')},events);
 select(clamp(first,0,stations.length-1));
 return {place}
}
