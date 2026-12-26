// A second light rig for examining the actual interactive model. The chassis,
// labels, normal maps and camera state are shared with the on-track view.
function makeMP421Studio(){
 const T=THREE,room=new T.Scene(),sweep=new T.Group();
 room.add(sweep);room.background=new T.Color(0x010101);
 const box=new T.WebGLCubeRenderTarget(512,{type:hdr,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true});
 const cube=new T.CubeCamera(.08,60,box),walls=new T.Scene();
 // A spherical HDR lighting rig: dark flags separated by broad diffusers and
 // thin vertical strips. No photographic data or images of the car.
 const dome=new T.Mesh(new T.SphereGeometry(12,48,32),new T.ShaderMaterial({
   side:T.BackSide,depthWrite:false,
   vertexShader:'varying vec3 ray; void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`
     varying vec3 ray;
     float span(float x,float a,float b,float s){return smoothstep(a-s,a+s,x)*(1.-smoothstep(b-s,b+s,x));}
     void main(){
        vec3 d=normalize(ray);
        float u=abs(d.x),v=d.y;
        float bank=span(u,.57,1.03,.08);
        float key=span(v,.614,.678,.024)*span(u,.316,.76,.036)*smoothstep(.26,.45,d.z);
        float floorLight=(.107+.164*(1.-abs(v))+.154*span(v,-.376,-.234,.063)*bank)*(1.-smoothstep(-.24,-.044,v));
        float silk=span(v,.037,.262,.069)*bank*.924;
        float ceiling=smoothstep(.432,.802,v)*(.525+.266*v);
        float over=span(v,.924,.969,.015)*smoothstep(.11,.27,u);
        float crossKey=span(v,.784,.884,.028)*span(u,.043,.653,.03)*smoothstep(.26,.49,d.z);
        float door=span(v,.192,.26,.016)*span(u,.029,.265,.015)*smoothstep(.65,.87,d.z);
        float ribbon=span(v,.42,.538,.018)*bank*2.62;
        float line=span(v,-.084,-.055,.01)*bank;
        float front=span(u,.476,.663,.023)*span(v,-.069,.62,.073)*smoothstep(.41,.69,-d.z);
        float rim=span(u,.358,.441,.015)*span(v,-.045,.62,.065)*smoothstep(.57,.75,d.z);
        float cap=span(v,.185,.357,.07)*smoothstep(.6,.92,d.z);
        vec3 c=vec3(.012,.011,.013)+vec3(1.,.904,.918)*(floorLight+silk+ceiling+ribbon+.71*line+.118*cap);
        c+=vec3(1.,.98,.978)*(front*3.12+rim*1.86+over*2.15+crossKey*1.28+key*3.22+door*1.09);
        gl_FragColor=vec4(c,1.);
     }`
 }));
 walls.add(dome);
 const saved=renderer.shadowMap.needsUpdate;
 renderer.shadowMap.needsUpdate=false;
 cube.update(renderer,walls);
 const generator=new T.PMREMGenerator(renderer),light=generator.fromCubemap(box.texture);
 generator.dispose();dome.geometry.dispose();dome.material.dispose();
 renderer.shadowMap.needsUpdate=saved;
 room.environment=light.texture;room.environmentIntensity=.414;
 const ambient=new T.HemisphereLight(0xfff8fa,0x807879,.294);
 room.add(ambient);
 for(const [x,y,z,p] of [[-2.55,4.3,-1.92,.837],[3.38,3.28,-.99,.66],[.27,3.34,3.21,1.32]]){
   const lamp=new T.DirectionalLight(0xfff7f6,p);
   lamp.position.set(x,y,z);lamp.target.position.set(0,.26,-.38);
   // Keep a high-resolution map of the key light for the gap between
   // the two red elements and for the shadow cast by the nose. Reuse it
   // throughout a stationary orbit, even when the lens moves in close.
   if(z>0){
      lamp.castShadow=true;lamp.shadow.mapSize.set(2048,2048);
      Object.assign(lamp.shadow.camera,{near:.1,far:10,left:-1.28,right:1.28,top:2.1,bottom:-2.1});
      lamp.shadow.camera.updateProjectionMatrix();
      lamp.shadow.bias=-.000045;lamp.shadow.normalBias=.00066;
      lamp.shadow.radius=2.6;
   }
   sweep.add(lamp,lamp.target);
 }
 for(const side of [-1,1]){
   const lamp=new T.SpotLight(0xffede6,3.5,3.4,.446,.82,2);
   lamp.position.set(side*1.27,1.98,-2.31);
   lamp.target.position.set(side*.73,.37,-1.64);
   sweep.add(lamp,lamp.target);
 }
 // Project the geometry from beneath the car. The closest visible surface
 // controls the penumbra, so the tyre footprint is sharp and the upper
 // flaps cast a broader shadow. This is cached for the parked pose.
 const contact=new T.WebGLRenderTarget(512,1024,{depthBuffer:false});
 let printed=null;
 function printShadow(){
   const lens=new T.OrthographicCamera(-1.75,1.75,3.5,-3.5,.01,2.5);
   car.root.updateWorldMatrix(true,false);
   const m=car.root.matrixWorld;
   lens.position.set(0,-.2,-.36).applyMatrix4(m);
   lens.up.set(0,0,1).transformDirection(m);
   lens.lookAt(new T.Vector3(0,.8,-.36).applyMatrix4(m));
   const depth=new T.WebGLRenderTarget(512,1024,{
      generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter
   });
   const relief=new T.ShaderMaterial({
     side:T.DoubleSide,
     vertexShader:`
       varying float height;
       void main(){
         vec4 p=modelViewMatrix*vec4(position,1.);
         height=max(.0,-p.z-.2);gl_Position=projectionMatrix*p;
       }`,
     fragmentShader:`
       varying float height;
       void main(){
         gl_FragColor=vec4(exp(-height*vec3(42.,8.5,2.3)),1.);
       }`
   });
   const filter=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
     depthTest:false,depthWrite:false,uniforms:{shape:{value:depth.texture}},
     vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
     fragmentShader:`
       varying vec2 st;
       uniform sampler2D shape;
       void main(){
         // Each mip level covers a different emitter footprint in metres.
         vec3 o=vec3(0.);
         for(int i=0;i<16;i++){
           float a=float(i)*2.399963, r=sqrt(float(i)+.5)*.25;
           vec2 offset=vec2(cos(a),sin(a))*r/vec2(3.5,7.);
           o.r+=textureLod(shape,st+.027*offset,1.25).r;
           o.g+=textureLod(shape,st+.084*offset,2.87).g;
           o.b+=textureLod(shape,st+.156*offset,3.91).b;
         }
         gl_FragColor=vec4(o/16.,1.);
       }`
   }));
   const bg=room.background;
   try{
     sweep.visible=false;
     room.background=new T.Color(0);
     room.overrideMaterial=relief;
     renderer.setRenderTarget(depth);renderer.render(room,lens);
     renderer.setRenderTarget(contact);renderer.render(filter,ortho);
     printed=car.root;
   }finally{
     room.overrideMaterial=null;room.background=bg;sweep.visible=true;
     relief.dispose();depth.dispose();filter.geometry.dispose();filter.material.dispose();
   }
 }
 const floor=new T.Mesh(new T.PlaneGeometry(70,70),new T.ShaderMaterial({
  uniforms:{contact:{value:contact.texture}},
  vertexShader:'varying vec2 xz;void main(){xz=vec2(position.x,-position.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`
   varying vec2 xz;
   uniform sampler2D contact;
   float stain(vec2 p,vec2 r){vec2 t=p/r;return exp(-dot(t,t));}
   void main(){
     vec2 p=vec2(abs(xz.x),xz.y);
     // A pair of overlapping pools of light on seamless paper.
     // The two falloffs are independent of the subject and the lens.
     float end=1.-smoothstep(3.1,10.65,p.y);
     float bank=stain(p-vec2(1.038,-.897),vec2(.561,2.39));
     float fill=stain(p-vec2(.0,-.32),vec2(1.56,3.338));
     float edge=stain(p-vec2(.0,.71),vec2(2.29,4.81));
     vec3 occ=texture2D(contact,.5+(xz+vec2(0.,.36))/vec2(3.5,7.)).rgb;
     float shade=.43*stain(p-vec2(.0,-.33),vec2(.94,2.15));
     float penumbra=exp(-dot(occ,vec3(2.5,1.86,1.28)));
     vec3 c=vec3(1.,.915,.94)*(.221*bank+.102*fill+.026*edge)*end*(1.-shade)*penumbra;
     gl_FragColor=vec4(c,1.);
   }`
 }));
 floor.rotation.x=-Math.PI*.5;floor.position.y=-.0015;sweep.add(floor);
 const target=new T.WebGLRenderTarget(1,1,{type:hdr,samples:Math.min(renderer.capabilities.maxSamples,4)});
 const ortho=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
   depthWrite:false,depthTest:false,uniforms:{colorImage:{value:target.texture}},
   vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}',
   fragmentShader:`
     varying vec2 st;uniform sampler2D colorImage;
     void main(){
        // Neutral shoulder preserves the hue of the red lacquer.
        vec3 c=texture2D(colorImage,st).rgb;
        // A low black point under the flags keeps the shoulder
        // reflections legible on dark carbon and molded rubber.
        c*=.748+.252*smoothstep(.0,.098,c);
        float top=max(c.r,max(c.g,c.b));
        if(top>.78){
          float k=.78+.22*(1.-exp(-4.54*(top-.78)));
          c=mix(c*(k/top),vec3(k),.24*(1.-exp(-.32*(top-.78))));
        }
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
     }`
 }));
 return function view(){
    const w=canvas.width,h=canvas.height;
    target.setSize(w,h);
    const parent=car.root.parent,shadow=renderer.shadowMap.needsUpdate;
    const roadShadow=car.root.getObjectByName('Ground contact'),wasVisible=roadShadow?.visible;
    try{
       sweep.position.copy(car.root.position);sweep.rotation.copy(car.root.rotation);
       room.add(car.root);car.mirrors(false,false);
       car.studioLight(box.texture);renderer.shadowMap.needsUpdate=false;
       if(roadShadow)roadShadow.visible=false;
       if(printed!==car.root){printShadow();renderer.shadowMap.needsUpdate=true;}
       renderer.setRenderTarget(target);renderer.render(room,camera);
       renderer.setRenderTarget(null);renderer.render(quad,ortho)
    }finally{
       renderer.setRenderTarget(null);
       if(roadShadow)roadShadow.visible=wasVisible;
       parent.add(car.root);renderer.shadowMap.needsUpdate=shadow
    }
 };
}
