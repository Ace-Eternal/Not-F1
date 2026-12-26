let sf26Studio;
function makeSF26Studio(){
 const T=THREE,room=new T.Scene(),set=new T.Group();
 room.add(set);room.background=new T.Color(.0041,.0046,.0075);
 const lampBox=new T.WebGLCubeRenderTarget(512,{type:hdr,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
 const camera360=new T.CubeCamera(.1,35,lampBox),rig=new T.Scene();
 const source=new T.Mesh(new T.SphereGeometry(9,48,26),new T.ShaderMaterial({
   side:T.BackSide,depthWrite:false,
   vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`
     varying vec3 d;
     float panel(float v,float lo,float hi,float w){
       return smoothstep(lo-w,lo+w,v)*(1.-smoothstep(hi-w,hi+w,v));
     }
     void main(){
       vec3 ray=normalize(d);
       float u=abs(ray.x),v=ray.y,r=ray.z;
       float base=.009+.046*(1.-smoothstep(-.32,.024,v));
       float side=panel(u,.69,1.04,.045);
       float front=smoothstep(.39,.76,-r),back=smoothstep(.37,.81,r);
       float soft=panel(u,.45,.73,.054)*panel(v,.14,.746,.094);
       float strip=side*panel(v,.275,.488,.03)*2.87;
       float wall=panel(u,.775,.871,.013)*panel(v,-.11,.612,.038)*2.99;
       float crown=panel(v,.81,1.05,.071)*(.29+.32*u);
       float lower=panel(v,-.227,-.143,.018)*(1.57*front+.51*side);
       float nose=panel(v,.05,.173,.026)*panel(u,.188,.842,.07)*front*3.94;
       float rear=panel(v,.455,.551,.036)*back*2.012;
       float key=panel(v,.671,.782,.066)*panel(u,.086,.604,.081)*smoothstep(.24,.63,r)*5.43;
       float halo=panel(v,.875,.963,.031)*panel(u,.13,.71,.041)*smoothstep(-.18,.33,r)*1.95;
       float sill=panel(v,-.26,-.129,.033)*panel(u,0.,.373,.046)*front*4.8;
       float rimline=panel(v,.018,.084,.013)*panel(u,.086,.57,.026)*front*4.42;
       float eyebrow=panel(v,.33,.48,.046)*panel(u,0.,.14,.06)*front*2.08;
       float rail=panel(v,.125,.203,.011)*back*3.29;
       float fill=panel(u,.102,.177,.018)*panel(v,-.18,.27,.09)*front*3.37;
       float edge=panel(u,.61,.684,.024)*panel(v,.66,.94,.033)*2.33;
       float stripLight=panel(v,.278,.35,.027)*back*1.62*panel(u,.06,.69,.045);
       vec3 hue=vec3(.989,.989,1.)*(crown+wall+soft*(front*1.7+back*1.82));
       gl_FragColor=vec4(vec3(base+strip+lower+nose+rear+rail+fill+edge+stripLight+key+halo+rimline+eyebrow+sill)+hue,1.);
     }`
 }));
 rig.add(source);
 const shadowOn=renderer.shadowMap.needsUpdate;
 renderer.shadowMap.needsUpdate=false;
 camera360.update(renderer,rig);
 const diffuse=new T.PMREMGenerator(renderer),environment=diffuse.fromCubemap(lampBox.texture);
 diffuse.dispose();lampBox.dispose();source.geometry.dispose();source.material.dispose();
 renderer.shadowMap.needsUpdate=shadowOn;
 room.environment=environment.texture;room.environmentIntensity=.812;
 room.add(new T.HemisphereLight(0xfffcfa,0xaba9a7,.356));
 // The forward bank grazes the slicks. Its low angle brings out the
 // mould seam and the slightly different finish on the shoulders.
 const low=new T.DirectionalLight(0xfafcff,.95);
 low.position.set(.05,2.604,-5.47);low.target.position.set(0,.34,-.54);
 set.add(low,low.target);
 const area=[];
 for(const [x,y,z,s] of [[-3.8,5,-2.72,1.05],[3.51,4.69,-2.32,1.01],[.351,3.9,3.87,.875]]){
   const lamp=new T.DirectionalLight(0xfffefb,s);
   lamp.position.set(x,y,z);lamp.target.position.set(0,.2,-.36);set.add(lamp,lamp.target);
   if(z<0){
     lamp.castShadow=true;
     lamp.shadow.mapSize.set(2048,2048);
     Object.assign(lamp.shadow.camera,{near:.3,far:12.5,left:-3.3,right:3.3,top:2.8,bottom:-2.8});
     lamp.shadow.camera.updateProjectionMatrix();
     lamp.shadow.bias=-.000034;lamp.shadow.normalBias=.00079;
     area.push([lamp,x,y,z])
   }
 }
 const screen=new T.OrthographicCamera(-1,1,1,-1,0,1);
 function pass(shader,uniforms){
    return new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
      depthWrite:false,depthTest:false,uniforms,
      vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader:'varying vec2 st;\n'+shader
    }))
 }
 // A height map of the underside yields variable-width contact shadows.
 // It is evaluated once, while the inspected car is stationary on the grid.
 const shade=new T.WebGLRenderTarget(640,1280,{depthBuffer:false});
 function contacts(){
    const under=new T.OrthographicCamera(-1.85,1.85,3.7,-3.7,.01,2.01);
    under.position.set(0,-.43,-.36);under.up.set(0,0,1);under.lookAt(0,0,-.36);
    const depth=new T.WebGLRenderTarget(768,1536);
    depth.depthTexture=new T.DepthTexture(768,1536,T.UnsignedIntType);
    const blocker=new T.MeshBasicMaterial({side:T.DoubleSide});
    const model=car.root;
    const stage=new T.Scene();stage.overrideMaterial=blocker;stage.add(model);
    const stamp=pass(`
       uniform sampler2D heights;
       float visibility(vec2 uv,float radius){
          float y=texture2D(heights,uv).x*2.-.42;
          return (1.-smoothstep(radius*.04,radius*3.85,y))*(1.-smoothstep(.98,1.27,y));
       }
       void main(){
          vec3 shade=vec3(0.);
          vec2 ray=vec2(1.,0.);
          const mat2 spin=mat2(-.7373688,.6754903,-.6754903,-.7373688);
          for(int i=0;i<56;i++){
             float t=(float(i)+.5)/56.;
             vec2 disk=ray*sqrt(t)*vec2(1./3.7,1./7.4);
             shade.x+=visibility(st+disk*.038,.038);
             shade.y+=visibility(st+disk*.121,.121);
             shade.z+=visibility(st+disk*.337,.337);
             ray=spin*ray;
          }
          gl_FragColor=vec4(shade/56.,1.);
       }`,{heights:{value:depth.depthTexture}});
    const pos=model.position.clone(),rot=model.quaternion.clone();
    try{
      model.position.set(0,0,0);model.quaternion.identity();
      renderer.setRenderTarget(depth);renderer.clear();renderer.render(stage,under);
      renderer.setRenderTarget(shade);renderer.render(stamp,screen)
    }finally{
      model.position.copy(pos);model.quaternion.copy(rot);room.add(model);
      renderer.setRenderTarget(null);depth.dispose();blocker.dispose();stamp.geometry.dispose();stamp.material.dispose()
    }
 }
 const floor=new T.Mesh(new T.PlaneGeometry(120,120),new T.ShaderMaterial({
   uniforms:{contact:{value:shade.texture}},
   vertexShader:`
     varying vec2 xz;varying vec3 gaze;
     void main(){
        xz=vec2(position.x,-position.y);
        vec4 world=modelMatrix*vec4(position,1.);
        gaze=(vec4(cameraPosition-world.xyz,0.)*modelMatrix).xyz;
        gl_Position=projectionMatrix*viewMatrix*world;
     }`,
   fragmentShader:`
      varying vec2 xz;varying vec3 gaze;uniform sampler2D contact;
      void main(){
         vec2 uv=(xz+vec2(0.,.36))/vec2(3.7,7.4)+.5;
         vec3 density=texture2D(contact,uv).rgb*.4;
         for(int i=0;i<8;i++){
            float angle=float(i)*.785398163;
            density+=.075*texture2D(contact,uv+vec2(cos(angle),.5*sin(angle))*.0039).rgb;
         }
         float projected=dot(density,vec3(.191,.676,.388));
         float lift=min(projected,.976);
         float grey=.015+.055*exp(-dot(xz,xz)*.083);
         float vignette=smoothstep(2.5,7.8,length(xz));
         float highlight=.022*exp(-.6*pow(abs(xz.x-2.1),2.));
         vec3 diffuse=mix(mix(vec3(.729,.805,.907),vec3(1.,.767,.725),smoothstep(-2.,3.,xz.y))*(grey+highlight)*pow(1.-lift,2.16)+.001,vec3(.0041,.0046,.0075),vignette);
         // The low, warm strip on the rear wall reflects at grazing
         // angles. Approximate its visibility from the near and far
         // occluder fields. The contact patch itself stays opaque.
         vec3 eye=normalize(gaze);
         float bank=exp(-pow(abs(eye.x/.039),2.)-pow(abs((eye.z-.303)/.229),2.));
         float edge=smoothstep(.126,.754,density.x)*(1.-smoothstep(.657,.843,density.z));
         float reflected=.113*edge*bank*smoothstep(.53,.834,eye.y);
         gl_FragColor=vec4(diffuse+vec3(1.,.921,.836)*reflected,1.);
      }`
 }));
 floor.rotation.x=-Math.PI/2;floor.position.y=-.0015;set.add(floor);
 // Resolve between the individual subpixel positions in linear light.
 // Jitter is confined to this lens. A drag or DRS movement starts a new
 // exposure immediately, so the blend cannot leave a trail on the track.
 const film=new T.WebGLRenderTarget(1,1,{type:hdr,samples:Math.min(renderer.capabilities.maxSamples,2)});
 film.depthTexture=new T.DepthTexture(1,1,T.UnsignedIntType);
 const plate=new T.WebGLRenderTarget(1,1,{type:hdr,depthBuffer:false});
 const develop=pass(`
    uniform sampler2D exposure;
    uniform sampler2D rangeTex;
    uniform vec4 optics;
    uniform vec2 pixel;
    uniform float weight,sequence;
    vec3 positionAt(vec2 uv){
       float z=optics.z/(texture2D(rangeTex,uv).x*2.-1.+optics.w);
       return vec3((uv*2.-1.)*optics.xy*z,-z);
    }
    // Only the very shortest occlusion distances are estimated here.
    // Wider shadows already come from the mesh and the softbox maps.
    float jointOcclusion(){
       vec3 p=positionAt(st);
       vec2 border=min(st,1.-st)/pixel;
       if(p.z < -12.||min(border.x,border.y)<1.5)return 1.;
       vec3 right=positionAt(st+vec2(pixel.x,0.))-p;
       vec3 left=p-positionAt(st-vec2(pixel.x,0.));
       vec3 up=positionAt(st+vec2(0.,pixel.y))-p;
       vec3 down=p-positionAt(st-vec2(0.,pixel.y));
       vec3 dx=abs(right.z)<abs(left.z)?right:left;
       vec3 dy=abs(up.z)<abs(down.z)?up:down;
       vec3 n=cross(dx,dy);
       n*=inversesqrt(max(1.e-22,dot(n,n)));
       float stepWidth=max(.00001,-p.z*optics.x*2.*pixel.x);
       float radius=clamp(.049/stepWidth,4.,68.);
       float phase=sequence*2.39996323+6.2831853*fract(dot(floor(gl_FragCoord.xy),vec2(.6875,.5625)));
       vec2 ray=vec2(cos(phase),sin(phase));
       const mat2 turn=mat2(-.7373688,.6754903,-.6754903,-.7373688);
       float dark=0.;
       for(int i=0;i<14;i++){
          float r=(float(i)+.68)/14.;
          vec2 uv=st+floor(ray*(2.35+r*r*radius)+.5)*pixel;
          if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))){ray=turn*ray;continue;}
          vec3 dp=positionAt(uv)-p;
          float lengthD=max(.00001,length(dp));
          float side=dot(n,dp)/lengthD;
          float nearby=1.-smoothstep(.014,.071,lengthD);
          dark+=max(0.,side-.096)*nearby;
          ray=turn*ray;
       }
       return mix(1.,max(.30,exp(-dark*.235)),smoothstep(1.,4.,min(border.x,border.y)));
    }
    void main(){
      vec3 colour=texture2D(exposure,st).rgb;
      gl_FragColor=vec4(colour*jointOcclusion(),weight);
    }
 `,{exposure:{value:film.texture},weight:{value:1},sequence:{value:0},
    rangeTex:{value:film.depthTexture},optics:{value:new T.Vector4()},pixel:{value:new T.Vector2()}});
 Object.assign(develop.material,{
   transparent:true,blending:T.CustomBlending,blendEquation:T.AddEquation,
   blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor
 });
 const positions=[[0,0],[.31,-.07],[-.31,.07],[.088,.365],[-.088,-.365],
    [.39,.28],[-.39,-.28],[.282,-.377],[-.282,.377],[.16,.14],[-.16,-.14],
    [.118,-.205],[-.118,.205]];
 let previous=null,exposures=0;
 function accumulate(){
    const w=canvas.width,h=canvas.height;
    const key=[w,h,...camera.matrixWorld.elements,camera.fov,state.drs,state.steer,
               state.heave,state.pitch,state.roll];
    if(snap||!previous||key.some((n,i)=>Math.abs(n-previous[i])>1e-6)){
       exposures=0;previous=key;
    }
    if(exposures>=positions.length)return;
    film.setSize(w,h);plate.setSize(w,h);
    const [dx,dy]=positions[exposures];
    const p=camera.projectionMatrix.elements,a=p[8],b=p[9],clear=renderer.autoClear;
    try{
       p[8]=a+dx*2/w;p[9]=b+dy*2/h;
       camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
       // Integrate the penumbra of two softboxes with the same
       // subpixel pattern that resolves lettering and the fabric.
       for(const [lamp,x,y,z] of area){
          lamp.position.set(x+dx*2.16,y+dy*.82,z+dy*Math.sign(x)*2.37);
       }
       renderer.shadowMap.needsUpdate=true;
       renderer.setRenderTarget(film);renderer.render(room,camera);
       const u=develop.material.uniforms;
       u.weight.value=1/(exposures+1);u.sequence.value=exposures;
       u.optics.value.set(1/p[0],1/p[5],p[14],p[10]);u.pixel.value.set(1/w,1/h);
       renderer.setRenderTarget(plate);renderer.autoClear=exposures===0;
       renderer.render(develop,screen);
       exposures++;
    }finally{
       p[8]=a;p[9]=b;camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
       renderer.autoClear=clear;
    }
 }
 const finish=pass(`
   uniform sampler2D imageIn;
   void main(){
     vec3 c=texture2D(imageIn,st).rgb;
     float peak=max(c.r,max(c.g,c.b));
     if(peak>.959){
       float shoulder=.959+.041*(1.-exp(-24.39*(peak-.959)));
       c=mix(c*shoulder/peak,vec3(shoulder),.076*(1.-exp(-.49*(peak-.959))));
     }
     gl_FragColor=vec4(c,1.);
     #include <colorspace_fragment>
   }`,{imageIn:{value:plate.texture}});
 let prepared=false;
 return function drawLaunch(){
   const root=car.root,owner=root.parent,trackAO=root.getObjectByName('Ground contact');
   const oldShadow=renderer.shadowMap.needsUpdate,oldMap=renderer.getRenderTarget();
   const wasVisible=trackAO?.visible;
   try{
     if(trackAO)trackAO.visible=false;

     renderer.shadowMap.needsUpdate=false;
     set.position.copy(root.position);set.quaternion.copy(root.quaternion);
     room.add(root);car.mirrors?.(false,false);
     if(!prepared){contacts();prepared=true}
     accumulate();
     renderer.setRenderTarget(null);renderer.render(finish,screen)
   }finally{
     renderer.setRenderTarget(oldMap);

     if(trackAO)trackAO.visible=wasVisible;
     owner.add(root);renderer.shadowMap.needsUpdate=oldShadow
   }
 }
}

