 function flexTyre(shader,live,depth){
   shader.uniforms.hub=live.hub;
   shader.uniforms.sweep=live.angular;
   shader.uniforms.crownWidth=live.band;
   shader.uniforms.camberAngle=live.camber;
   const bend=`
     uniform float sweep,crownWidth,camberAngle;
     uniform vec4 hub; // cos roll, sin roll, compression, unloaded radius
     vec3 loaded(vec3 p){
       // As the shutter spans the witness holes, only the smooth crown is
       // resolved. Never carry high-frequency self-shadow into the next frame.
       if(true && abs(p.x)<crownWidth && length(p.yz)>hub.w-.008 && sweep>.012){
         float d=p.x/crownWidth;
         p.yz*=mix(1.,(hub.w-.00755*d*d-.00061*d*d*d*d)/length(p.yz),smoothstep(.012,.135,sweep));
       }
       vec2 yz=mat2(hub.x,hub.y,-hub.y,hub.x)*p.yz;
       float rest=hub.w;
       float nearFloor=1.-smoothstep(.015,.17,yz.x+rest);
       if(nearFloor==0. || hub.z<=0.)return p;
       float broad=nearFloor*(1.-smoothstep(.063,.231,abs(yz.y)));
       float cheek=1.-smoothstep(.0,.085,abs(rest-length(yz)-.064));
       float lip=smoothstep(.102,.147,abs(p.x));
       float plane=(hub.z-rest-sin(camberAngle)*p.x)/cos(camberAngle)-yz.x;
       float press=max(plane,0.)+.0007*pow(max(0.,1.-abs(plane)/.0028),2.);
       yz.x+=press*smoothstep(.0,.001,hub.z);
       p.x+=sign(p.x)*lip*broad*cheek*hub.z*.53;
       return vec3(p.x,mat2(hub.x,-hub.y,hub.y,hub.x)*yz);
     }
   `;
   shader.vertexShader=bend+shader.vertexShader.replace('#include <begin_vertex>','vec3 transformed=loaded(position);');
   if(!depth)shader.vertexShader=shader.vertexShader.replace('#include <beginnormal_vertex>',`
      #include <beginnormal_vertex>
      if(true && abs(position.x)<crownWidth && length(position.yz)>hub.w-.008){
         vec3 centre=normalize(vec3(.0151*position.x/(crownWidth*crownWidth),normalize(position.yz)));
         objectNormal=normalize(mix(objectNormal,centre,smoothstep(.012,.135,sweep)));
      }
      if(dot(position.yz,vec2(hub.x,-hub.y))<.18-hub.w){
        vec3 t=normalize(cross(objectNormal,abs(objectNormal.x)<.84?vec3(1.,0.,0.):vec3(0.,1.,0.)));
        vec3 u=cross(objectNormal,t);
        vec3 a=loaded(position+.00038*t)-loaded(position-.00038*t);
        vec3 b=loaded(position+.00038*u)-loaded(position-.00038*u);
        vec3 n=cross(a,b)*1.e6;
        if(dot(n,n)>.00001)objectNormal=normalize(n);
      }`);
 }
 // Match the contact deformation in the depth pass, so the moving contact
 // patch and its shadow occupy the same area at all working loads.
 const patches={},fingers=[];
 for(const tag of ['FL','FR','RL','RR']){
    const live=patches[tag]={angular:{value:0},film:{value:0},camber:{value:tag[0]==='F'?(tag[1]==='L'?-1:1)*2.00454*Math.PI/180:0},hub:{value:new T.Vector4(1,0,0,.35763)},band:{value:tag[0]==='F'?.104:.125}};
    live.depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
    live.depth.onBeforeCompile=shader=>flexTyre(shader,live,true);
    live.depth.customProgramCacheKey=()=>'sf26-contact-depth'
 }
 function tread(tag,source,m){
   const original=m.unloadedRubber=source,live=patches[tag],belt=source.name==='Slick';
   m.material=source.clone();m.customDepthMaterial=live.depth;
   m.material.customProgramCacheKey=()=>'SF26 • patch '+source.name;
   m.material.onBeforeCompile=shader=>{
     original.onBeforeCompile(shader);
     flexTyre(shader,live,false);
     shader.uniforms.trackWet=live.film;shader.uniforms.arcLength=live.angular;
     const sample=belt?`
        vec2 q=vMapUv;
        float len=arcLength*.15915494;
        float dy=smoothstep(.04,.23,q.y)*(1.-smoothstep(.81,.964,q.y));
        vec3 hue=vec3(.0);
        for(int k=0;k<6;k++)hue+=texture2D(map,q+vec2(len*((float(k)+.5)/6.-.5),0.)).rgb;
        diffuseColor.rgb=mix(diffuseColor.rgb,hue/6.,smoothstep(.028,.26,arcLength));
        diffuseColor.rgb*=1.-dy*trackWet*.31;
     `:`
        float span=min(arcLength,2.18);
        if(span>.065){
           vec2 v=vMapUv-.5;
           vec3 blur=vec3(0.);
           for(int k=0;k<12;k++){
              float a=span*((float(k)+.5)/12.-.5),c=cos(a),s=sin(a);
              blur+=texture2D(map,mat2(c,s,-s,c)*v+.5).rgb;
           }
           float radius=length(v);
           float band=smoothstep(.324,.36,radius)*(1.-smoothstep(.481,.496,radius));
           vec3 fast=vec3(.010,.010,.011)+vec3(.38,.006,.002)*band;
           blur=mix(blur/12.,fast,smoothstep(.29,1.82,span)*.91);
           diffuseColor.rgb=mix(diffuseColor.rgb,blur,smoothstep(.065,.36,span));
        }
     `;
     shader.fragmentShader='uniform float trackWet,arcLength;\n'+shader.fragmentShader
      .replace('#include <map_fragment>','#include <map_fragment>\n'+sample)
      .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
         roughnessFactor=mix(roughnessFactor,${belt?'.405':'.523'},smoothstep(.03,.7,arcLength)*.77);
         roughnessFactor=max(.163,roughnessFactor-trackWet*${belt?'.189':'.057'});
       `)
      .replace('#include <normal_fragment_maps>',`
         vec3 untextured=normal;
         #include <normal_fragment_maps>
         normal=normalize(mix(normal,untextured,.93*smoothstep(.03,.86,arcLength)));
      `);
   }
 }
 function moveTyre(w,s,x,speed,dt){
    const patch=patches[w.t];
    const lateral=clamp(-Math.sign(x)*s.roll*49,-1,1);
    const transfer=clamp((w.front?-1:1)*s.pitch*61,-1,1);
    const squash=((w.front?.0053:.0061)+.0022*lateral+.0014*transfer+.0028*Math.min(1,(s.speed/78)**2))*(1-smooth(0,.012,serviceLift(s)));
    const height=.35763-squash;
    w.pivot.position.y=height+(w.front?.000396:.00029)*(1.-smooth(0,.003,squash));
    patch.hub.value.set(Math.cos(w.spin.rotation.x),Math.sin(w.spin.rotation.x),squash,.35763);
    patch.angular.value=s.started&&!options.inspect&&!options.paused?Math.min(2.11,Math.abs(speed)*.0064/.35763):0;
    const target=s.started&&s.surface==='road'?smooth(.25,.93,tireMoisture(s,x,-w.pivot.position.z)):0;
    patch.film.value=mix(patch.film.value,target,1-Math.exp(-dt*(target>patch.film.value?16:2.35)))
 }
 // Glove coordinates are local to the rotating wheel. The lever follows the
 // index finger, the thumb reaches across only during the active-aero stroke.
 function gripMotion(m,mat,right){
    const dir=right?1:-1,lever={value:0},thumb={value:0};
    fingers.push({right,lever,thumb});m.material=mat.clone();
    m.material.customProgramCacheKey=()=>'SF26 • glove '+dir;
    m.material.onBeforeCompile=shader=>{
       mat.onBeforeCompile(shader);
       shader.uniforms.curl=lever;shader.uniforms.push=thumb;
       shader.vertexShader='uniform float curl,push;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        vec3 hand=position*vec3(${dir}.0,1.,1.);
        vec3 old=hand+vec3(.022,.010,.0025);
        float start=.01875-.007*smoothstep(.023,.033,-old.z);
        float wt=smoothstep(start,start+.0014,old.y)*smoothstep(.007,.0355,-old.z);
        vec2 pivot=vec2(.065,-.0375);
        vec2 base=hand.xz-pivot;
        float a=.141;
        vec2 full=mat2(cos(a),sin(a),-sin(a),cos(a))*base-base;
        a*=.5;
        vec2 halfTurn=mat2(cos(a),sin(a),-sin(a),cos(a))*base-base;
        hand.xz+=wt*(full*curl+(halfTurn-full*.5)*(4.*curl*(1.-curl)));
        float reach=(1.-smoothstep(.114,.134,old.x))*smoothstep(.0045,.0271,old.y)*smoothstep(.016,.0283,old.z);
        hand+=reach*push*vec3(-.0116,.0165,.006+.00904*(1.-push));
        transformed=hand*vec3(${dir}.0,1.,1.);
       `);
    }
 }
