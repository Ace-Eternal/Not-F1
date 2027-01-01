// Render in linear light, then take a small highlight pyramid and apply one display transform.
function makeFilm(){
 const droplets=makeVisorSpray();
 const depth=new THREE.DepthTexture(8,8,THREE.UnsignedIntType);
 const image=new THREE.WebGLRenderTarget(8,8,{type:hdr,samples:0,depthTexture:depth});
 const highlights=new THREE.WebGLRenderTarget(8,8,{type:hdr,depthBuffer:false,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
 const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),lens=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
 const vertexShader='varying vec2 tc;void main(){tc=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const uniforms={panning:{value:0},viewToCar:{value:new THREE.Matrix4()},splatter:{value:droplets.texture},dropletsPresent:{value:0},nearClip:{value:.085},velocity:{value:vec()},lensScale:{value:new THREE.Vector2()},ride:{value:new THREE.Vector4()},visor:{value:grainAtlas},src:{value:image.texture},glints:{value:highlights.texture},zBuffer:{value:depth},texel:{value:new THREE.Vector2()},solarCoord:{value:vec()}};
 // Keep the output, HUD and lens at the selected resolution. Only the
 // scene viewport can shrink, inside the existing HDR / MSAA allocation.
 // Clamp all taps (including motion blur) to the last active pixel centre.
 const extent=uniforms.sceneExtent={value:new THREE.Vector2(1,1)};
 const sceneUV=`
   uniform vec2 texel,sceneExtent;
   vec2 sceneUV(vec2 uv){return min(uv,vec2(1.)-.5*texel)*sceneExtent;}`;
 const source=`${sceneUV}
   uniform sampler2D src;
   vec3 readScene(vec2 uv){return texture2D(src,sceneUV(uv)).rgb;}`;
 const occlusion=makeProximityPass(uniforms,vertexShader,sceneUV);
 const bright=new THREE.ShaderMaterial({depthWrite:false,depthTest:false,vertexShader,uniforms,fragmentShader:`
  varying vec2 tc;
  ${source}
  void main(){
    vec2 d=texel*1.3; vec3 s=readScene(tc-d)+readScene(tc+d)+readScene(tc+vec2(d.x,-d.y))+readScene(tc+vec2(-d.x,d.y));
    gl_FragColor=vec4(min(vec3(9.),max(vec3(0.),s*.25-.84)),1.);
  }`});
 // All pixels see the same solar disk. Test its occlusion at the quad's
 // four vertices instead of repeating the same depth reads per fragment.
 const lensVertex=`
   varying vec2 tc;
   varying float visibleSun;
   uniform vec3 solarCoord;
   uniform vec2 lensScale;
   uniform float nearClip;
   uniform sampler2D zBuffer;
   ${sceneUV}
   float uncovered(vec2 offset){
     float k=nearClip/4600.;
     float z=textureLod(zBuffer,sceneUV(solarCoord.xy+offset),0.).x;
     return smoothstep(590.,1430.,nearClip/max(k,1.-z*(1.-k)));
   }
   void main(){
     tc=uv;gl_Position=vec4(position.xy,0.,1.);
     vec2 edge=abs(solarCoord.xy-.5);
     float visible=1.-smoothstep(.5,.59,max(edge.x,edge.y));
     visibleSun=0.;
     if(solarCoord.z>.24&&visible>0.){
       vec2 d=vec2(.0041)/lensScale;
       visibleSun=.25*visible*(uncovered(d)+uncovered(-d)+
         uncovered(vec2(-d.x,d.y))+uncovered(vec2(d.x,-d.y)));
     }
   }`;
 const develop=new THREE.ShaderMaterial({depthWrite:false,depthTest:false,vertexShader:lensVertex,uniforms,fragmentShader:`
  varying vec2 tc;
  varying float visibleSun;
  ${source}
  uniform vec3 solarCoord,velocity;
  uniform float nearClip;
  uniform vec2 lensScale;
  uniform vec4 ride;
  uniform float panning;
  uniform mat4 viewToCar;
  uniform sampler2D visor,splatter;
  uniform float dropletsPresent;
  uniform sampler2D glints,zBuffer;
  ${contactGLSL}
  float luma(vec3 a){return dot(a,vec3(.22,.69,.09));}
  vec3 filterEdges(vec3 center){
    vec2 d=texel*.84;
    vec3 a=readScene(tc+vec2(d.x,d.y)),b=readScene(tc+vec2(-d.x,d.y));
    vec3 c=readScene(tc+vec2(d.x,-d.y)),e=readScene(tc-d);
    vec4 grey=sqrt(max(vec4(.0001),vec4(luma(a),luma(b),luma(c),luma(e))));
    float contrast=max(max(grey.x,grey.y),max(grey.z,grey.w))-min(min(grey.x,grey.y),min(grey.z,grey.w));
    // Compensate for linear reconstruction without bright ringing on silhouettes.
    vec3 detail=clamp(center-(a+b+c+e)*.25,-center*.32,center*.32);
    center+=detail*((1.-sceneExtent.x)*1.4);
    // A flat region has zero edge weight. Skip both directional HDR taps
    // there, preserving the same reconstruction and silhouette response.
    if(contrast<=.10)return center;
    vec2 gradient=vec2(dot(grey,vec4(1.,1.,-1.,-1.)),dot(grey,vec4(-1.,1.,-1.,1.)));
    vec2 edge=gradient/(length(gradient)+.025)*texel*.68;
    vec3 along=(textureLod(src,sceneUV(tc+edge),0.).rgb+textureLod(src,sceneUV(tc-edge),0.).rgb)*.5;
    return mix(center,along,smoothstep(.10,.39,contrast)*.67);
  }
  float viewDist(vec2 uv){float k=nearClip/4600.;return nearClip/max(k,1.-texture2D(zBuffer,sceneUV(uv)).x*(1.-k));}
  // Trucking exposure in the forest gallery. Reconstruct the car-space
  // location at each sample. Exclude the body and the tyre contact patches.
  bool inVehicle(vec2 uv,float depth){
    vec3 p=(viewToCar*vec4((uv-.5)*lensScale*depth,-depth,1.)).xyz;
    float bottom=abs(p.x)>.68&&min(abs(p.z+1.55),abs(p.z-1.49))<.27?-.017:.026;
    return p.y>bottom&&p.y<1.14&&abs(p.x)<1.07&&p.z<2.15&&p.z> -2.64;
  }
  float crease(vec2 uv,float centre){
    float gap=(centre-viewDist(uv))/max(centre,.001);
    return smoothstep(.005,.053,gap)*(1.-smoothstep(.064,.36,gap));
  }
  void main(){
   vec3 c=filterEdges(readScene(tc));
   float z=viewDist(tc),ao=0.;
   if(contactEnabled>.5 && z<102.)c*=contactShadow(z);
   else if(z<95.){
     vec2 r=texel*vec2(4.,3.);ao=crease(tc+r,z)+crease(tc-r,z)+crease(tc+vec2(r.x,-r.y),z)+crease(tc+vec2(-r.x,r.y),z);
     c*=1.-.039*ao;
   }
   // Camera-space translation and yaw integrated over a short exposure.
   // Depth rejects the wheel, hands, halo, dash and the chase car itself.
   if(ride.w>0. && z>ride.x && z<143.){
     vec2 ray=(tc-.5)*lensScale;
     vec2 flow=(-velocity.xy-ray*velocity.z)/max(z,.001);
     flow.x-=ride.z*(1.+ray.x*ray.x);flow.y-=ride.z*ray.x*ray.y;
     vec2 motion=flow/lensScale*ride.w;
     float peripheral=smoothstep(.092,.59,length((tc-.5)*vec2(1.,.735)));
     motion*=peripheral*smoothstep(ride.x,ride.x+2.,z);
     motion/=max(1.,length(motion/texel)/15.5);
     if(dot(motion/texel,motion/texel)>.45){
       vec3 accum=c;float weights=1.;
       for(int j=-3;j<=3;j++){
         if(j==0)continue;
         vec2 uv=tc+motion*(float(j)*.164);
         float z2=viewDist(uv);
         float valid=smoothstep(.547,.922,z2/z);
         float weight=valid*(.89-.138*abs(float(j)));
         accum+=readScene(uv)*weight;
         weights+=weight;
       }
       c=accum/weights;
     }
   }
   if(panning>.5){
     bool car=inVehicle(tc,z);
     if(!car){
       vec3 velocity=(transpose(mat3(viewToCar))*vec3(0.,0.,1.));
       vec2 ray=(tc-.5)*lensScale;
       vec2 drift=(velocity.xy+velocity.z*ray)/max(z,3.)/lensScale;
       vec2 trace=drift*.34;
       // The exposure shortens near the lens to avoid clipping the road.
       trace/=max(1.,length(trace)/.052);
       vec3 total=c;float weight=1.;
       float jitter=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
       for(int i=-10;i<=10;i++){
         if(i==0)continue;
         vec2 p=tc+trace*(float(i)+jitter-.5)*.05;
         float d=viewDist(p);
         if(!inVehicle(p,d)){
           float w=1.-.26*abs(float(i))*.1;
           total+=w*readScene(p);weight+=w;
         }
       }
       c=total/weight;
     }
     c*=car?vec3(1.21,1.027,.875):vec3(.88,.68,.486);
   }
   vec3 glow=textureLod(glints,tc,1.1).rgb*.088+textureLod(glints,tc,3.44).rgb*.075+textureLod(glints,tc,5.14).rgb*.044;
   vec2 toSun=(solarCoord.xy-tc);
   vec2 halo=toSun*vec2(texel.y/texel.x,1.);
   float range=dot(halo,halo);
   float sunlight=0.;
   if(solarCoord.z>.24&&range<1.68){
     sunlight=visibleSun;
     float beam=0.;
     if(z>2.1&&range<.46){
       for(int i=0;i<8;i++){
         vec2 uv=tc+toSun*(.036*float(i));
         beam+=min(textureLod(glints,uv,2.12).r,2.)*smoothstep(45.,320.,viewDist(uv));
       }
     }
     float scatter=(.148*exp(-range*29.)+.034*exp(-range*3.5))*sunlight;
     scatter+=beam*.0042*(1.-smoothstep(.07,.46,range))*(.56+.44*sunlight);
     glow+=vec3(1.,.66,.30)*scatter*(.29+.71*smoothstep(1.,34.,z));
   }
   c=(c+glow*.82)*vec3(1.026,1.01,.993);
   c*=1./(1.+.071*max(0.,luma(c)-.72));
   vec2 uv=tc*2.-1.;
   // Clear polycarbonate: very light edge tint, glints and a narrow
   // reflected highlight near the seal. No overlay over the driving line.
   if(ride.y>0.){
     float rim=smoothstep(.61,1.72,dot(uv,uv*vec2(.865,1.)));
     vec2 p=floor(tc*vec2(402.,203.));
     vec3 salt=textureLod(visor,(p+.5)/512.,0.).rgb;
     vec2 dp=fract(tc*vec2(402.,203.))-.25-.5*salt.rg;
     float flecks=step(.976,salt.b)*(1.-smoothstep(.025,.247,length(dp)));
     c=mix(c,c*vec3(.756,.827,.889),rim*.411);
     c+=vec3(1.,.852,.612)*(flecks*.24+.009)*rim*max(solarCoord.z,.0)*exp(-range*1.526);
     if(dropletsPresent>.5 && abs(tc.x-.5)>.12){
       vec4 drop=texture2D(splatter,tc);
       if(drop.a>.014){
          vec2 delta=(drop.rg-.5)*vec2(texel.x/texel.y,1.)*.039;
          vec3 under=readScene(tc-delta);
          vec3 scatter=vec3(.68,.768,.833)*(.119+drop.b*(.49+.27*max(solarCoord.z,.0)));
          c=mix(c,under*.88+scatter,drop.a*.773);
       }
     }
     vec2 ghost=tc-.5+(solarCoord.xy-.5)*.72;
     c+=vec3(.011,.025,.028)*exp(-dot(ghost,ghost)*53.)*sunlight;
   }
   c*=1.-.18*smoothstep(.34,1.82,dot(uv,uv));
   c=mix(vec3(dot(c,vec3(.25,.64,.11))),c,1.035);
   gl_FragColor=vec4(max(c,vec3(.0)),1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
   gl_FragColor.rgb+=(grain-.5)*.008;
  }`});
 const v=vec(),l=vec();
 function resize(quality){
   const pixels=[921600,1600000,3184000][quality];
   const res=Math.min(devicePixelRatio||1,[1,1.25,1.9][quality],Math.sqrt(pixels/(innerWidth*innerHeight)));
   let w=Math.max(4,Math.round(innerWidth*res)),h=Math.max(4,Math.round(innerHeight*res));
   renderer.setSize(w,h,false);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
   const samples=quality===2&&hdr===THREE.HalfFloatType?2:0;
   if(image.samples!==samples){image.dispose();image.samples=samples}
   occlusion.resize(w,h,quality);droplets.resize(w,h);image.setSize(w,h);highlights.setSize(Math.ceil(w/4),Math.ceil(h/4));
   uniforms.texel.value.set(1/w,1/h);
   let rw=Math.min(w,[384,640,960][quality],Math.ceil(camera.aspect*720));
   reflection.setSize(rw,Math.max(32,Math.floor(rw/camera.aspect)));
 }
 let ready=false;
 function render(dt=0,load=0){
  const {width,height}=image;
  const scale=load<2?1:Math.min(1,Math.sqrt((load===2?2420000:1728000)/(width*height)));
  const w=Math.round(width*scale),h=Math.round(height*scale);
  image.viewport.set(0,0,w,h);image.scissor.copy(image.viewport);image.scissorTest=scale<1;
  extent.value.set(w/width,h/height);uniforms.texel.value.set(1/w,1/h);
  renderer.setRenderTarget(image);
  if(ready)renderer.render(scene,camera);
  else{
    const restore=nature.warm();
    try{renderer.render(scene,camera);ready=true}finally{restore()}
  }
  v.copy(camera.position).addScaledVector(sunDir,300).project(camera);
  uniforms.nearClip.value=camera.near;
  uniforms.solarCoord.value.set(v.x*.5+.5,v.y*.5+.5,camera.getWorldDirection(l).dot(sunDir));
  const vSpeed=state.speed,sin=Math.sin(state.yaw),cos=Math.cos(state.yaw);
  const vx=sin*vSpeed+cos*state.lateral,vy=vSpeed*state.slope,vz=-cos*vSpeed+sin*state.lateral;
  const m=camera.matrixWorld.elements,wide=Math.tan(camera.fov*Math.PI/360)*2;
  const inCar=options.view===1&&!options.inspect;
  uniforms.panning.value=state.x01&&options.inspect&&options.studio&&inspection.mainLens()?1:0;
  if(uniforms.panning.value)uniforms.viewToCar.value.copy(car.root.matrixWorld).invert().multiply(camera.matrixWorld);
  uniforms.dropletsPresent.value=droplets.sweep(state,inCar,dt);
  uniforms.lensScale.value.set(wide*camera.aspect,wide);
  uniforms.velocity.value.set(vx*m[0]+vy*m[1]+vz*m[2],vx*m[4]+vy*m[5]+vz*m[6],vx*m[8]+vy*m[9]+vz*m[10]);
  const exposure=quality&&options.view!==2&&!options.inspect&&!options.paused?.0043*smooth(13,50,Math.abs(vSpeed)):0;
  uniforms.ride.value.set(options.view===0?9.98:3.36,inCar?1:0,state.yawRate,exposure);
  occlusion.draw(quad,lens,w,h);
  renderer.setRenderTarget(highlights);quad.material=bright;renderer.render(quad,lens);
  renderer.setRenderTarget(null);quad.material=develop;renderer.render(quad,lens);
 }
 return {resize,render,viewport:image.viewport};
}
