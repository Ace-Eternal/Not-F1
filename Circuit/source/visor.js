// Side spray only reaches an exposed helmet. Integrate drops in visor space,
// with separate source terms for the left and right contact patches.
function makeVisorSpray(){
 const T=THREE,r=rng(430807),capacity=87,cloud=[],acc=[0,0],lens=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const mask=new T.WebGLRenderTarget(640,360,{depthBuffer:false,type:T.UnsignedByteType});
 const inst=new T.InstancedBufferGeometry(),plane=new T.PlaneGeometry(1,1);
 inst.setAttribute('position',plane.attributes.position);inst.setIndex(plane.index);
 const param=(key,n)=>{
   const a=new T.InstancedBufferAttribute(new Float32Array(capacity*n),n);
   a.setUsage(T.DynamicDrawUsage);inst.setAttribute(key,a);return a
 };
 const point=param('drop',4),stretch=param('travel',2),aspect={value:1};
 const mat=new T.ShaderMaterial({
   uniforms:{aspect},depthWrite:false,depthTest:false,
   vertexShader:`
    attribute vec4 drop;
    attribute vec2 travel;
    uniform float aspect;
    varying vec3 bead;
    void main(){
      bead=vec3(position.xy*2.,drop.w);
      vec2 axis=normalize(travel+vec2(.0001,.001));
      vec2 q=axis*bead.y*(1.+min(.97,length(travel)*3.37))+vec2(axis.y,-axis.x)*bead.x;
      gl_Position=vec4(2.*(drop.xy+q*drop.z*vec2(aspect,1.))-1.,0.,1.);
    }`,
   fragmentShader:`
    varying vec3 bead;
    void main(){
      vec2 q=bead.xy;
      q.x*=1.+.38*max(0.,-q.y);
      float d=dot(q,q);
      if(d>=1.)discard;
      vec2 gradient=q*(.414+.586*d);
      float glint=exp(-18.*dot(q-vec2(-.26,.44),q-vec2(-.26,.44)));
      gl_FragColor=vec4(.5+.5*gradient,glint,bead.z*(1.-smoothstep(.635,1.,d)));
    }`
 });
 const drops=new T.Mesh(inst,mat);drops.frustumCulled=false;
 let owner=null;
 function resize(w,h){aspect.value=h/w;mask.setSize(Math.ceil(.75*w),Math.ceil(.75*h))}
 // Prime the spray program with one invisible instance. No rain state,
 // clock or random sequence changes during this pass.
 let ready=false;
 function draw(n){
   inst.instanceCount=n;point.needsUpdate=stretch.needsUpdate=true;
   const old=renderer.getClearAlpha();
   renderer.setRenderTarget(mask);renderer.setClearAlpha(0);
   try{renderer.render(drops,lens)}
   finally{renderer.setClearAlpha(old);renderer.setRenderTarget(null)}
 }
 function sweep(s,inside,dt){
   if(!ready&&quality){
     point.setXYZW(0,-2,-2,.001,0);stretch.setXY(0,0);
     draw(1);ready=true
   }
   if(owner!==s||!inside||!s.started||!s.formula||!quality){
     acc.fill(0);cloud.length=0;owner=s;return 0
   }
   dt=clamp(dt,0,.08);
   const v=smooth(17,73,Math.abs(s.speed)),axle=contactFor(s).front;
   if(v>.03&&s.surface==='road')for(let i=0;i<2;i++){
     const side=i?1:-1,wet=smooth(.494,.953,tireMoisture(s,side*axle.x,-axle.z));
     acc[i]+=wet*dt*(3.6+v*16.5)*v;
     if(acc[i]>=1&&cloud.length<capacity-3){
       acc[i]--;
       const x=.5+side*(.179+.299*r()),y=.36+.583*r();
       const n=1+Math.floor(3*r());
       for(let j=0;j<n;j++)cloud.push({
          x:x+(r()-.5)*.052,y:y+(r()-.5)*.067,side,
          radius:(.0022+.0049*r())*(j?.55:1),cling:.16+.63*r(),life:.47+1.19*r(),age:0,
          vx:0,vy:0,weight:.318+.586*r()
       })
     }
   }
   let n=0;
   for(let i=cloud.length-1;i>=0;i--){
     let d=cloud[i];d.age+=dt;
     if(d.age>d.life||d.x<-.01||d.x>1.01||d.y<-.01||d.y>1.01){cloud.splice(i,1);continue}
     const slip=smooth(.041,d.cling,d.age),wind=v*v*slip;
     d.vx+=(d.side*wind*.172-s.yawRate*.038-d.vx)*dt*9;
     d.vy+=(wind*(.512-.362*Math.abs(d.x-.5))-.037*slip-d.vy)*dt*8;
     d.x+=d.vx*dt;d.y+=d.vy*dt;
     const alpha=d.weight*smooth(0,.037,d.age)*(1-smooth(.58,1,d.age/d.life))*smooth(.132,.241,Math.abs(d.x-.5));
     point.setXYZW(n,d.x,d.y,d.radius,alpha);stretch.setXY(n++,d.vx,d.vy)
   }
   if(!n)return 0;
   draw(n);
   return 1
 }
 return {sweep,resize,texture:mask.texture}
}
