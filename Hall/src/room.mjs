import * as T from 'three'
import shell from './shell.json' with {type:'json'}
import {positions} from './walk.mjs'
import panels from './panels.json' with {type:'json'}
import shadows from './shadows.json' with {type:'json'}
const vertex=`
varying vec3 pos,normalW;
void main(){
  pos=position;
  normalW=normal;
  gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);
}`
const fragment=`
varying vec3 pos,normalW;
uniform vec3 paint;
uniform float emission,metal,rough,kind;
uniform float reflectionY;
uniform vec2 display;
uniform sampler2D reflection,polish;
uniform float polishHeight;
const float PI=3.14159265;
float sq(float t){return t*t;}
float gauss(float x){return exp(-x*x);}
float hash(vec2 q){
  vec3 p=fract(q.xyx*vec3(.1031,.1030,.0973));
  p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
float noise(vec2 q){
  vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
vec2 arcLight(float az,float spacing,float radius,float r,float offset){
  float a=az-radians(spacing)*(round(degrees(az)/spacing-offset)+offset);
  return vec2(sin(a)*r,cos(a)*r-radius);
}
void main(){
 vec3 p=pos,v=normalize(cameraPosition-p),n=normalize(normalW)*(gl_FrontFacing?1.:-1.);
 vec3 rr=reflect(-v,n);
 float r=length(p.xz),az=atan(p.x,-p.z),a=degrees(az);
 float fres=pow(1.-clamp(dot(n,v),0.,1.),4.);
 float phase=dot(rr,normalize(vec3(-.37,.22,-.74)));
 vec3 warm=vec3(1.,.68,.365),cool=vec3(.71,.845,1.);
 float dx=length(p.xz-vec2(0,-8.75));
 vec3 lit=paint;
 if(emission>0.){
    lit=paint*emission;
    if(emission<1.)lit+=paint*(.4+.2*phase);
    if(emission>2.)lit*=mix(vec3(1.),vec3(1.,.915,.81),.4);
 }else if(n.y>.86&&kind>0.){
    float zone=r<18.1?0.:r<27.62?1.:2.;
    vec2 offset=zone<.5?p.xz+vec2(0,8.75):zone<1.5?arcLight(az,16.,22.65,r,0.):arcLight(az,13.6,32.75,r,.5);
    float w=length(offset),rad=zone<.5?3.52:zone<1.5?3.014:3.307;
    // Paired 2018 exhibits on the entrance floor. Select the nearest light pool.
    vec2 pairCenter=vec2((p.x<0.?-1.:1.)*6.399509,-9.854379);
    vec2 pairOffset=p.xz-pairCenter;
    bool sidePad=zone<.5&&length(pairOffset)<w;
    if(sidePad){offset=pairOffset;w=length(offset);rad=2.90;}
    float activePad=1.-smoothstep(40.,44.,abs(a));
    if(zone<.5)activePad=1.;
    float light=exp(-.057*dot(offset,offset))*.81*activePad;
    float edge=gauss((w-rad)*3.4)*activePad;
    float grains=noise(p.xz*213.)-.5;
    float textureV=noise(p.xz*8.)*.34+noise(p.xz*30.)*.23+noise(p.xz*69.)*.11+grains*.32;
    float mottling=(textureV-.34)*.071;
    float gl=pow(max(0.,rr.y),2.);
    float val=.28+light*1.73+textureV*.19;
    float terrace=min(abs(r-18.2),abs(r-27.7));
    vec3 lamps=warm*(.034*gauss(terrace*2.3)+.075*edge);
    vec2 q=rr.xz/max(.08,rr.y);
    vec2 top=p.xz+q*3.8;
    vec2 strip=zone<.5?top+vec2(0,8.75):arcLight(atan(top.x,-top.y),zone<1.5?16.:13.6,zone<1.5?22.65:32.75,length(top),zone<1.5?0.:.5);
    if(sidePad)strip=top-pairCenter;
    float near=1.-smoothstep(12.,25.,length(q));
    vec2 d=strip+vec2(mottling*4.);
    vec3 highlights=vec3(.21,.2,.19)*gauss((abs(d.x)-2.4)*.93)*gauss(d.y*.3)*near;
    highlights+=cool*.08*gauss(d.x*.38)*gauss((abs(d.y)-3.4)*1.8)*near;
    float bounce=gauss((r-14.36)*.48)*gauss(arcLight(az,16.,14.36,r,0.).x*.74);
    highlights+=vec3(.14,.118,.095)*bounce;
    vec3 c=paint*(val+mottling*5.)+lamps+.009*cool;
    // Three real floor elevations share one reflection target. The nearest
    // landing gets the view-dependent echo of the louvres and luminaires.
    if(abs(polishHeight-p.y)<.008){
       vec2 uv=vec2(gl_FragCoord.x/display.x,1.-gl_FragCoord.y/display.y);
       float mip=2.63+smoothstep(1.,16.,length(cameraPosition-p))*.66;
       vec3 bounce=textureLod(polish,uv+vec2(mottling*.038,grains*.002+mottling*.019),mip).rgb;
       c+=bounce*vec3(1.,.98,.91)*(.111+fres*.215)*(1.+mottling*5.);
    }
    float stairLight=gauss((abs(a)-49.5)*.26)*(gauss((r-14.58)*.64)+gauss((r-23.02)*.64));
    c+=warm*stairLight*.081;
    c+=(highlights+.075*cool*(.15+.55*gl))*(.32+fres*.79+textureV*.38);
    if(abs(reflectionY-p.y)<.008){
      vec2 uv=vec2(gl_FragCoord.x/display.x,1.-gl_FragCoord.y/display.y);
      vec4 refl=textureLod(reflection,uv+vec2(mottling*.012),2.65+clamp(length(cameraPosition-p)*.043,0.,1.5));
      c=mix(c,c*.21+refl.rgb*.53,clamp(refl.a,0.,1.)*(.36+fres*.35));
    }
    lit=c;
 }else{
    float b=.37+.35*max(n.y,0.)+.21*abs(n.x)+.15*phase;
    float spec=pow(max(0.,phase),10.)*.44+pow(max(0.,-phase),12.)*.24;
    vec3 response=vec3(.95,1.,1.05)*b;
    float ribAngle=abs(a);
    float band=1.-smoothstep(.32,.7,abs(p.y-1.87));
    float value=noise(vec2(r*1.59+p.x,p.y*44.5));
    float grain=(value-.5)*.12;
    if(r>36.5&&p.y>3.1){
      float pillar=abs(fract(a/13.6+.5)-.5)*13.6;
      response=.35*cool+cool*(.82+1.72*gauss((p.y-3.62)*.53))*gauss((pillar-6.8)*.32)
        +warm*2.05*gauss((pillar-.47)*.49)*gauss((p.y-7.6)*.41);
      response*=.36+.85*abs(dot(n,normalize(vec3(p.x,0.,p.z))));
      if(p.y>8.1)response=vec3(.56+.17*phase);
    }
    response*=mix(1.,.44,smoothstep(11.0,12.8,p.y));
    if(r<36.5)response+=cool*(.38+.32*cos(az*19.))*(1.-smoothstep(1.2,3.3,p.y));
    if(p.y<1.37&&r>18.)response+=warm*(.87*gauss((p.y-1.19)*8.)+.36*gauss(p.y*4.));
    if(ribAngle>46.&&r<38.4){
       float row=mod(r-7.45+1.86-.31*4.,3.72)-1.86;
       float floorLevel=clamp((r-15.53)/2.81,0.,1.)*1.36+clamp((r-24.)/3.87,0.,1.)*1.8;
       float height=p.y-floorLevel;
       float grazing=abs(dot(n,normalize(vec3(.82*sign(p.x),0.,-.57))));
       float side=smoothstep(50.,54.,ribAngle);
       float fade=mix(.97,1.-.85*smoothstep(66.,90.,ribAngle),side);
       float wash=(.24+1.68*gauss(row*1.5))*(.28+.86*grazing)*(.28+.73*gauss((height-3.27)*.33));
       float seam=gauss((height-.14)*4.5)+gauss((p.y-7.5)*.8);
       vec3 tint=mix(vec3(.98,.93,.84),cool,smoothstep(0.,5.5,height));
       response=mix(response,tint*(wash*fade+.105+grain)+warm*(seam*.91+.33*gauss((r-7.)*.42)),side);
       if(ribAngle>56.){
          float run=clamp(abs(p.x)/6.4,0.,1.);
          float halo=gauss((abs(p.x)-2.1)*1.1)*gauss((p.y-2.4)*.38);
          response+=warm*(halo*1.69+.86*gauss((p.y-4.59)*1.49)+.55*gauss((p.y-.27)*3.))+cool*(.71*gauss((p.y-2.58)*.63)*run+.17);
       }
    }
    response+=warm*(.34*gauss((p.y-2.92)*5.6)+.21*gauss((p.y-1.52)*5.5))*gauss((r-27.7)*2.);
    response*=1.+grain+smoothstep(12.,14.,p.y)*.058;
    lit=paint*response*(.92-metal*.25);
    lit+=mix(vec3(.019),paint*.39,metal)*(spec+.44*fres+.28)*(1.-rough);
    lit+=warm*.046*gauss((p.y-1.17)*10.)*gauss((r-18.2)*6.);
    lit+=warm*.056*gauss((p.y-2.98)*9.)*gauss((r-27.7)*6.);
 }
 gl_FragColor=vec4(max(vec3(.0001),lit),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`
export async function buildRoom(scene,buf,uniforms,polished){
 const groups=new Map()
 for(const [name,key,offset,tri] of shell.meshes){
    if(!groups.has(key))groups.set(key,[])
    groups.get(key).push(new Int32Array(buf,offset,9*tri))
 }
 const room=new T.Group();room.name='The rotunda'
 for(const [key,arrays] of groups){
   const prop=shell.materials[key]
   const geometry=new T.BufferGeometry(),array=new Float32Array(arrays.reduce((a,x)=>a+x.length,0))
   let i=0;for(const chunk of arrays)for(let j=0;j<chunk.length;j++)array[i++]=chunk[j]/10000
   geometry.setAttribute('position',new T.BufferAttribute(array,3));geometry.computeVertexNormals()
   const mat=new T.ShaderMaterial({vertexShader:vertex,fragmentShader:fragment,side:T.DoubleSide,uniforms:{
     ...uniforms,paint:{value:new T.Color('#'+prop.hex)},emission:{value:prop.glow},metal:{value:prop.metal},
     rough:{value:prop.rough},kind:{value:+['Onyx','Turntable','Slate','Crown'].includes(key)}
   }})
   const obj=new T.Mesh(geometry,mat);obj.name=key;room.add(obj)
   if(prop.glow>0||['Carbon','Baffle','Shadow','Graphite','Bronze','Champagne'].includes(key)){
      const m=new T.ShaderMaterial({vertexShader:vertex,side:T.DoubleSide,uniforms:{
        paint:{value:new T.Color('#'+prop.hex).multiplyScalar(prop.glow>1?1.02:prop.glow>.1?.69:.78)},
        polishHeight:uniforms.polishHeight
      },fragmentShader:`varying vec3 pos;uniform vec3 paint;uniform float polishHeight;
      void main(){if(pos.y<polishHeight+.014)discard;gl_FragColor=vec4(paint,1.);}`})
      polished.add(new T.Mesh(geometry,m))
   }
 }
 scene.add(room)
 const load=new T.TextureLoader()
 await Promise.all(positions.map(async p=>{
    const shadow=await load.loadAsync('data:image/png;base64,'+shadows[p.key])
    shadow.anisotropy=4
    const m=new T.MeshBasicMaterial({color:0x000000,transparent:true,depthWrite:false,opacity:.96,alphaMap:shadow,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})
    const mesh=new T.Mesh(new T.PlaneGeometry(3.8,7.6),m)
    mesh.rotation.order='YXZ';mesh.rotation.x=-Math.PI/2;mesh.rotation.y=p.yaw
    mesh.position.set(p.x,p.y+.002,p.z);mesh.name='Contact '+p.key
    mesh.renderOrder=1;room.add(mesh)
 }))
 const frameMaterial=new T.MeshStandardMaterial({metalness:.74,roughness:.33,color:0x99714c})
 await Promise.all(panels.map(async ({name,pos,yaw,width,height})=>{
    const map=await load.loadAsync('data:image/webp;base64,'+shadows[name])
    map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
    const mat=new T.MeshBasicMaterial({map,toneMapped:false})
    const screen=new T.Mesh(new T.PlaneGeometry(width,height),mat)
    screen.position.set(...pos);screen.rotation.y=yaw*Math.PI/180
    const frame=new T.Mesh(new T.BoxGeometry(width+.04,height+.04,.087),frameMaterial)
    frame.position.z=-.045;screen.add(frame)
    screen.name=name;room.add(screen)
 }))
 return room
}
export function studio(renderer,scene){
 const room=new T.Scene()
 room.background=new T.Color(.112,.12,.149)
 function panel(x,y,z,w,h,p,col=0xfffffe){
    const pbr=new T.MeshBasicMaterial({side:T.DoubleSide,color:new T.Color(col).multiplyScalar(p),toneMapped:false})
    const obj=new T.Mesh(new T.PlaneGeometry(w,h),pbr)
    obj.position.set(x,y,z);obj.lookAt(0,0,0);room.add(obj)
 }
 panel(0,-1.9,0,14,16,.104,0xc9bbad)
 panel(.3,5.3,-.16,3.29,6.15,2.76,0xe3efff)
 panel(-3.5,2.7,-.13,6.31,.58,10.56,0xfff5e9)
 panel(3.9,2.2,.22,6.84,.43,13.8,0xe1eeff)
 panel(3.72,.63,-1.25,.21,3.2,4.8,0xfff0d3)
 panel(-3.86,.87,1.46,.285,3.4,4.36,0xe4f4ff)
 panel(.1,1.67,4.41,4.9,.36,9.2,0xf0f4ff)
 panel(.2,.24,4.7,5.42,.136,5.93,0xffebd1)
 panel(.1,2.24,-4.7,5.9,.382,7.1,0xffecd9)
 for(let k=0;k<12;k++){
   const t=k*Math.PI/6
   panel(7*Math.sin(t),.32,7*Math.cos(t),.15,3.2,2.43,k%2?0xffe4bc:0xd5dfff)
 }
 const gen=new T.PMREMGenerator(renderer)
 const tex=gen.fromScene(room,.016,.1,40,{size:256})
 room.children.forEach(o=>{o.geometry.dispose();o.material.dispose()})
 scene.environment=tex.texture;scene.environmentIntensity=.87;gen.dispose()
 scene.add(new T.HemisphereLight(0xe6f2ff,0x958676,.575))
 const key=new T.DirectionalLight(0xf5f6ff,1.23);key.position.set(-2.3,6,2.24)
 const rim=new T.DirectionalLight(0xffe8cc,.89);rim.position.set(1.7,2.7,-3.54);scene.add(key,rim)
 return tex
}
