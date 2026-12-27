// The reservoir uses a second, horizontally clipped reflection. Its projection
// is independent of the sloping road mirror, so the two never feed back.
function makeReservoir(kit){
 const surface=new THREE.PlaneGeometry(764,648,1,1);
 surface.rotateX(-Math.PI*.5);surface.translate(621,lakeLevel,512);
 const timer={value:0},vp=new THREE.Matrix4(),rt=new THREE.WebGLRenderTarget(640,360,{type:hdr,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
 const mirror=new THREE.PerspectiveCamera(),fwd=vec(),clip=new THREE.Vector4(),q=new THREE.Vector4();
 const lake=new THREE.Mesh(surface,new THREE.ShaderMaterial({
   uniforms:{horizonTex:{value:scans.horizon},rndMap:{value:grainAtlas},solar:{value:sunDir},refl:{value:rt.texture},
     mirror:{value:vp},timer,useLakePass:{value:0}},
   vertexShader:`varying vec3 water;
    void main(){water=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   fragmentShader:panoramaGLSL+noiseGLSL+`
   uniform mat4 mirror;
   uniform float timer,useLakePass;
   uniform sampler2D refl;
   varying vec3 water;
   void main(){
     vec2 p=water.xz;
     vec3 eye=normalize(cameraPosition-water);
     float dist=length(cameraPosition-water);
     vec2 a=texture2D(rndMap,p*vec2(.004,.012)+timer*vec2(.0003,.00087)).rg-.5;
     vec2 b=texture2D(rndMap,p*vec2(.013,.042)-timer*.00142).gb-.5;
     vec2 breeze=a*.135+b*.074;
     vec3 n=normalize(vec3(breeze.x,1.,breeze.y));
     vec3 r=reflect(-eye,n);
     vec4 projected=mirror*vec4(water,1.);
     vec2 st=.5+projected.xy/max(.01,projected.w)*.5+breeze*vec2(.056,.098);
     float border=min(min(st.x,1.-st.x),min(st.y,1.-st.y));
     vec3 img=textureLod(refl,st,1.62).rgb;
     float fres=.065+.83*pow(1.-max(0.,dot(n,eye)),3.);
     vec3 shimmer=mix(dome(r),img,useLakePass*smoothstep(0.,.1,border));
     vec3 base=vec3(.022,.159,.159)*(.81+valNoise(p*.037)*.24);
     vec3 c=mix(base,shimmer*vec3(.74,.876,.932),fres);
     c+=vec3(1.,.81,.49)*4.6*pow(max(.0,dot(r,solar)),1272.);
     c=mix(c,vec3(.528,.677,.728),1.-exp(-.000002*dist*dist));
     gl_FragColor=vec4(c,1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
   }`
 }));
 lake.name='Represa / free surface';kit.whole.add(lake);
 const plane=new THREE.Plane(vec(0,1,0),-lakeLevel);
 surface.computeBoundingBox();
 const visible=new THREE.Frustum(),view=new THREE.Matrix4(),lastEye=vec();
 let last=-30;
 return (time,eye,level,load)=>{
   timer.value=time;
   const p=eye.position;
   const close=p.z>80&&p.x>177;
   const useLakePass=close&&level>0&&eye.isPerspectiveCamera&&
     visible.setFromProjectionMatrix(view.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse)).intersectsBox(surface.boundingBox);
   lake.material.uniforms.useLakePass.value=useLakePass?1:0;
   if(!useLakePass){last=-30;return}
   // Separate water and asphalt captures. Never reuse the view from the
   // previous trackside camera when the lens moves to another station.
   const skip=level===2?(load>=2?8:load?6:4):5;
   if(!snap&&last>=0&&lastEye.distanceToSquared(p)<100&&
     (frame-last<skip||level===2&&frame%2===1))return;
   last=frame;lastEye.copy(p);
   mirror.position.set(p.x,2*lakeLevel-p.y,p.z);
   eye.getWorldDirection(fwd);fwd.y*=-1;
   mirror.up.set(0,1,0).applyQuaternion(eye.quaternion);mirror.up.y*=-1;
   mirror.lookAt(fwd.add(mirror.position));mirror.fov=eye.fov+6;mirror.aspect=eye.aspect;mirror.near=.2;mirror.far=eye.far;
   mirror.updateProjectionMatrix();mirror.updateMatrixWorld();
   const camPlane=plane.clone().applyMatrix4(mirror.matrixWorldInverse);
   clip.set(...camPlane.normal.toArray(),camPlane.constant);
   const e=mirror.projectionMatrix.elements;
   q.set((Math.sign(clip.x)+e[8])/e[0],(Math.sign(clip.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
   clip.multiplyScalar(2/clip.dot(q));
   e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1-.002;e[14]=clip.w;
   vp.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
   const shadows=renderer.shadowMap.needsUpdate;
   const previous=renderer.getRenderTarget(),road=pavementGroup.visible;
   renderer.shadowMap.needsUpdate=false;lake.visible=pavementGroup.visible=false;
   try{
     renderer.setRenderTarget(rt);renderer.render(scene,mirror);
     // A successful capture already refreshed the scene's world matrices.
     return scene.matrixWorldAutoUpdate
   }finally{
     renderer.setRenderTarget(previous);lake.visible=true;
     pavementGroup.visible=road;renderer.shadowMap.needsUpdate=shadows
   }
 }
}

// Two concrete pylons carry the centre span of the municipal road. The
// bridge follows a straight reference line across the reservoir, not the track.
function reservoirBridge(kit){
 const {site,range,pick,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper,pi}=kit;
 const b=site('Ponte das Andorinhas',613,19.8,495,.122,1350);
 const {box,hoop,beam,oval,wire,flag}=b;
 box(0,-1.32,0,722,2.21,15.51,0x969184,cement);
 box(0,-.132,0,724,.263,15.12,0x323631,damper);
 for(const side of [-1,1]){
   const z=side*7.79;
   box(0,-.26,z,723,1.05,.59,linen,cement);
   box(0,.488,z,723,.67,.421,0xb6b4a0,cement);
   box(0,1.227,z,723,.098,.094,al,metal);
   box(0,.058,side*.125,723,.016,.139,ochre);
   box(0,.066,side*6.78,723,.01,.13,linen);
   for(let x=-357;x<358;x+=6.46){
     box(x,1,z,.08,.62,.084,al,metal);
     box(x,.07,side*3.5,2.87,.011,.122,linen);
   }
   for(let x=-348;x<=353;x+=30){
     const i=x+side*4;
     hoop(i,3.87,z,.146,7.83,al,metal,0);
     beam([i,7.73,z],[i,8.41,z-1.94*side],.126,al);
     box(i,8.42,z-2.05*side,.38,.17,1.076,0x585d56,metal);
     box(i,8.276,z-2.05*side,.34,.075,.879,0xffdc9a,lamp);
   }
 }
 for(const side of [-1,1]){
   const x=104*side;
   box(x,-28.1,0,16.84,5.19,27.47,0x777875,cement);
   box(x,-24.7,0,13.322,2.368,24.68,sand,cement);
   box(x,-3.378,0,7.602,3.11,22.33,linen,cement);
   for(const sz of [-1,1]){
     const z=sz*10.12;
     box(x,-12.6,z,5.38,25,4.261,sand,cement);
     beam([x,-1.35,z],[x,71.25,sz*2.335],4.22,0xe8dfc6,cement,true);
     box(x,72.518,sz*2.304,4.21,3.7,4.178,linen,cement);
     box(x,74.53,sz*2.299,2.21,.46,2.078,0xb33b31,metal);
     hoop(x,75,sz*2.3,.589,.75,0xed3525,lamp);
     for(const k of [-1,1]){
       for(let i=0;i<13;i++){
         let deck=x+k*(14.6+7.292*i),py=26.52+i*3.496,anchor=sz*8.224;
         beam([x,py,z-py*.106*sz],[deck,.65,anchor],.196,0xd4d6ce,metal);
         box(deck,.3,anchor,.728,1.76,.896,sand,cement)
       }
     }
   }
   for(const h of [14.97,60.5])box(x,h,0,3.77,2.67,18-h*.161,linen,cement);
   for(let i=0;i<5;i++){
     const support=(211+i*36.5)*side;
     box(support,-3.17,0,4.68,2.22,14.29,sand,cement);
     for(const z of [-4.8,4.8]){
       box(support,-20,z,3.94,36.2,3.99,0xc6c0a9,cement);
       box(support,-27.42,z,6.89,4,7.47,0x827e6d,cement)
     }
   }
   // End approaches settle onto the same terrain field as the surrounding city.
   const segments=side<0?16:11;
   for(let j=0;j<segments;j++){
     const x1=361+j*9,x2=x1+9,middle=side*(x1+x2)*.5;
     const h1=approachHeight(x1*side)-19.8,h2=approachHeight(x2*side)-19.8;
     const len=Math.hypot(9,h2-h1),slope=side*Math.atan2(h2-h1,9),h=.5*(h1+h2);
     box(middle,h-1.05,0,len+.1,1.703,15.47,0x777265,cement,0,0,slope);
     box(middle,h-.102,0,len+.012,.205,15.49,0x323631,damper,0,0,slope);
     for(let d of [-1,1]){
       box(middle,h+.34,7.56*d,len+.01,.717,.424,linen,cement,0,0,slope);
       box(middle,h+.038,6.78*d,len,.019,.142,linen,enamel,0,0,slope);
       box(middle,h+.038,3.53*d,3.117,.019,.134,linen,enamel,0,0,slope);
       if(j%4===1&&j<15&&side<0)box(middle,h-11,d*4.73,3.18,19.5,3.781,sand,cement);
     }
     box(middle,h+.038,0,len,.012,.264,ochre,enamel,0,0,slope);
   }
 }
 b.finish();
 // Parametrise each direction by travel time. The bridge, curved approaches
 // and town form one closed route, so a car never teleports between ramps.
 function lane(side){
   const samples=[],c=Math.cos(.122),s=Math.sin(.122);
   let duration=0;
   function mark(x,y,z,v){
     const last=samples[samples.length-1];
     if(last)duration+=2*Math.hypot(x-last.x,y-last.y,z-last.z)/(last.v+v);
     samples.push({x,y,z,v,t:duration})
   }
   for(let j=0;j<193;j++){
     const u=-505+j*5,d=side*2.41;
     const straight=smooth(0,106,Math.min(u+505,460-u));
     mark(613+c*u+s*d,approachHeight(u),495-s*u+c*d,7.2+straight*14.64)
   }
   for(let i=0;i<=avenue.divisions;i++){
     const a=mix(avenue.east,avenue.west,i/avenue.divisions);
     const edge=Math.min(i,avenue.divisions-i),city=smooth(8,23,edge);
     let v=7.2+city*6.48;
     for(const turn of avenue.blocks)v-=3.1*(1-smooth(.016,.086,Math.abs(turn-a)));
     mark(...avenue.deck(a,-side*mix(2.41/1.491,side<0?1.396:2.334,city)),v)
   }
   const location=t=>{
     const local=t-duration*Math.floor(t/duration);
     let lo=0,hi=samples.length-1;
     while(hi-lo>1){
       const m=(lo+hi)>>1;
       if(local<samples[m].t)hi=m;else lo=m
     }
     const a=samples[lo],b=samples[hi],u=(local-a.t)/(b.t-a.t);
     return [mix(a.x,b.x,u),mix(a.y,b.y,u),mix(a.z,b.z,u)]
   };
   return {duration,location}
 }
 const lanes=[lane(-1),lane(1)],traffic=[];
 for(let k=0;k<20;k++){
   const side=k%2?1:-1,truck=k%5===1;
   const g=site('Rodovia / '+k,0,0,0,0,1460);
   const body=pick([0xf2e8d2,0x8d3226,0x525562,0x315678,0xceb14b]);
   if(truck){
     g.box(-1,2.05,0,9.72,3.19,2.71,linen);
     g.box(5,1.79,0,2.197,2.83,2.6,body);
     g.box(5.15,2.58,0,2.064,.85,2.676,0x25434a,pane);
     g.box(0,.64,0,11.564,.8,2.316,black,damper)
   }else{
     g.box(0,.67,0,4.56,.795,1.802,body);
     g.box(-.168,1.226,0,2.476,.669,1.581,0x2c393d,pane);
     g.box(-.191,1.538,0,2.46,.131,1.623,body)
   }
   const extent=truck?4.4:1.379;
   for(const m of [-1,1])for(const z of [-1,1]){
     g.hoop(m*extent,truck?.384:.342,z*(truck?1.248:.845),truck?.97:.679,.274,black,damper,2);
     g.box(m*(truck?6.115:2.296),.784,z*.621,.123,.255,.333,m>0?0xffe8b4:0xef2414,lamp)
   }
   const parent=g.finish();
   const route=lanes[k%2];
   traffic.push({parent,side,route,truck,start:(k+range(0,.57))/20*route.duration})
 }
 return time=>{for(const {parent,route,side,start,truck} of traffic){
    const t=start+time*side,lag=truck?.271:.146;
    const [x,y,z]=route.location(t);
    const [ax,ay,az]=route.location(t-lag*side),[bx,by,bz]=route.location(t+lag*side);
    parent.position.set(x,y+(truck?.101:.002),z);
    parent.rotation.set(0,Math.atan2(az-bz,bx-ax),Math.atan2(by-ay,Math.hypot(bx-ax,bz-az)),'YXZ')
 }}
}

function waterTown(kit){
 const {site,range,pick,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper,pi,R,tau}=kit;
 const palette=[0xab9278,0xbbbfb4,0xc0c3bf,0xbcb8a0,0x9b8f7a,0xdfd6b5,0x959285,0xc1afa1,0xc0c1bd];
 const glass=[0x34434a,0x566875,0x445951,0x3d4749,0x615a52],tanks=[0xe6dbbd,0x30476c,0x67594c];
 const city=site('Orla do Vale / skyline',0,0,0,0,1660);
 const {box,hoop}=city,plots=[];
 for(let k=0;k<64;k++){
   const angle=.281+k*.0321;
   let x=599+Math.cos(angle)*range(374,463),z=521+Math.sin(angle)*range(303,383);
   const w=range(10,23),d=range(8.5,18),floors=Math.floor(range(3,9)+Math.pow(R(),2)*10),h=floors*3.18;
   if(k===38||k===9)continue;
   const [bearing,offset]=avenue.coords(x,z);
   if(Math.abs(offset)<22){
     const lot=avenue.sample(bearing,k%2===0?-24:26);
     x=lot[0];z=lot[2]
   }
   if(!avenue.clear(x,z,Math.hypot(w,d)*.53))continue;
   const y=ground(x,z);
   if(y<lakeLevel+2.75||plots.some(p=>Math.abs(x-p.x)<(p.w+w)*.5+2&&Math.abs(z-p.z)<(p.d+d)*.5+2))continue;
   plots.push({x,z,w,d});
   const foot=Math.min(y-1,...[-1,1].flatMap(s=>[-1,1].map(t=>ground(x+s*w*.5,z+t*d*.5))));
   const depth=y-foot+2.48;
   const wall=pick(palette),trim=pick(glass);
   box(x,y+(h-depth)*.5,z,w,h+depth,d,wall);
   box(x,y+h+.25,z,w+1.191,.51,d+.81,linen);
   if(R()<.8){
     box(x,y+h+1.33,z,.45*w,2.257,d*.57,wall);
     hoop(x+w*.218,y+h+2.018,z,3.25,3.74,pick(tanks));
     hoop(x-w*.3,y+h+4.198,z,.148,10,iron,metal,0);
   }
   for(let i=1;i<floors;i++){
     const windowY=y+.88+i*3.18;
     box(x,windowY,z,w+.3,1.6,d+.31,trim,pane);
     if(k%3===0)box(x,windowY-.94,z,w+.97,.32,d+1.87,linen)
   }
   const lanes=Math.floor(w/3.7);
   for(let j=1;j<lanes;j++)box(x+w*(j/lanes-.5),y+.5*h-.36,z,.51,h-.24,d+.481,wall);
   for(let j=1;j<Math.floor(d/3.6);j++)box(x,y+.5*h-.36,z+d*(j/Math.floor(d/3.6)-.5),w+.499,h-.24,.56,wall);
   box(x,y+1.607,z,w+1.657,2.928,d+1.164,wall);
   box(x,y+3.216,z,w+2.454,.37,d+1.93,linen);
   for(let i=0;i<3;i++){
     if(k%2===0)box(x+(i-1)*w*.455,y+.5*h,z,w*.103,h,d+.72,wall);
     else box(x,y+h*.5,z+(i-1)*d*.367,w+.72,h,d*.089,wall)
   }
 }
 city.finish();
 lakeshore(kit,plots);
 waterfrontDrive(kit,plots);
 // The quay and floating pontoon have separate heights. Fender tyres and
 // mooring posts sit just above the clear water.
 const marina=site('Clube Náutico / pier',port.x,lakeLevel,port.z,port.angle,906);
 const a=marina;
 // A ramp between the quay and the dry bank, with a timber deck and rails.
 for(let j=0;j<48;j++)a.box(0,.861+.034*j,-2.242-.269*j,2.74,.199,.268,0x957254,damper);
 for(let k of [-1,1]){
   for(let j=0;j<6;j++)
     a.hoop(k*1.297,.524+.319*j,-2.21-2.491*j,.116,2.949,iron);
   for(let dh of [1.47,1.99])a.beam([k*1.297,dh,-2.15],[k*1.297,dh+1.617,-14.98],.086,al);
 }

 for(let i=-5;i<=5;i++){
   a.box(i*5,.722,0,4.96,.39,4.2,0x8f7354,damper);
   for(let k of [-1,1]){
     a.hoop(i*5,-3.354,k*1.77,.26,10.48,iron);
     a.hoop(i*5,1.85,k*1.77,.296,.213,linen)
   }
   if(i%2)for(let j=0;j<6;j++){
     a.box(i*5,.464,3.47+j*2.66,1.18,.304,2.651,0xb08d66,damper);
     a.box(i*5,.156,3.47+j*2.66,.946,.365,1.272,black,damper)
   }
 }
 marina.finish();
 const sail=new THREE.BufferGeometry();
 sail.setAttribute('position',new THREE.Float32BufferAttribute([0,.1,.08,0,1,.08,0,.128,.82],3));
 sail.setIndex([0,1,2]);sail.computeVertexNormals();
 const canvas=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.82});
 canvas.name='Sunlit Dacron';
 const boats=[];
 for(let i=0;i<19;i++){
   const anchored=i<5,offset=10*i-20;
   const x=anchored?695+Math.cos(.134)*offset-Math.sin(.134)*10:range(411,823);
   const z=anchored?294+Math.cos(.134)*10+Math.sin(.134)*offset:range(394,624);
   if(ground(x,z)>lakeLevel-2.0||Math.abs(z-495+.121*(x-613))<25)continue;
   const hull=site('Veleiro '+(i+1),x,lakeLevel,z,anchored?-.134:range(-1.4,1.4),822);
   hull.oval(0,.088,0,2.896,1.585,8.61,linen);
   hull.oval(0,.23,0,2.957,1.114,8.734,blue);
   hull.box(0,.84,.369,1.515,.641,3.485,linen);
   hull.box(0,1.067,.369,1.591,.406,3.43,0x26454e,pane);
   hull.box(0,1.371,.32,1.69,.144,3.5,linen);
   hull.hoop(0,6.4,-.56,.106,12.53,al);
   hull.beam([0,9.827,-.56],[0,.56,3.394],.045,al);
   hull.beam([0,10,-.56],[0,.56,-3.64],.045,al);
   if(!anchored){
     hull.place(sail,canvas,linen,0,1.081,-1.036,1,11,5,0);
     hull.place(sail,canvas,pick([linen,red,ochre,linen,blue]),0,1.295,-.004,1,8.84,-4.17,0)
   }
   boats.push(hull.finish())
 }
 return time=>boats.forEach((b,i)=>{
   b.rotation.z=.038*Math.sin(.88*time+i*8.1);
   b.position.y=lakeLevel+.071*Math.sin(.99*time+i*3.3)
 })
}
