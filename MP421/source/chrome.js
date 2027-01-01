// Local reflection for the MP4-21. The route's seven PMREMs provide broad
// illumination. A vehicle-height cube supplies sharp highlights and parallax
// from nearby objects. Keep it world-locked through steering and banking.
function platedFinish(root,body,data,images){
 const wingMirror=makeMP421WingMirror(body,data,images);
 const T=THREE,studioLevel={value:0},worldToCar={value:new T.Matrix4()},roadLight={value:null};
 const make=size=>{
   const map=new T.WebGLCubeRenderTarget(size,{type:hdr,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
   const lens=new T.CubeCamera(.088,1400,map);
   map.texture.name='MP4-21 • trackside radiance '+size;
   return {map,lens}
 };
 const stand=make(512),moving=make(128);
 const spot=vec(),location=vec(1e5,1e5,1e5);
 // A face can be tens of metres behind the car if frame rate drops.
 // Fade its high-frequency detail towards the circuit's prefiltered lighting
 // by actual distance travelled, not by frame count.
 const seen=Array.from({length:6},()=>vec()),freshness={value:new Float32Array(6)};
 let active=null,next=0;
 function weights(){
    for(let i=0;i<6;i++)freshness.value[i]=1-.9*smooth(3,32,spot.distanceTo(seen[i]));
 }
 function capture(state,force,period=[5,3,2][quality],defer=false){
   studioLevel.value=0;
   root.updateWorldMatrix(true,false);wingMirror?.update();
   worldToCar.value.copy(root.matrixWorld).invert();
   const parked=options.inspect||!state.started;
   const probe=parked?stand:moving, {map,lens}=probe;
   spot.set(0,.79,-.29).applyMatrix4(root.matrixWorld);
   const reset=active!==probe||force||location.distanceToSquared(spot)>4900;
   if(!reset&&(parked||defer||frame%period)){weights();return}
   const saved=renderer.getRenderTarget(),shadow=renderer.shadowMap.needsUpdate;
   const face=renderer.getActiveCubeFace(),level=renderer.getActiveMipmapLevel();
   root.visible=false;renderer.shadowMap.needsUpdate=false;
   lens.position.copy(spot);
   try{
     if(reset){
       lens.update(renderer,scene);
       next=0;active=probe;roadLight.value=map.texture;
       for(const v of seen)v.copy(spot);
     }else{
       // One extra small view per scheduled frame. The top and bottom
       // cover mostly sky and asphalt, so refresh the horizon more often.
       const sequence=[0,4,1,5,2,0,4,1,5,3];
       const side=sequence[next++%sequence.length];
       lens.updateMatrixWorld();
       renderer.setRenderTarget(map,side);
       renderer.render(scene,lens.children[side]);
       seen[side].copy(spot);
     }
     weights();location.copy(spot)
   }finally{
     root.visible=true;renderer.setRenderTarget(saved,face,level);
     renderer.shadowMap.needsUpdate=shadow;
   }
 }
 function bind(shader,fence=false){
    Object.assign(shader.uniforms,{roadLight,worldToCar,freshness,studioLevel});
    shader.fragmentShader=`
      uniform samplerCube roadLight;
      uniform mat4 worldToCar;
      uniform float freshness[6],studioLevel;
      // A compact analytic proxy for a tyre in a body reflection. The
      // primary pass still uses the moving, physically grooved casing.
      float spanBand(float value,float a,float b,float width){
        return smoothstep(a-width,a+width,value)*(1.-smoothstep(b-width,b+width,value));
      }
      float tyreOcclusion(vec3 p,vec3 r,vec3 centre,float halfWidth){
        vec3 d=p-centre;
        float a=max(.00001,dot(r.yz,r.yz)),b=dot(d.yz,r.yz);
        float h=b*b-a*(dot(d.yz,d.yz)-.106);
        float rootH=sqrt(max(0.,h));
        float axis=abs(r.x)<.0001?.0001:r.x;
        float c=-d.x/axis,t=halfWidth/abs(axis);
        float enter=max(max(c-t,(-b-rootH)/a),.003);
        float leave=min(c+t,(-b+rootH)/a);
        return smoothstep(0.,.038,leave-enter)*smoothstep(0.,.002,h)*(1.-smoothstep(.8,2.7,enter));
      }
    `+shader.fragmentShader.replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      // In the studio, the emitters are already present in the radiance
      // cube. Keep direct specular from duplicating the narrow light banks.
      reflectedLight.directSpecular*=mix(1.,.012,studioLevel);
      #ifdef USE_CLEARCOAT
        clearcoatSpecularDirect*=mix(1.,.024,studioLevel);
      #endif
      // The clear lacquer over signal red reflects the softboxes. The
      // pigment itself stays dielectric and is lit by the diffuse term.
      if(diffuseColor.r>.56 && diffuseColor.g<.06 && diffuseColor.b<.09){
         vec3 bounce=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
         vec3 gloss=textureCube(roadLight,bounce,1.52).rgb;
         float fresnel=.042+.28*pow(1.-saturate(dot(normal,normalize(vViewPosition))),4.);
         reflectedLight.indirectSpecular+=gloss*fresnel*mix(.64,.586,studioLevel);
      }
      float polish=metalnessFactor*(1.-smoothstep(.145,.31,roughnessFactor));
      if(polish>.002){
         vec3 dir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
         vec3 ray=mat3(worldToCar)*dir;
         vec3 f=vec3(dir.x>0.?freshness[0]:freshness[1],
                     dir.y>0.?freshness[2]:freshness[3],
                     dir.z>0.?freshness[4]:freshness[5]);
         vec3 w=abs(dir);w*=w;w*=w;w*=w;
         polish*=dot(w,f)/(w.x+w.y+w.z);
         vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix);
         vec3 p=(worldToCar*vec4(wp,1.)).xyz;
         vec3 env=textureCube(roadLight,dir,clamp(roughnessFactor*12.-.68,0.,2.9)).rgb;
         // The side of the tub reflects the shadowed radiator entry. Test
         // the outgoing ray against the local, tapering mouth of the duct.
         // A local box keeps this from shadowing the outer mirror surface.
         float duct=0.;
         if(p.z<-.45 && p.z>-.989 && abs(p.x)<.32 && ray.z>.08){
           vec3 hit=p+ray*(max(0.,-.555-p.z)/ray.z);
           float x=abs(hit.x);
           float bottom=.215+.204*smoothstep(.362,.628,x);
           float roof=.584-.058*smoothstep(.564,.636,x);
           float depth=spanBand(-p.z,.46,.947,.04)*spanBand(abs(p.x),.187,.307,.021);
           vec3 viewer=mat3(worldToCar)*inverseTransformDirection(normalize(vViewPosition),viewMatrix);
           float opening=smoothstep(.24,.84,-viewer.z);
           duct=depth*opening*smoothstep(.08,.39,ray.z)*spanBand(x,.206,.613,.026)*spanBand(hit.y,bottom,roof,.019);
           env=mix(env,env*.008+vec3(.0015,.0013,.002),duct);
         }
         float wheel=0.;
         for(int i=0;i<2;i++){
           float s=float(i)*2.-1.;
           wheel=max(wheel,tyreOcclusion(p,ray,vec3(.724*s,.323,-1.68),.169));
           wheel=max(wheel,tyreOcclusion(p,ray,vec3(.7095*s,.323,1.48),.164));
         }
         env=mix(env,vec3(.024,.026,.03)+.067*env,wheel);
         #ifndef MP421_WING_MIRROR
         // The nickel mainplane faces the two red flaps and the underside
         // of the nose. Intersect the reflected ray in the car's own frame.
         if(p.z< -2.34 && p.y<.34 && ray.z>.025){
           float dz=1./max(.025,ray.z);
           vec3 tip=p+ray*((-2.503-p.z)*dz);
           vec3 end=p+ray*((-2.397-p.z)*dz);
           float x=abs(tip.x);
           float lip=.151+.14*(1.-exp(-pow(x/.328,2.)));
           float flap=(1.-smoothstep(.609,.625,x))*smoothstep(.0,.016,-2.504-p.z);
           float above=tip.y-lip;
           float below=end.y-lip-.052;
           float hit=1.-smoothstep(.0,.009,max(min(above,below),-max(above,below)));
           vec3 lacquer=vec3(.64,.011,.017)*(.63+.38*abs(ray.y));
           env=mix(env,lacquer,flap*hit*.89);
           // The closely spaced black gap and polished flange subdivide
           // the specular reflection as the viewing elevation changes.
           float bead=1.-smoothstep(.002,.007,abs(above+.004));
           env=mix(env,vec3(.85,.84,.82),bead*flap*.86);
           float gasket=1.-smoothstep(.004,.012,abs(above+.015));
           env=mix(env,vec3(.009),gasket*flap);
           float bridge=(1.-smoothstep(.112,.146,abs(p.x)))*smoothstep(.0,.03,-2.511-p.z);
           float noseHit=(1.-smoothstep(.047,.079,abs(tip.x)))*smoothstep(.172,.204,tip.y);
           env=mix(env,vec3(.024,.019,.021),bridge*noseHit);
           // Reflection of the rounded scarlet nose lip, its chrome rim,
           // the underside of the flap and the two shadowed brackets.
           float transverse=abs(p.x+.078*ray.x/max(.12,ray.z));
           float inner=1.-smoothstep(.113,.153,transverse);
           float incident=ray.y/max(.21,ray.z);
           float crest=incident+.2*transverse;
           vec3 dark=vec3(.096,.075,.081)+env*.178;
           dark*=.64+.36*spanBand(abs(tip.x),.189,.585,.021);
           vec3 red=vec3(.673,.008,.016);
           float underside=spanBand(crest,.347,.456,.031);
           float rim=spanBand(crest,.58,.644,.017);
           vec3 face=mix(vec3(.033,.021,.026),red,underside);
           face=mix(face,vec3(.73,.669,.674),rim);
           face=mix(face,red*.82,spanBand(crest,.746,.956,.018));
           float field=smoothstep(.16,.71,ray.z)*(1.-smoothstep(-2.49,-2.43,p.z));
           env=mix(env,mix(dark,face,inner),field);
           #ifdef USE_CLEARCOAT
             clearcoatSpecularIndirect*=1.-field*.816;
           #endif

         }
         #endif
         float edge=pow(1.-saturate(dot(normal,normalize(vViewPosition))),5.);
         // Dark surroundings under the front bulkhead and beside the
         // radiator mouths attenuate broad, indirect light.
         float vane=spanBand(-p.z,.48,1.21,.03)*spanBand(abs(p.x),.30,.68,.07)*(1.-smoothstep(.245,.336,p.y));
         float lower=spanBand(-p.z,.15,.66,.05)*(1.-smoothstep(.22,.41,p.y));
         float darkWell=spanBand(-p.z,.245,.7,.03)*spanBand(abs(p.x),.25,.67,.066)*(1.-smoothstep(.27,.54,p.y));
         float shelter=spanBand(-p.z,.77,1.99,.18)*(1.-smoothstep(.32,.467,p.y));
         float shadow=1.-studioLevel*max(.81*max(shelter,darkWell),.77*max(vane,lower))*smoothstep(-.39,.72,ray.z);
         // The round headrest and clear-coated tub shadow the far end
         // of the scuttle. Recover light progressively towards the pitot.
         float binnacle=spanBand(-p.z,.74,1.63,.173)*(1.-smoothstep(.17,.235,abs(p.x)))*smoothstep(.49,.626,p.y);
         shadow*=1.-.449*binnacle*studioLevel*smoothstep(.173,.923,ray.z);
         vec3 tint=mix(material.specularColor,vec3(1.),edge)*shadow;
         reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,(env*1.01+vec3(.039,.041,.044)*(1.-studioLevel*.774)*(1.-duct))*tint,(.91+.09*duct)*polish);
         #ifdef USE_CLEARCOAT
           clearcoatSpecularIndirect*=1.-.86*duct;
         #endif
         // MP421 local mirror contribution
      }
    `);
    if(fence)wingMirror?.bind(shader);
 }
 // Unpainted trim and the fields between the markings share a palette
 // batch. Suppress the contact reflection inside the deep air passages.
 function trim(shader){
    Object.assign(shader.uniforms,{roadLight,studioLevel});
    shader.fragmentShader='uniform samplerCube roadLight; uniform float studioLevel;\n'+shader.fragmentShader.replace('#include <aomap_fragment>',`
      #include <aomap_fragment>
      if(roughnessFactor>.79&&diffuseColor.r<.004){
        reflectedLight.indirectSpecular*=.031;
        reflectedLight.directSpecular*=.052;
      }
      if(diffuseColor.r>.55&&diffuseColor.g<.067&&diffuseColor.b<.069){
        vec3 dir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
        float fresnel=.037+.34*pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.6);
        reflectedLight.directSpecular*=.22;
        vec3 softbox=textureCube(roadLight,dir,1.24).rgb;
        // Keep a tight clear-lacquer glint along the rolled wing.
        reflectedLight.indirectSpecular=softbox*mix(fresnel,fresnel*.55+.08*smoothstep(.92,2.9,softbox.r),studioLevel);
      }
    `);
 }
 function studio(texture){
   root.updateWorldMatrix(true,false);wingMirror?.update();
   worldToCar.value.copy(root.matrixWorld).invert();
   studioLevel.value=1; freshness.value.fill(1);active=null;roadLight.value=texture;
 }
 return {capture,bind,studio,trim};
}
// The freestanding dashboard remains still as the removable wheel turns.
function segments(ctx,s){
 const digits=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg'];
 const bars=[[0,0,1,0],[1,0,1,1],[1,1,1,2],[0,2,1,2],[0,1,0,2],[0,0,0,1],[0,1,1,1]];
 ctx.fillStyle='#15110d';ctx.fillRect(0,0,512,264);
 function number(value,x,y,w,h){
   for(const char of value){
     const lit=digits[Number(char)]||(char==='r'?'eg':'g');
     bars.forEach(([a,b,c,d],i)=>{
       const on=lit.includes('abcdefg'[i]);
       ctx.lineWidth=w*.166;ctx.lineCap='square';
       ctx.strokeStyle=on?'#ff792a':'#372117';ctx.shadowColor='#ff3100';ctx.shadowBlur=on?8:0;
       ctx.beginPath();ctx.moveTo(x+(a*.89+c*.11)*w,y+(b*.89+d*.11)*h*.5);
       ctx.lineTo(x+(a*.11+c*.89)*w,y+(b*.11+d*.89)*h*.5);ctx.stroke();
     });
     x+=w*1.36
   }
 }
 number(String(Math.round(Math.abs(s.speed)*3.6)).padStart(3,'0'),19,55,39,154);
 number(s.gear<0?'r':String(s.gear),229,27,52,210);
 number(String(Math.round(s.rpm)).padStart(5,'0'),308,56,28,152);
 ctx.shadowBlur=0
}
