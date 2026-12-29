// The reference line is an aid, never a transform or a steering command for a human driver.
const runStart=28,runFinish=480;
function makeGuide(){
 const path=[];
 const step=.5;
 const loop=(a,b,f)=>{for(let x=a;x<=b;x+=step)f(x)};
 const userLine=s=>mix((krOffset(s,'left')+krOffset(s,'right'))*.5,(krOffset(s,'ci')+krOffset(s,'co'))*.5,
      smooth(151,208,s)*(1-smooth(339,403,s)));
 loop(10,516,s=>{
   let X=0,Z=0,W=0;
   for(let j=-16;j<=16;j++){
     const t=clamp(s+j*.5,10,516),q=sample(t),d=userLine(t),f=Math.exp(-j*j/66);
     X+=(q.x+q.rx*d)*f;Z+=(q.z+q.rz*d)*f;W+=f;
   }
   const p=sample(s);
   const d=(X/W-p.x)*p.rx+(Z/W-p.z)*p.rz;
   path.push({x:p.x+p.rx*d,z:p.z+p.rz*d,d,s,y:roadY(s,d),speed:56});
 });
 const at=s=>path[clamp(Math.round((s-10)/step),0,path.length-1)];
 for(const v of path){
   const a=at(v.s-6),b=at(v.s+6),ax=v.x-a.x,az=v.z-a.z,bx=b.x-v.x,bz=b.z-v.z;
   v.curve=2*(ax*bz-bx*az)/Math.max(.001,Math.hypot(ax,az)*Math.hypot(bx,bz)*Math.hypot(ax+bx,az+bz));
   const safe=Math.sqrt(12.7/Math.max(.003,Math.abs(v.curve)));
   v.speed=Math.min(50,safe, v.s>=207&&v.s<346?19.75:52);
 }
 for(let i=path.length-2;i>=0;i--){
   const n=path[i+1];path[i].speed=Math.min(path[i].speed,Math.sqrt(n.speed**2+2*10.9*step))
 }
 function command(v,chassis){
   const u=Math.max(0,v.speed),start=v.s;
   const horizon=clamp(.34*u+3.65,5.8,16);
   const target=at(start+horizon);
   const si=Math.sin(v.yaw),co=Math.cos(v.yaw),rear=chassis.wheelbase-chassis.front;
   const dx=target.x-v.x+si*rear,dz=target.z-v.z-co*rear;
   const lateral=dx*co+dz*si;
   const pursuit=Math.atan2(2*chassis.wheelbase*lateral,Math.max(dx*dx+dz*dz,2));
   const steer=clamp(pursuit*1.08,-.312,.312);
   const desired=at(start+u*.19).speed;
   let gas=clamp(.16+(desired-u)*.55,0,1);
   const brake=clamp((u-desired)*.24,0,.82);
   if(brake>.01)gas=0;
   return {gas,steer,brake,drs:false};
 }
 return {path,at,command};
}
function makeGuides(guide){
 const T=THREE;
 const group=new T.Group();scene.add(group);
 const point=(s,d,up)=>{
    const p=sample(s);
    return [p.x+p.rx*d,roadY(s,d)+up,p.z+p.rz*d];
 };
 // Survey ribbon and checker band use the same surface as the four wheel probes.
 const p=[],c=[],indices=[];
 function quad(list,cols){
    const a=p.length/3;
    p.push(...list.flat());for(const color of cols)c.push(...color);
    indices.push(a,a+1,a+2,a,a+2,a+3);
 }
 const white=[1,1,1],black=[.009,.012,.016];
 const size=krOffset(runFinish,'right')-krOffset(runFinish,'left');
 for(let i=0;i<28;i++)for(let j=0;j<3;j++){
    const left=krOffset(runFinish,'left'),s=runFinish+(j-1.5)*size/28;
    const d=left+size*i/28,inc=size/28;
    quad([point(s,d,.016),point(s,d+inc,.016),point(s+inc,d+inc,.016),point(s+inc,d,.016)],Array(4).fill((i+j)%2?white:black))
 }
 function draw(target,name,alpha){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(p,3));
    g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(indices);
    const mat=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,depthWrite:false,transparent:true,opacity:alpha,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
    const mesh=new T.Mesh(g,mat);mesh.name=name;mesh.renderOrder=3;target.add(mesh);
    p.length=c.length=indices.length=0;
    return mesh
 }
 draw(scene,'Timing line',.94);
 const mint=[.085,.96,.52],amber=[1,.55,.038],red=[1,.075,.018];
 for(let s=runStart+5;s<runFinish-2;s+=4){
   const v=guide.at(s),toward=guide.at(s+1.24);
   const color=v.speed>guide.at(s+8).speed+.62?red:v.speed<22?amber:mint;
   for(const side of [-1,1]){
     const q=[point(s,v.d+side*.284,.032),point(s,v.d+side*.426,.032),point(s+1.23,toward.d,.032),point(s+.79,guide.at(s+.8).d,.032)];
     quad(q,Array(4).fill(color));
   }
 }
 const line=draw(group,'Practice line',.63);
 line.material.onBeforeCompile=sh=>{
    sh.uniforms.krCar={value:new T.Vector3()};
    line.userData.car=sh.uniforms.krCar.value;
    sh.vertexShader='varying vec3 onRoad;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n onRoad=position;');
    sh.fragmentShader='uniform vec3 krCar; varying vec3 onRoad;\n'+sh.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n float d=length(onRoad-krCar); diffuseColor.a*=smoothstep(3.,9.,d)*(1.-smoothstep(64.,95.,d));');
 };
 // Two small chequer boards mark the end of the local timing sector.
 const sign=tex(256,176,(c,w,h)=>{
   c.fillStyle='#111817';c.fillRect(0,0,w,h);
   c.fillStyle='#edffdb';for(let y=0;y<2;y++)for(let x=0;x<8;x++)if((x+y)%2)c.fillRect(x*32,y*32,32,32);
   c.font='900 54px Arial';c.textAlign='center';c.fillText('FINISH',128,139);
 });
 const basis=sample(runFinish);
 for(const side of [-1,1]){
    const d=krOffset(runFinish,side<0?'left':'right')+.98*side;
    const origin=vec(...point(runFinish,d,0));
    const board=new T.Mesh(new T.PlaneGeometry(1.2,.825),new T.MeshBasicMaterial({map:sign,side:T.DoubleSide}));
    board.position.copy(origin);board.position.y+=1.71;board.rotation.y=Math.atan2(-basis.tx,-basis.tz);
    const stem=new T.Mesh(new T.CylinderGeometry(.039,.05,1.71,8),new T.MeshStandardMaterial({color:0x56574e}));
    stem.position.copy(origin);stem.position.y+=.75;scene.add(board,stem);
 }
 return {update(v,active){
   group.visible=active;
   if(line.userData.car)line.userData.car.set(v.x,v.y,v.z);
 }};
}
