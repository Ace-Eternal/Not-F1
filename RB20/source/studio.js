// RB20 launch photographs: white cyc, diffusers on the sides of the nose,
// black flags over the shoulder and a long strip across the leading radii.
// This uses the actual full-detail garage mesh including the working wing,
// UVs, ambient visibility and wheel materials. It contains no car photos.
function makeRB20Studio(){
 const T=THREE,room=new T.Scene(),set=new T.Group();
 room.add(set);room.background=new T.Color(.958,.958,.958);
 const lampBox=new T.WebGLCubeRenderTarget(256,{type:hdr,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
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
       float strip=side*panel(v,.24,.56,.041)*3.5;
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
       vec3 hue=vec3(.989,.989,1.)*(crown+wall+soft*(front*1.7+back*2.56));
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
 room.environment=environment.texture;room.environmentIntensity=.69;
 room.add(new T.HemisphereLight(0xfffcfa,0xaba9a7,.356));
 // The forward bank grazes the slicks. Its low angle brings out the
 // mould seam and the slightly different finish on the shoulders.
 const low=new T.DirectionalLight(0xfafcff,.95);
 low.position.set(.05,2.604,-5.47);low.target.position.set(0,.34,-.54);
 set.add(low,low.target);
 const area=[];
 for(const [x,y,z,s] of [[-3.8,5,-2.72,1.33],[3.51,4.69,-2.32,1.01],[.351,3.9,3.87,.875]]){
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
 // The deformed contact tube retains the same wheel axes, patch and
 // mould relief as on the grid. Only change the material response on
 // this set. Black flags cut the low fill, with one broad return strip
 // across the curved shoulder of the dry slick.
 const rubber=[],studioRubber=new Map();
 car.root.traverse(mesh=>{
   const mat=mesh.material;
   if(!mesh.unloadedRubber||!mat?.name.includes('Slick'))return;
   if(!studioRubber.has(mat)){
     const belt=mat.clone();
     belt.customProgramCacheKey=()=>'RB20 studio slick';
     belt.onBeforeCompile=(shader,current)=>{
       mat.onBeforeCompile(shader,current);
       shader.fragmentShader=shader.fragmentShader.replace('#include <aomap_fragment>',`
          #include <aomap_fragment>
          vec3 sight=normalize(vViewPosition);
          vec3 surface=normalize(mix(restNormal,normal,.238));
          vec3 ray=normalize((vec4(reflect(-sight,surface),0.)*viewMatrix).xyz);
          float shoulder=abs(vMapUv.y-.5);
          // Centre parting line, in phase with the mould relief in Slick_N.
          float turn=vMapUv.x*6.283185307;
          float joint=vMapUv.y-.481-.00113*sin(3.*turn+.481*31.)-.00081*cos(19.*turn+.1);
          float width=max(.00106,fwidth(joint));
          float seam=exp(-pow(abs(joint)/(width*.72),2.))*min(1.,.0077/width);
          float finish=clamp(.885+(.48-roughnessFactor)*2.07,.345,1.32);
          float across=1.-smoothstep(.308,.475,shoulder);
          float height=exp(-pow(abs(ray.y-.579)/.227,2.))*smoothstep(.03,.615,abs(ray.z));
          float falloff=.44+.56*across;
          float strip=height*finish*falloff*(.085+.03*across);
          reflectedLight.directDiffuse*=.24;
          reflectedLight.indirectDiffuse*=.238;
          reflectedLight.directSpecular*=.116;
          reflectedLight.indirectSpecular*=.028;
          reflectedLight.indirectSpecular+=strip*vec3(1.,.982,.961);
          reflectedLight.indirectSpecular*=1.-seam*.716;
          reflectedLight.directDiffuse*=1.-seam*.52;
       `);
     };
     studioRubber.set(mat,belt);
   }
   rubber.push([mesh,mat,studioRubber.get(mat)]);
 });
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
         float grey=.994-.042*exp(-dot(xz,xz)*.086);
         vec3 diffuse=vec3(grey*pow(1.-lift,1.883)+.006);
         // The low, warm strip on the rear wall reflects at grazing
         // angles. Approximate its visibility from the near and far
         // occluder fields. The contact patch itself stays opaque.
         vec3 eye=normalize(gaze);
         float bank=exp(-pow(abs(eye.x/.039),2.)-pow(abs((eye.z-.303)/.229),2.));
         float edge=smoothstep(.126,.754,density.x)*(1.-smoothstep(.657,.843,density.z));
         float reflected=.412*edge*bank*smoothstep(.53,.834,eye.y);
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
     for(const [mesh,,mat] of rubber)mesh.material=mat;
     renderer.shadowMap.needsUpdate=false;
     set.position.copy(root.position);set.quaternion.copy(root.quaternion);
     room.add(root);car.mirrors(false,false);
     if(!prepared){contacts();prepared=true}
     accumulate();
     renderer.setRenderTarget(null);renderer.render(finish,screen)
   }finally{
     renderer.setRenderTarget(oldMap);
     for(const [mesh,mat] of rubber)mesh.material=mat;
     if(trackAO)trackAO.visible=wasVisible;
     owner.add(root);renderer.shadowMap.needsUpdate=oldShadow
   }
 }
}

// A two-layer carbon laminate. The fabric has a normal and a roughness field,
// the clear resin has a smoother specular lobe. Both use the actual view and
// the current scene's radiance (seven circuit probes or the studio softboxes).
function rb20Coating(shader,kind,studio){
  shader.uniforms.rbStudio=studio;
  const woven=kind==='FrontWing'||kind==='Carbon'||kind==='Markings';
  const blue=kind==='Nose'||kind.startsWith('Body_');
  const shell=kind==='Carbon',wing=kind==='FrontWing';
  shader.fragmentShader='uniform float rbStudio;\n'+shader.fragmentShader.replace('#include <aomap_fragment>',`
    #include <aomap_fragment>
    // The softboxes are already present in the HDR environment.
    reflectedLight.directSpecular*=mix(1.,.092,rbStudio);
    #ifdef USE_CLEARCOAT
      clearcoatSpecularDirect*=mix(1.,.028,rbStudio);
    #endif
    ${blue?`
       float enamel=1.-smoothstep(.018,.18,max(diffuseColor.r,diffuseColor.g));
       reflectedLight.indirectSpecular*=mix(1.,mix(.83,.325,enamel),rbStudio);
       #ifdef USE_CLEARCOAT
         clearcoatSpecularIndirect*=mix(1.,.97,rbStudio);
         #ifdef ENVMAP_TYPE_CUBE_UV
           float yellow=smoothstep(.44,.85,diffuseColor.r)*smoothstep(.19,.51,diffuseColor.g)*(1.-smoothstep(.04,.26,diffuseColor.b));
           vec3 viewDirection=normalize(vViewPosition);
           float cosTheta=clamp(dot(viewDirection,clearcoatNormal),0.,1.);
           float lacquer=(.024+.287*pow(1.-cosTheta,2.54))*yellow;
           vec3 ribbon=getIBLRadiance(viewDirection,clearcoatNormal,.153);
           clearcoatSpecularIndirect+=ribbon*lacquer*mix(1.62,2.67,rbStudio);
           float falloff=(.903+.194*cosTheta)*yellow*rbStudio;
           reflectedLight.directDiffuse*=1.+falloff-yellow*rbStudio;
           // The clear film is continuous across the side of the nose.
           // Keep the diffuse layer warm while the reflected stripe retains
           // the colour of the sky or the white photographic lamps.
           vec3 warm=mix(vec3(1.),vec3(1.,1.056,.945),yellow);
           reflectedLight.indirectSpecular*=warm;
           clearcoatSpecularIndirect*=warm;
           if(rbStudio>.5){
             // Long strip boxes on the return of the upper nose. Evaluate
             // the reflected ray so the glint follows the rounded shoulders.
             vec3 ray=normalize((vec4(reflect(-viewDirection,clearcoatNormal),0.)*viewMatrix).xyz);
             float side=exp(-pow(abs((abs(ray.x)-.641)/.16),2.));
             ${kind==='Nose'?`
             vec3 navy=mix(vec3(1.),vec3(.59,.693,.84),enamel);
             reflectedLight.indirectSpecular*=navy*mix(1.,.313,enamel);
             reflectedLight.directDiffuse*=mix(1.,.599,enamel);
             reflectedLight.directSpecular*=mix(1.,.36,enamel);
             reflectedLight.indirectDiffuse*=mix(1.,.584,enamel);
             clearcoatSpecularIndirect*=mix(1.,.036,enamel);
             `:''}
             float ribbonMask=side*mix(.62,1.,smoothstep(.005,.37,abs(ray.z)));
             float pigment=yellow*mix(.88,1.,cavity);
             reflectedLight.directDiffuse*=vec3(1.,1.+.336*pigment,1.+.42*pigment);
             reflectedLight.indirectSpecular+=ribbonMask*(.418*pigment+.031*enamel)*vec3(.96,.985,1.);
           }
         #endif
       #endif
    `:''}
    ${kind==='Palette'?`
       if(rbStudio>.5){
          // Small lacquered slot bridges and hardware share one palette.
          // Their index of refraction and roughness separate them from
          // the unpolished dark trim in the same draw call.
          vec3 eq=normalize(vViewPosition);
          vec3 lightRay=(vec4(reflect(-eq,normal),0.)*viewMatrix).xyz;
          float lacquered=smoothstep(.312,.487,metalnessFactor)*(1.-smoothstep(.271,.412,roughnessFactor));
          float gloss=exp(-pow(abs((abs(lightRay.x)-.667)/.164),2.))*smoothstep(.09,.54,abs(lightRay.z));
          reflectedLight.directDiffuse*=1.-.531*lacquered;
          reflectedLight.indirectSpecular*=1.-.632*lacquered;
          reflectedLight.indirectSpecular+=vec3(.106*gloss*lacquered*cavity);
       }
    `:''}
    ${woven?`
    #if defined(USE_CLEARCOAT) && defined(ENVMAP_TYPE_CUBE_UV)
       float fabric=1.-smoothstep(.067,.37,max(max(diffuseColor.r,diffuseColor.g),diffuseColor.b));
       vec3 eyeVector=normalize(vViewPosition);
       vec3 nc=normalize(mix(clearcoatNormal,normal,.168));
       float mu=clamp(dot(eyeVector,nc),0.,1.);
       float grazing=pow(1.-mu,4.);
       vec3 resin=getIBLRadiance(eyeVector,nc,.078);
       float lum=dot(resin,vec3(.2126,.7152,.0722));
       float bundle=smoothstep(.198,.369,roughnessFactor);
       vec3 satin=reflectedLight.indirectSpecular;
       float light=dot(satin,vec3(.2126,.7152,.0722));
       satin=mix(satin,vec3(light),.61*fabric);
       float veil=mix(.193,.389,1.-bundle);
       float body=${wing?'1.':shell?'.68':'.49'};
       vec3 thread=vec3(veil)*mix(1.21,.76,rbStudio);
       reflectedLight.indirectSpecular=mix(satin*.67,satin*thread,fabric);
       vec3 polish=mix(resin,vec3(lum),.58);
       float directed=mix(.012,.071,fabric)+(.103+.22*body)*grazing;
       // Red ink has less diffuse scatter than the transparent resin.
       float pigment=smoothstep(.39,.75,diffuseColor.r)*(1.-smoothstep(.02,.24,diffuseColor.g));
       vec3 dye=mix(vec3(1.),mix(vec3(1.,.58,.397),vec3(1.,.39,.336),rbStudio),pigment);
       reflectedLight.directSpecular*=dye;
       reflectedLight.indirectSpecular*=dye;
       float pore=smoothstep(.124,.924,cavity);
       float mask=mix(.73,1.,pore)*mix(1.,mix(.34,1.,pore),rbStudio);
       directed*=mix(1.,.45+.55*body,rbStudio)*mask;
       reflectedLight.indirectSpecular+=polish*dye*directed*mix(.45,1.,1.-bundle)*mix(1.16,.653,rbStudio);
       clearcoatSpecularIndirect*=mix(.46,.73,fabric)*mask*dye;
       // Light from a large emitter cannot reach deep into a slot.
       // The per-vertex hemispherical visibility comes from the full
       // assembly including links, the upright and the wing brackets.
       float occluded=mix(1.,smoothstep(.11,.968,cavity),.65*rbStudio);
       reflectedLight.indirectDiffuse*=occluded;
       reflectedLight.indirectSpecular*=occluded;
       clearcoatSpecularIndirect*=occluded;
       reflectedLight.indirectSpecular*=mix(1.,mix(.81,1.,pore),rbStudio);
       // Alternating raised and recessed tows. The film printed on top
       // suppresses this response at the sponsor edges.
       reflectedLight.directDiffuse*=mix(1.,1.32-.73*bundle,fabric);
       reflectedLight.indirectDiffuse*=mix(1.,1.28-.55*bundle,fabric);
       if(rbStudio>.5){
         // Resolve the narrow strip lights analytically. A convolution of
         // the small environment map alone loses the highlight at the
         // 1 mm leading edge. Clear varnish and printed film have different
         // roughness. Use the unperturbed top-coat normal for the ray.
         vec3 ray=normalize((vec4(reflect(-eyeVector,clearcoatNormal),0.)*viewMatrix).xyz);
         float width=abs(ray.x);
         float lit=smoothstep(.12,.51,ray.z);
         float high=exp(-pow(abs((ray.y-.654)/.078),2.));
         float side=exp(-pow(abs((width-.178)/.116),2.));
         vec2 spread=vec2((ray.y-.48)/.083,width/.197);
         float lower=exp(-dot(spread,spread));
         float strip=exp(-pow(abs((ray.y-.318)/.091),2.));
         float soft=(high*side*.179+lower*.096+strip*.054)*lit*${wing?'1.':shell?'.31':'.52'};
         float radius=exp(-pow(abs((ray.y-.891)/.097),2.))*smoothstep(.06,.385,ray.z);
         float returnLight=.244*smoothstep(.171,.397,-ray.z)+.812*smoothstep(.548,.707,-ray.z);
         float top=returnLight*(1.-smoothstep(.147,.43,width))*smoothstep(.31,.67,ray.y);
         float rim=exp(-pow(abs((ray.y+.024)/.118),2.))*smoothstep(.36,.78,-ray.z);
         float end=exp(-pow(abs((ray.y-.812)/.086),2.))*smoothstep(.16,.52,width)*smoothstep(.20,.51,-ray.z);
         float attenuation=.513-.08*smoothstep(.56,.96,mu);
         vec3 layer=mix(vec3(1.),vec3(attenuation),fabric)*mix(vec3(1.),vec3(.974,.712,.681),pigment);
         reflectedLight.directDiffuse*=layer;
         reflectedLight.indirectDiffuse*=layer;
         reflectedLight.indirectSpecular*=mix(1.,.539,fabric);
         clearcoatSpecularIndirect*=mix(1.,.61,fabric);
         float strands=mix(1.,mix(1.45,.405,bundle),.246+.691*top);
         float intensity=(soft+top*.238+rim*.272+end*.130)*strands;
         ${wing?`
           // Small polished radii take the return from the back wall.
           float edgeRoll=smoothstep(.45,.79,abs(ray.z))*smoothstep(.16,.43,ray.y);
           float foot=exp(-pow(abs(ray.y-.122)/.122,2.))*smoothstep(.71,.98,-ray.z);
           reflectedLight.indirectSpecular*=mix(1.,.697,fabric);
           clearcoatSpecularIndirect*=mix(1.,.737,fabric);
           intensity+=fabric*foot*.115;
           vec3 inkTint=mix(vec3(1.),vec3(.976,.153,.119),pigment);
           reflectedLight.directDiffuse*=inkTint;
           reflectedLight.indirectDiffuse*=inkTint;
           reflectedLight.indirectSpecular*=inkTint;
           clearcoatSpecularIndirect*=inkTint;
           // The neutral return is brightest at the turn of the surface.
           intensity+=edgeRoll*soft*.32;
           // The dark flags on either side of the rear bank eat the
           // reflection from upward facing fabric at the crest.
           float flag=smoothstep(.50,.86,ray.z)*smoothstep(.033,.223,abs(ray.x));
           intensity*=1.-fabric*flag*.822;
           reflectedLight.indirectSpecular*=1.-fabric*flag*.54;
           clearcoatSpecularIndirect*=1.-fabric*flag*.53;
         `:''}
         ${shell?`
           // The matte floor absorbs the broad strip reflection. Preserve
           // the narrow edge of the return lip and its longitudinal weave.
           vec3 sheetNormal=normalize((vec4(clearcoatNormal,0.)*viewMatrix).xyz);
           float deckArea=smoothstep(.852,.973,abs(sheetNormal.y));
           float matte=1.-deckArea*.642;
           reflectedLight.indirectSpecular*=matte;
           clearcoatSpecularIndirect*=matte;
           reflectedLight.directDiffuse*=1.-deckArea*.244;
           intensity*=mix(.84,.251,deckArea)+.189*top;
         `:''}
         vec3 glint=mix(vec3(1.),vec3(1.,.189,.135),pigment);
         reflectedLight.indirectSpecular+=occluded*mask*(
           intensity*mix(.081,1.,fabric)*glint+vec3(radius*(.035+.128*pigment)));
       }
    #endif
    `:''}
  `);
}
