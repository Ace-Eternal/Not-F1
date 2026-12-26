 // 深度和颜色使用相同接地变形。外倾角引起的中心高度差在接地平面中抵消。
 function flexTyre(shader,live,depth){
   shader.uniforms.hub=live.hub;
   shader.uniforms.sweep=live.angular;
   shader.uniforms.crownWidth=live.band;
   shader.uniforms.camberAngle=live.camber;
   const bend=`
     uniform float sweep,crownWidth,camberAngle;
     uniform vec4 hub; // 滚动、压缩、原始半径
     vec3 loaded(vec3 p){
       if(abs(p.x)<crownWidth && length(p.yz)>hub.w-.008 && sweep>.012){
         float d=p.x/crownWidth;
         p.yz*=mix(1.,(hub.w-.00254*d*d)/length(p.yz),smoothstep(.012,.135,sweep));
       }
       vec2 yz=mat2(hub.x,hub.y,-hub.y,hub.x)*p.yz;
       float rest=hub.w;
       float nearFloor=1.-smoothstep(.015,.17,yz.x+rest);
       if(nearFloor==0. || hub.z<=0.)return p;
       float broad=nearFloor*(1.-smoothstep(.063,.231,abs(yz.y)));
       float cheek=1.-smoothstep(.0,.085,abs(rest-length(yz)-.064));
       float lip=smoothstep(.102,.147,abs(p.x));
       float plane=(hub.z-rest-(abs(camberAngle)>.001?.002859:0.)-sin(camberAngle)*p.x)/cos(camberAngle)-yz.x;
       float press=max(plane,0.)+.0007*pow(max(0.,1.-abs(plane)/.0028),2.);
       yz.x+=press*smoothstep(.0,.001,hub.z);
       p.x+=sign(p.x)*lip*broad*cheek*hub.z*.53;
       return vec3(p.x,mat2(hub.x,-hub.y,hub.y,hub.x)*yz);
     }
   `;
   shader.vertexShader=bend+shader.vertexShader.replace('#include <begin_vertex>','vec3 transformed=loaded(position);');
   if(!depth)shader.vertexShader=shader.vertexShader.replace('#include <beginnormal_vertex>',`
      #include <beginnormal_vertex>
      if(abs(position.x)<crownWidth && length(position.yz)>hub.w-.008){
         vec3 centre=normalize(vec3(.00508*position.x/(crownWidth*crownWidth),normalize(position.yz)));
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
 const patches={},fingers=[];
 for(const tag of ['FL','FR','RL','RR']){
    const live=patches[tag]={angular:{value:0},film:{value:0},camber:{value:rig['Camber'+tag].rotation.z},hub:{value:new T.Vector4(1,0,0,.354)},band:{value:tag[0]==='F'?.11873:.15997}};
    live.depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
    live.depth.onBeforeCompile=shader=>flexTyre(shader,live,true);
    live.depth.customProgramCacheKey=()=>'mac26-contact-depth'
 }
 function tread(tag,source,m){
   const original=m.unloadedRubber=source,live=patches[tag],belt=source.name==='Slick';
   m.material=source.clone();m.customDepthMaterial=live.depth;
   m.material.customProgramCacheKey=()=>'MAC26 • patch '+source.name;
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
        vec2 v=vMapUv;
        vec2 dx=dFdx(v),dy=dFdy(v);
        if(span>.065){
           vec3 blur=vec3(0.);
           for(int k=0;k<12;k++){
              float u=v.x+span*.318309886*((float(k)+.5)/12.-.5);
              bool wrap=u<0.||u>1.;
              vec2 st=vec2(1.-abs(mod(u,2.)-1.),wrap?1.300-v.y:v.y);
              blur+=textureGrad(map,st,dx,dy).rgb;
           }
           float radial=v.y>.70?1.-v.y:v.y-.30;
           float band=smoothstep(.047,.057,radial)*(1.-smoothstep(.092,.104,radial));
           vec3 fast=vec3(.010,.009,.010)+vec3(.295,.004,.001)*band;
           blur=mix(blur/12.,fast,smoothstep(.48,2.08,span)*.83);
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
    w.pivot.position.y=.354-squash;
    patch.hub.value.set(Math.cos(w.spin.rotation.x),Math.sin(w.spin.rotation.x),squash,.354);
    patch.angular.value=s.started&&!options.inspect&&!options.paused?Math.min(2.11,Math.abs(speed)*.0064/.354):0;
    const target=s.started&&s.surface==='road'?smooth(.25,.93,tireMoisture(s,x,w.front?1.700035:-1.700035)):0;
    patch.film.value=mix(patch.film.value,target,1-Math.exp(-dt*(target>patch.film.value?16:2.35)))
 }
 // 握把相对手模横移 19.5 毫米，拨片与 OVT 采用和建模工程相同的手指关节。
 function gripMotion(m,mat,right){
    const dir=right?1:-1,lever={value:0},thumb={value:0};
    fingers.push({right,lever,thumb});m.material=mat.clone();
    m.material.customProgramCacheKey=()=>'MAC26 • glove '+dir;
    m.material.onBeforeCompile=shader=>{
       mat.onBeforeCompile(shader);
       shader.uniforms.curl=lever;shader.uniforms.push=thumb;
       shader.vertexShader='uniform float curl,push;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        vec3 offset=vec3(.0195,0.,.010);
        vec3 hand=position*vec3(${dir}.0,1.,1.)+offset;
        float wt=smoothstep(.01875,.02015,hand.y)*smoothstep(.008,.0377,-hand.z);
        float a=.23*curl*wt;vec2 pivot=vec2(.081,-.031);
        hand.xz=pivot+mat2(cos(a),sin(a),-sin(a),cos(a))*(hand.xz-pivot);
        float b=(1.-smoothstep(.118,.139,hand.x))*smoothstep(-.018,.004,hand.y)*smoothstep(.010,.029,hand.z);
        vec2 joint=vec2(.130,-.015);
        float angle=.857*b*push;
        hand.xy=joint+mat2(cos(angle),sin(angle),-sin(angle),cos(angle))*(hand.xy-joint);
        hand.z+=b*push*(.0062+.017*(1.-push));
        transformed=(hand-offset)*vec3(${dir}.0,1.,1.);
       `);
    }
 }
