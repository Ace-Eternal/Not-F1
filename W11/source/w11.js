// Shared single-seater renderer • W11, RB20 and MP4-21. The embedded meshes are built from the Blender
// exports by W11/source/pack.py. No fetches, CDNs or file:// permissions needed.
function prepareHybrid(id){
 const source=document.getElementById(id),data=JSON.parse(source.textContent);
 // The parsed asset owns the unopened detail levels. The original offline
 // JSON text is no longer needed in the live document.
 source.textContent='';
 const loader=new THREE.TextureLoader(),images={};
 // Reading all livery maps overlaps the decode of the track scans. Switching
 // cars on the grid now also uses ready textures on the very first frame.
 const ready=Promise.all(Object.entries(data.textures).map(async([name,url])=>{
   const texture=images[name]=await loader.loadAsync(url);
   texture.name=name;texture.flipY=false;
   // Base-colour sheets carry material names. Body_R is the right flank,
   // while Carbon_R, for example, stores a linear roughness channel.
   if(Object.prototype.hasOwnProperty.call(data.materials,name))texture.colorSpace=THREE.SRGBColorSpace;
   texture.wrapS=texture.wrapT=THREE.RepeatWrapping;
   texture.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),(id==='rb20-data'||id==='mp421-data')&&/^(FrontWing|Nose|Carbon|Markings)/.test(name)?16:name==='Markings'||name==='Nose'?8:4)
 }));
 delete data.textures;
 return {data,images,ready}
}
function makeW11(){return hybridModel(silverArrows,'W11',w11Contact)}
function makeRB20(){return hybridModel(redBull,'RB20',rb20Contact)}
function makeMP421(){return hybridModel(mclaren,'MP421',mp421Contact)}
function hybridModel({data,images},model,contact){
 const T=THREE;
 const rb=model==='RB20',mp=model==='MP421',wheelbase=contact.z-contact.front.z;
 const nodes={},materials={},levels=[];
 for(const [name,[owner,pos]] of Object.entries(data.groups)){
   const g=nodes[name]=new T.Group();g.name=name;g.position.fromArray(pos);
   if(owner)nodes[owner].add(g);
 }
 const root=nodes[model],body=nodes.Chassis,helmet=nodes.Helmet;
 const plated=mp?platedFinish(root,body,data,images):null;
 const launchPaint=rb&&data.materials.FrontWing&&typeof rb20Coating==='function'?{value:0}:null;
 // Contact occlusion follows the rigid road frame independently of pitch.
 const shadow=tex(512,1024,(g,w,h)=>{
   function pool(x,z,rx,rz,d){
     g.save();g.translate((.5+x/3.45)*w,(.5+(z+.36)/6.9)*h);g.scale(rx*w/3.45,rz*h/6.9);
     const falloff=g.createRadialGradient(0,0,.15,0,0,1);
     falloff.addColorStop(0,'rgba(0,0,0,'+d+')');falloff.addColorStop(.6,'rgba(0,0,0,'+(.78*d)+')');
     falloff.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=falloff;g.fillRect(-1,-1,2,2);g.restore()
   }
   pool(0,-.36,.608,mp?2.68:3.22,.61);pool(0,mp?-2.47:rb?-2.775:-2.834,mp?.86:1.207,.44,.79);
   pool(0,.164,1.15,1.931,.93);pool(0,1.79,.771,.76,.78);
   for(const s of [-1,1]){
     pool((mp?.47:.589)*s,.17,mp?.396:.489,mp?1.24:1.64,.83);
     for(const w of [contact,contact.front]){
       pool(w.x*s,w.z,.41,.49,.65);pool(w.x*s,w.z,w.width*.699,.225,.96);
       pool(w.x*s,w.z,w.width*.6,.096,1)
     }
   }
 });
 const ao=new T.Mesh(new T.PlaneGeometry(3.45,6.9),new T.MeshBasicMaterial({
    map:shadow,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-3}));
 ao.name="Ground contact";ao.position.set(0,.012,-.36);ao.rotation.x=-Math.PI/2;ao.renderOrder=1;root.add(ao);
 // Integrals around concentric circles allow analytic box filtering of
 // lettering over an arbitrary angle. No strobing between discrete taps.
 const lanes=256,angles=1024,polar=new Float32Array((angles+1)*lanes*4);
 const arc=new T.DataTexture(polar,angles+1,lanes,T.RGBAFormat,T.FloatType);
 if(renderer.extensions.has('OES_texture_float_linear'))arc.minFilter=arc.magFilter=T.LinearFilter;
 arc.name='Tyre lettering / angular integral';arc.needsUpdate=true;
 function integrateSidewall(img){
   const surface=document.createElement('canvas');
   surface.width=img.width;surface.height=img.height;
   const g=surface.getContext('2d');g.drawImage(img,0,0);
   const data=g.getImageData(0,0,img.width,img.height).data;
   const linear=Float32Array.from({length:256},(_,i)=>i<=10?i/3294.6:((i/255+.055)/1.055)**2.4);
   for(let a=0;a<angles;a++){
     const rad=(a+.5)*2*Math.PI/angles,dx=Math.cos(rad),dy=Math.sin(rad);
     for(let j=0;j<lanes;j++){
       const r=.254+.233*j/(lanes-1),x=Math.floor(img.width*(.5+dx*r)),y=Math.floor(img.height*(.5+dy*r));
       const from=(y*img.width+x)*4,i=(j*(angles+1)+a+1)*4;
       for(let c=0;c<3;c++)polar[i+c]=polar[i+c-4]+linear[data[from+c]]/angles;
     }
   }
   arc.needsUpdate=true;
 }
 integrateSidewall(images.Sidewall.image);
 // A separate cumulative integral runs once along the tread circumference.
 // The four values are linear RGB and roughness. Only the rolling direction
 // is filtered, so the polished tracks across the width remain distinct.
 function beltIntegral(){
   const width=512,height=384;
   const aux=document.createElement('canvas');
   aux.width=width;aux.height=height;
   const ctx=aux.getContext('2d',{willReadFrequently:true});
   const sample=img=>{
     ctx.drawImage(img,0,0,width,height);
     return ctx.getImageData(0,0,width,height).data
   };
   const paint=sample(images.Slick.image),finish=sample(images.Slick_R.image);
   const f=Float32Array.from({length:256},(_,i)=>i<=10?i/3294.6:((i/255+.055)/1.055)**2.4);
   const pixels=new Float32Array(4*(width+1)*height);
   for(let j=0;j<height;j++){
     for(let i=0;i<width;i++){
       const a=4*(j*width+i),b=a+4*(j+1);
       for(let channel=0;channel<3;channel++)
         pixels[b+channel]=pixels[b+channel-4]+f[paint[a+channel]]/width;
       pixels[b+3]=pixels[b-1]+finish[a+1]/(255*width)
     }
   }
   const map=new T.DataTexture(pixels,width+1,height,T.RGBAFormat,T.FloatType);
   map.minFilter=map.magFilter=arc.minFilter;map.needsUpdate=true;
   map.name='Rolling rubber / colour and roughness';
   return map
 }
 const beltExposure=beltIntegral();
 // The finish palette preserves individual metalness and roughness in one draw.
 function palette(channel){
   const bytes=[];
   for(const id of data.plain){
     const [rgb,metal,rough]=data.materials[id];
     bytes.push(...(channel?[255,Math.round(rough*255),Math.round(metal*255)]:rgb),255)
   }
   const m=new T.DataTexture(new Uint8Array(bytes),data.plain.length,1);
   if(!channel)m.colorSpace=T.SRGBColorSpace;
   m.magFilter=m.minFilter=T.NearestFilter;m.needsUpdate=true;return m
 }
 const factors=palette(true);
 materials.Palette=new T.MeshStandardMaterial({map:palette(false),roughnessMap:factors,metalnessMap:factors,
   metalness:1,roughness:1,side:T.DoubleSide});
 for(const [name,[rgb,metalness,roughness,coat]] of Object.entries(data.materials)){
   if(data.plain.includes(name))continue;
   const p={metalness,roughness,side:T.DoubleSide,color:rgb[0]*65536+rgb[1]*256+rgb[2]};
   if(images[name])p.map=images[name];
   const surface=!mp&&!rb&&/^(Body_|Nose)/.test(name)?'Flake':name;
   if(images[surface+'_N']){
     p.normalMap=images[surface+'_N'];p.roughnessMap=images[surface+'_R'];p.roughness=1;
     const bump=rb&&data.relief?.[name]!==undefined?data.relief[name]:
       mp&&data.normal16.includes(name)?.26:surface==='Flake'?.45:surface==='Carbon'?.75:.54;
     p.normalScale=new T.Vector2(bump,bump)
   }
   if(images[name+'_MR']){
     p.roughnessMap=p.metalnessMap=images[name+'_MR'];p.roughness=p.metalness=1;
   }
   if(name==='Rain')p.emissive=0xff0817;
   if(coat){p.clearcoat=coat;p.clearcoatRoughness=.16}
   const mat=materials[name]=coat?new T.MeshPhysicalMaterial(p):new T.MeshStandardMaterial(p);
   mat.name=(mp?'03 · ':rb?'01 · ':'44 · ')+name
 }
 materials.Brake.emissive.setHex(0xff430d);
 materials.Brake.emissiveIntensity=0;
 for(let i=0;i<3;i++)materials['Lamp'+i]=new T.MeshBasicMaterial({color:[0x2cff98,0xff183c,0x5482ff][i],toneMapped:false});
 const lcd=document.createElement('canvas');lcd.width=512;lcd.height=264;
 const ctx=lcd.getContext('2d'),map=new T.CanvasTexture(lcd);
 map.colorSpace=T.SRGBColorSpace;map.flipY=false;map.anisotropy=4;
 const display=new T.MeshBasicMaterial({map,side:T.DoubleSide,toneMapped:false});
 let dashAt=-1,gear=0;
 function dash(s,t){
   if(t<dashAt+.05&&s.gear===gear)return;
   gear=s.gear;dashAt=t;
   if(mp){segments(ctx,s);map.needsUpdate=true;return}
   function text(str,x,y,sz,color='#fcfcff'){
     ctx.fillStyle=color;ctx.font='bold '+sz+'px "Arial Narrow", Arial, sans-serif';ctx.fillText(str,x,y);
   }
   const aqua=rb?'#ffca28':'#40fae3',gold='#ffca3d',v=Math.round(Math.abs(s.speed)*3.6);
   ctx.fillStyle='#03070b';ctx.fillRect(0,0,512,264);
   ctx.fillStyle=rb?'#101b43':'#073336';ctx.fillRect(0,0,512,52);
   ctx.textAlign='center';
   text(rb?'MODE 1':s.das>.5?'DAS ON':'STRAT 7',76,37,30,aqua);text(v+' KM/H',256,38,36);text(Math.round(s.rpm),431,37,32);
   text(gear<0?'R':gear,256,223,198);
   text('LAP '+s.lap,80,103,35,aqua);text(rb?'BB 54.2':'BB 55.8',80,157,30);
   text(Math.round(s.energy*25)+'%',80,213,40,gold);
   text('DRS',428,100,35,s.drs>.5?aqua:s.drsReady?gold:'#747986');
   text(s.drs>.5?'OPEN':s.drsReady?'READY':'OFF',428,143,30,s.drs>.5?aqua:'#ebedf1');
   text(s.boost>5?'+'+Math.round(s.boost)+' kW':s.harvest>5?'REGEN':'ERS',428,211,31,aqua);
   ctx.fillStyle='#243734';ctx.fillRect(12,240,488,14);ctx.fillStyle=aqua;ctx.fillRect(12,240,122*s.energy,14);
   map.needsUpdate=true
 }
 // Integrate tyre lettering over a short angular shutter. A rolling wheel
 // can cover half a revolution per display frame. Sampling in tyre space
 // leaves the upright, mirror feed, suspension, rim and hands sharp.
 // The axle descends as load builds up. Evaluate deflection in the non-spinning
 // upright frame so a groove or a paint mark can pass through the footprint.
 // Transport the two tangent directions as well, including on the shadow pass.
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
       if(${mp?'false':'true'} && abs(p.x)<crownWidth && length(p.yz)>hub.w-.008 && sweep>.012){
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
      if(${mp?'false':'true'} && abs(position.x)<crownWidth && length(position.yz)>hub.w-.008){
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
 const patches={};
 for(const tag of ['FL','FR','RL','RR']){
   const live=patches[tag]={angular:{value:0},film:{value:0},hub:{value:new T.Vector4(1,0,0,contact.r)}};
   const camber=mp?.07:launchPaint?.039:0;
   live.camber={value:tag[0]==='F'?(tag[1]==='L'?-camber:camber):0};
   live.band={value:(tag[0]==='F'?contact.front:contact).width*.5-.047};
   live.depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
   live.depth.onBeforeCompile=shader=>flexTyre(shader,live,true);
   live.depth.customProgramCacheKey=()=>mp?'grooved-contact-depth':'slick-contact-depth';
   for(const layer of ['Sidewall','Slick']){
     const belt=layer==='Slick',mat=live[layer]=materials[layer].clone();
     mat.name=materials[layer].name+' '+tag;
     mat.normalScale.setScalar(belt?.83:.92);
     mat.customProgramCacheKey=()=> (mp?'2006 ':'')+(belt?'Slick contact band':'Moulded sidewall');
     mat.onBeforeCompile=shader=>{
       flexTyre(shader,live,false);
       Object.assign(shader.uniforms,{sweep:live.angular,moisture:live.film});
       shader.uniforms.arcTex={value:belt?beltExposure:arc};
       const smudge=belt?`
          vec2 p=vMapUv;
          float k=smoothstep(.012,.237,sweep);
          float wetBand=smoothstep(.04,.23,p.y)*(1.-smoothstep(.81,.964,p.y));
          float trackGloss=0.;
          if(k>0.){
            float len=sweep*.159154943;
            float start=fract(p.x-.5*len);
            float end=start+len;
            float v=clamp(p.y,.00131,.99869);
            vec4 a=texture2D(arcTex,vec2((.5+512.*start)/513.,v));
            vec4 b=texture2D(arcTex,vec2((.5+512.*fract(end))/513.,v));
            vec4 total=texture2D(arcTex,vec2(512.5/513.,v));
            vec4 integrated=max(vec4(.0),(b-a+step(1.,end)*total)/len);
            diffuseColor.rgb=mix(diffuseColor.rgb,integrated.rgb,k);
            trackGloss=integrated.w;
          }
          diffuseColor.rgb*=mix(1.,.74,moisture*(.64+.36*wetBand));
       `:`
          if(sweep>.036){
           vec2 point=vMapUv-vec2(.5);
           float len=sweep*.159154943;
           float first=fract(atan(point.y,point.x)*.159154943-.5*len);
           float last=first+len;
           float row=(.5+255.*clamp((length(point)-.254)/.233,0.,1.))/256.;
           vec3 tail=texture2D(arcTex,vec2((.5+1024.*first)/1025.,row)).rgb;
           vec3 head=texture2D(arcTex,vec2((.5+1024.*fract(last))/1025.,row)).rgb;
           vec3 total=texture2D(arcTex,vec2(1024.5/1025.,row)).rgb;
           vec3 smear=(head-tail+step(1.,last)*total)/len;
           diffuseColor.rgb=mix(diffuseColor.rgb,max(vec3(0.),smear),smoothstep(.036,.124,sweep));
          }
       `;
       shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
         .replace('vec3 transformed=loaded(position);','vec3 transformed=loaded(position); cavity='+(mp?'accessLight;':'mix(accessLight,1.,smoothstep(.012,.135,sweep)*(1.-step(crownWidth,abs(position.x))));'));

       shader.fragmentShader='varying float cavity; uniform float sweep,moisture;\nuniform sampler2D arcTex;\n'+shader.fragmentShader
         .replace('#include <map_fragment>','#include <map_fragment>\n'+smudge)
         .replace('#include <roughnessmap_fragment>',`
            #include <roughnessmap_fragment>
            float travel=smoothstep(.018,.49,sweep);
            ${belt?`
            // Fine pickup keeps a broad specular lobe. Two polished shoulder
            // bands reflect a narrower strip of the sky during rotation.
            float lane=abs(vMapUv.y-.5);
            float polish=exp(-pow(abs(lane-.287)*22.,2.));
            roughnessFactor=mix(roughnessFactor,trackGloss,k);
            roughnessFactor+=.023*travel+.026*smoothstep(.321,.456,lane)-.037*polish;
            `:`
            float filtered=texture2D(roughnessMap,vRoughnessMapUv,3.15).g;
            roughnessFactor=mix(roughnessFactor,filtered,travel*.94);
            `}
            roughnessFactor=max(.235,roughnessFactor*(1.-moisture*${belt?'.325':'.106'}));
         `)
         .replace('#include <normal_fragment_maps>',`
            vec3 restNormal=normal;
            #include <normal_fragment_maps>
            normal=normalize(mix(normal,restNormal,smoothstep(.02,.78,sweep)*.89));
         `)
         .replace('#include <aomap_fragment>',`
            #include <aomap_fragment>
            reflectedLight.indirectDiffuse*=mix(.31,1.,cavity);
            reflectedLight.indirectSpecular*=mix(.24,1.,cavity);
            reflectedLight.directDiffuse*=mix(.48,1.,cavity);
         `);
     }
   }
 }
 // Separate ambient access from albedo. Small creases shade bounced light
 // without permanently darkening the silver paint or the wheel's display.
 const spareFinish=new Map();
 function cavityLighting(shader){
     shader.vertexShader='attribute float accessLight; varying float cavity;\n'+shader.vertexShader
       .replace('#include <begin_vertex>','#include <begin_vertex>\n cavity=accessLight;');
     shader.fragmentShader='varying float cavity;\n'+shader.fragmentShader
       .replace('#include <aomap_fragment>',`#include <aomap_fragment>
         reflectedLight.indirectDiffuse *= cavity;
         reflectedLight.indirectSpecular *= mix(.11,1.,cavity);
         reflectedLight.directDiffuse *= mix(.78,1.,cavity);
       `);
 }
 for(const mat of Object.values(materials)){
   if(!mat.isMeshStandardMaterial)continue;
   const mirror=mp&&data.normal16.some(name=>mat===materials[name]);
   const fence=mp&&mat===materials.WingMirror;
   if(mirror)mat.customProgramCacheKey=()=>fence?'MP4-21 wing mirror':'MP4-21 track reflection';
   if(mp&&mat===materials.Palette)mat.customProgramCacheKey=()=>'MP4-21 lacquer and trim';
   const launchKind=launchPaint?Object.keys(materials).find(key=>materials[key]===mat):null;
   if(launchKind)mat.customProgramCacheKey=()=>'RB20 launch • '+launchKind;
   if(mirror||mp&&mat===materials.Palette){
     // A stationary rim at Box 12 should use the local environment, never
     // the moving chassis probe. Otherwise a cube face samples itself.
     const fixed=mat.clone();
     fixed.onBeforeCompile=cavityLighting;
     spareFinish.set(mat,fixed)
   }
   mat.onBeforeCompile=shader=>{
     cavityLighting(shader);
     if(mirror)plated.bind(shader,fence);else if(mp&&mat===materials.Palette)plated.trim(shader);
     if(launchKind)rb20Coating(shader,launchKind,launchPaint);
   }
 }
 // Local AABB-quantised vectors and signed unit normals. Decode on first use.
 function decode([name,id,n,lo,span,payload,motion,uvDetail]){
   const bytes=unpack(payload);
   const b=bytes.buffer,q=new Uint16Array(b,0,5*n),geom=new T.BufferGeometry();
   const xyz=new Float32Array(3*n),uv=new Float32Array(2*n);
   for(let i=0;i<5;i++){
     const array=i<3?xyz:uv,step=i<3?3:2,offset=i<3?i:i-3,k=span[i]/65535;
     for(let j=0;j<n;j++)array[j*step+offset]=lo[i]+q[i*n+j]*k
   }
   if(uvDetail){
     // Sparse original UVs on rolled edges that are thinner than a
     // quantisation step of the complete sheet. Apply once per LOD.
     const detail=new Float32Array(unpack(uvDetail).buffer);
     for(let i=0;i<detail.length;i+=3){
       const j=2*detail[i];uv[j]=detail[i+1];uv[j+1]=detail[i+2]
     }
   }
   geom.setAttribute('position',new T.BufferAttribute(xyz,3));
   const fine=data.normal16?.includes(id),Normal=fine?Int16Array:Int8Array,stride=fine?17:14;
   geom.setAttribute('normal',new T.BufferAttribute(new Normal(b,10*n,3*n),3,true));
   geom.setAttribute('uv',new T.BufferAttribute(uv,2));
   geom.setAttribute('accessLight',new T.BufferAttribute(new Uint8Array(b,(stride-1)*n,n),1,true));
   const index=n>65535?Uint32Array:Uint16Array;
   geom.setIndex(new T.BufferAttribute(new index(b,(stride*n+3)&~3),1));
   if(motion){
     // Blender and the GPU share the finger morphs. Convert the sparse
     // on-disk rows once when this level of detail becomes visible.
     geom.morphTargetsRelative=true;
     const attrs=geom.morphAttributes;
     attrs.position=[];attrs.normal=[];
     for(const data of motion){
       const buf=unpack(data);
       const steps=new Int16Array(buf.buffer);
       const dp=new Float32Array(n*3),dn=new Float32Array(n*3);
       for(let i=0;i<steps.length;i+=7){
         const index=3*(steps[i]&65535);
         for(let j=0;j<3;j++){
           dp[index+j]=steps[i+j+1]*.000001;
           dn[index+j]=steps[i+j+4]/15000
         }
       }
       attrs.position.push(new T.BufferAttribute(dp,3));
       attrs.normal.push(new T.BufferAttribute(dn,3))
     }
   }
   geom.computeBoundingSphere();
   const tread=name.startsWith('Spin')&&patches[name.slice(4)]?.[id];
   const mesh=new T.Mesh(geom,name==='LCD'?display:tread||materials[id]);
   if(tread){
     mesh.customDepthMaterial=patches[name.slice(4)].depth;
     mesh.unloadedRubber=materials[id]
   }
   if(name.startsWith('Spin')&&spareFinish.has(mesh.material))mesh.unloadedMetal=spareFinish.get(mesh.material);
   mesh.name=name+' · '+id;
   mesh.castShadow=!['Glass','Rain'].includes(id)&&!name.startsWith('Rev')&&name!=='LCD';
   mesh.receiveShadow=true;
   if(/^(Link|Sleeve)/.test(name)){
     mesh.userData.rest=xyz.slice();geom.attributes.position.setUsage(T.DynamicDrawUsage);
     if(name.startsWith('Sleeve')){
       mesh.userData.binding=bindSleeve(xyz);
       // A packed three-component signed normal can require a format
       // conversion on every stream update. Expand only deforming sleeves.
       const packed=geom.attributes.normal.array;
       mesh.userData.normal=packed;
       const unit=packed.BYTES_PER_ELEMENT===1?127:32767;
       const normal=Float32Array.from(packed,value=>Math.max(-1,value/unit));
       geom.setAttribute('normal',new T.BufferAttribute(normal,3).setUsage(T.DynamicDrawUsage))
     }
     geom.boundingSphere.radius+=.25
   }
   return mesh
 }
 function unpack(payload){
   if(Uint8Array.fromBase64)return Uint8Array.fromBase64(payload);
   const raw=atob(payload),bytes=new Uint8Array(raw.length);
   for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
   return bytes
 }
 // Reuse the trackside mesh for rigid parts in secondary reflections.
 // Moving suspension, sleeves, driver and tyre uniforms stay live.
 const mirrorParts=new Map(),substitutes=[];
 function getLevel(level){
   if(!levels[level]){
     levels[level]=data.lod[level].map(part=>[nodes[part[0]],decode(part)]);
     data.lod[level]=null
   }
   return levels[level]
 }
 let active=-1;
 function setDetail(level){
   if(active===level)return;
   if(active>=0)for(const [parent,obj] of levels[active])parent.remove(obj);
   substitutes.length=0;
   for(const [parent,obj] of getLevel(level)){
     parent.add(obj);
     const proxy=mirrorParts.get(obj.name);
     if(level&&proxy)substitutes.push({obj,proxy,original:obj.geometry})
   }
   active=level;
 }
 function reflectionDetail(enabled){
   for(const part of substitutes)part.obj.geometry=enabled?part.proxy:part.original
 }
 const wheels=['FL','FR','RL','RR'].map(tag=>({patch:patches[tag],pivot:nodes['King'+tag],spin:nodes['Spin'+tag],rotor:nodes['Rotor'+tag],links:nodes['Link'+tag],front:tag[0]==='F'}));
 const rack=nodes.Rack,rackRest=rack.position.clone();
 const sprung=new T.Matrix4(),upright=new T.Matrix4();
 function links(w){
   // Compute the two rigid transforms once per wheel. Each vertex has a
   // fixed interpolation weight along the link from chassis to upright.
   const hub=w.pivot.position;
   const a=sprung.elements,b=upright.makeRotationFromQuaternion(w.pivot.quaternion).elements;
   const tx=hub.x-b[0]*hub.x-b[4]*contact.r-b[8]*hub.z;
   const ty=hub.y-b[1]*hub.x-b[5]*contact.r-b[9]*hub.z;
   const tz=hub.z-b[2]*hub.x-b[6]*contact.r-b[10]*hub.z;
   for(const mesh of w.links.children){
     const rest=mesh.userData.rest,attr=mesh.geometry.attributes.position,out=attr.array;
     if(!mesh.userData.weights){
       const weights=mesh.userData.weights=new Float32Array(rest.length/3);
       const end=mp?(w.front?.53:.49):w.front?.65:.55;
       for(let j=0;j<weights.length;j++)weights[j]=smooth(.21,end,Math.abs(rest[j*3]))
     }
     const weights=mesh.userData.weights;
     for(let i=0,j=0;i<rest.length;i+=3,j++){
       const x=rest[i],y=rest[i+1],z=rest[i+2],u=weights[j],v=1-u;
       out[i]=v*(a[0]*x+a[4]*y+a[8]*z+a[12])+u*(b[0]*x+b[4]*y+b[8]*z+tx);
       out[i+1]=v*(a[1]*x+a[5]*y+a[9]*z+a[13])+u*(b[1]*x+b[5]*y+b[9]*z+ty);
       out[i+2]=v*(a[2]*x+a[6]*y+a[10]*z+a[14])+u*(b[2]*x+b[6]*y+b[10]*z+tz)
     }
     attr.needsUpdate=true
   }
 }
 // Rest bindings for the armature in arms.py. Each vertex interpolates two
 // local frames. Cache the spatial gradient to transport normals through
 // the same deformation as the cloth and its embroidered trim.
 const arms=data.arms,matrices=new Float32Array(arms.bones.length*12);
 function bindSleeve(rest){
   const table=new Float32Array(rest.length/3*5),stops=arms.bones,axis=arms.axis;
   for(let i=0,j=0;i<rest.length;i+=3,j+=5){
     const x=Math.abs(rest[i]),y=rest[i+1],z=rest[i+2];
     const u=(x-.152)*axis[0]+(y-.376)*axis[1]+(z+.585)*axis[2],edge=(-z-.585)/.255;
     const t=clamp((-z-.585)/.058,0,1),w=t*t*(3-2*t);
     const v=edge+w*(u-edge);
     let a=0;
     while(a<stops.length-2&&v>=stops[a+1])a++;
     const length=stops[a+1]-stops[a],f=clamp((v-stops[a])/length,0,1);
     const deriv=f>0&&f<1?(.27+4.38*f*(1-f))/length:0;
     table[j]=12*a;
     table[j+1]=f+.73*(f*f*(3-2*f)-f);
     table[j+2]=deriv*w*axis[0];
     table[j+3]=deriv*w*axis[1];
     table[j+4]=deriv*(w*axis[2]-(1-w)/.255-(u-edge)*6*t*(1-t)/.058)
   }
   return table
 }
 function suit(poseNodes=nodes,wheel=rack){
   for(const side of [-1,1]){
     const sleeve=side<0?poseNodes.SleeveL:poseNodes.SleeveR;
     const v=clamp(-side*wheel.rotation.z*180/Math.PI/arms.step+arms.count,0,2*arms.count);
     const k=Math.min(v|0,arms.count*2-1),frac=v-k,das=wheel===rack?(rack.position.z-rackRest.z)/.027:0;
     const [[a,b],[c,d]]=arms.poses.map(bank=>[bank[k],bank[k+1]]);
     for(let i=0;i<matrices.length;i++){
       matrices[i]=mix(mix(a[i],b[i],frac),mix(c[i],d[i],frac),das)
     }
     const M=matrices;
     for(const mesh of sleeve.children){
       const {rest,normal:n,binding:B}=mesh.userData;
       const {position,normal}=mesh.geometry.attributes,p=position.array;
       for(let i=0,j=0;i<rest.length;i+=3,j+=5){
         const a=B[j],f=B[j+1],u=1-f,b=a+12;
         const x=rest[i]*side,y=rest[i+1],z=rest[i+2];
         const ax=M[a]*x+M[a+1]*y+M[a+2]*z+M[a+3],
               ay=M[a+4]*x+M[a+5]*y+M[a+6]*z+M[a+7],
               az=M[a+8]*x+M[a+9]*y+M[a+10]*z+M[a+11];
         const dx=M[b]*x+M[b+1]*y+M[b+2]*z+M[b+3]-ax,
               dy=M[b+4]*x+M[b+5]*y+M[b+6]*z+M[b+7]-ay,
               dz=M[b+8]*x+M[b+9]*y+M[b+10]*z+M[b+11]-az;
         p[i]=side*(ax+dx*f);p[i+1]=ay+dy*f;p[i+2]=az+dz*f;
         // J = interpolated rotation + (new delta) x (gradient of binding).
         // The cofactor matrix works directly on the original signed normals.
         const gx=B[j+2],gy=B[j+3],gz=B[j+4];
         const aa=u*M[a]+f*M[b]+dx*gx,ab=u*M[a+1]+f*M[b+1]+dx*gy,ac=u*M[a+2]+f*M[b+2]+dx*gz;
         const ba=u*M[a+4]+f*M[b+4]+dy*gx,bb=u*M[a+5]+f*M[b+5]+dy*gy,bc=u*M[a+6]+f*M[b+6]+dy*gz;
         const ca=u*M[a+8]+f*M[b+8]+dz*gx,cb=u*M[a+9]+f*M[b+9]+dz*gy,cc=u*M[a+10]+f*M[b+10]+dz*gz;
         const i0=n[i]*side,i1=n[i+1],i2=n[i+2];
         const nx=(bb*cc-bc*cb)*i0+(bc*ca-ba*cc)*i1+(ba*cb-bb*ca)*i2;
         const ny=(ac*cb-ab*cc)*i0+(aa*cc-ac*ca)*i1+(ab*ca-aa*cb)*i2;
         const nz=(ab*bc-ac*bb)*i0+(ba*ac-aa*bc)*i1+(aa*bb-ab*ba)*i2;
         const scale=1/Math.sqrt(Math.max(.00001,nx*nx+ny*ny+nz*nz));
         normal.setXYZ(i/3,nx*scale*side,ny*scale,nz*scale)
       }
       position.needsUpdate=normal.needsUpdate=true
     }
   }
 }
 const lamps=Array.from({length:15},(_,i)=>nodes['Rev'+String(i).padStart(2,'0')]);
 let lastTurn=Infinity,lastLevel=-1,lastDAS=-1,previousGear=1,shiftL=1,shiftR=1;
 // Take up the lever before the stop, dwell at full travel, then follow
 // the return spring. Simulation time keeps the stroke independent of FPS.
 function pullAt(age){
   return smooth(0,.031,age)*(1-smooth(.049,.146,age))
 }
 for(const [node,part] of getLevel(0)){
   if(/^(Chassis|King|Spin|Rotor)/.test(node.name))mirrorParts.set(part.name,part.geometry)
 }
 function update(dt,s,t){
   const {das=0,drs=0}=s;
   const viewing=options.inspect,fp=!viewing&&options.view===1;
   if(launchPaint)launchPaint.value=viewing&&options.studio?1:0;
   const dist=camera.position.distanceTo(root.position);
   // At driving distance the middle mesh still has the recessed tyre
   // gauges. Reserve the dense stitching and machined surfaces for inspection.
   const remote=options.view===2&&dist>(active===0?15:19);
   // The demonstration starts moving on the next physics step. Loading a
   // full inspection mesh for that one stationary frame stalls the launch.
   const level=viewing||!s.started&&fp&&!options.watch?2:remote||s.started&&quality===0&&!fp&&!s.pit.lane?0:1;
   setDetail(level);
   nodes.Pilot.visible=nodes.Gloves.visible=!viewing;nodes.SuitTorso.visible=!fp;
   nodes.PedalL.rotation.x=-.061*s.brake;nodes.PedalR.rotation.x=-.079*s.throttle;
   nodes.AnkleL.rotation.x=-.178*s.brake;nodes.AnkleR.rotation.x=-.16*s.throttle;
   if(previousGear!==s.gear&&s.started&&s.gear>0&&previousGear>0){
     if(s.gear>previousGear)shiftR=0;else shiftL=0
   }
   previousGear=s.gear;
   if(!s.started)shiftL=shiftR=1;
   shiftL=Math.min(1,shiftL+dt);shiftR=Math.min(1,shiftR+dt);
   for(const side of ['L','R']){
     const right=side==='R',k=right?1:-1,pull=pullAt(right?shiftR:shiftL);
     nodes['Paddle'+side].rotation.y=-k*.23*pull;
     nodes['Index'+side].rotation.y=k*.15*pull;
     nodes['Thumb'+side].rotation.z=k*(right?.085*drs:-.069*das);
     const press=right?drs:das;
     for(const glove of nodes['Hand'+side].children){
       const a=glove.morphTargetInfluences;
       a[0]=pull;a[1]=4*pull*(1-pull);
       a[2]=press;a[3]=4*press*(1-press)
     }
   }
   if(!mp)nodes.DRSButton.position.z=.026-.00123*Math.max(0,(drs-.72)/.28);
   // Keep the plank clear of the road under braking and through kerbs.
   body.rotation.x=clamp(s.pitch,-.014,.013);body.rotation.z=clamp(s.roll,-.021,.021);
   body.position.y=clamp(s.heave,-.018,.027);
   if(rb){
     // Contact envelope for the RB20 plank and floor edge. The wheel
     // pivots and the contact shadow stay in the road frame.
     const roll=Math.abs(body.rotation.z),pitch=body.rotation.x;
     body.position.y=Math.max(body.position.y,.112*roll+Math.max(2.05*pitch,-1.45*pitch)-.030,
        .805*roll+1.26*Math.abs(pitch)-.039,.999*roll-2.96*pitch-.061)
   }
   if(mp){
     const r=Math.abs(body.rotation.z),a=body.rotation.x;
     body.position.y=Math.max(body.position.y,.132*r+Math.max(1.48*a,-1.26*a)-.026,.704*r+1.38*Math.abs(a)-.059);
   }else{
   nodes.DRS.rotation.x=drs*(rb?.356:.686);
   // Pin on the rotating clevis, measured from the fixed cylinder mount.
   const sn=Math.sin(nodes.DRS.rotation.x),cs=Math.cos(nodes.DRS.rotation.x);
   const dy=.048*(1-cs)+.076*sn,dz=(rb?.238:.168)-.048*sn-.076*cs;
   nodes.Ram.rotation.x=-Math.atan2(dy,dz);
   nodes.Ram.scale.z=Math.hypot(dy,dz)/(rb?.162:.092);
   }
   // Progressive rack: quick corrections around neutral, limited wrist
   // travel in the slowest hairpin. The physics still steers the uprights.
   rack.rotation.z=-1.4*Math.atan(6.57*s.steer);
   rack.position.z=rackRest.z+.027*das;
   rack.position.y=rackRest.y+.004*das;
   if((Math.abs(lastTurn-s.steer)>.0001||level!==lastLevel||lastDAS!==das)&&!viewing){
     suit();lastTurn=s.steer;lastLevel=level;lastDAS=das
   }
   sprung.makeRotationFromQuaternion(body.quaternion).setPosition(body.position);
   const steer=Math.tan(s.steer);
   for(const w of wheels){
     const x=w.pivot.position.x,angle=w.front?Math.atan(steer/(1-x*steer/wheelbase))+Math.sign(x)*(rb||mp?.0035:.0052*(1-das)):0;
     if(mp||launchPaint)w.pivot.rotation.order='YXZ';
     w.pivot.rotation.y=-angle;
     if(mp||launchPaint)w.pivot.rotation.z=w.patch.camber.value;
     const roll=(s.speed-s.yawRate*x)/Math.cos(angle)*(w.front?1:(1-s.handbrake)*(1+.13*s.wheelspin));
     const damp=s.surface==='road'?smooth(.25,.93,tireMoisture(s,x,-w.pivot.position.z)):0;
     w.patch.angular.value=s.started&&!viewing?Math.min(2.12,Math.abs(roll)*.0078/contact.r):0;
     w.patch.film.value=s.started?mix(w.patch.film.value,damp,1-Math.exp(-dt*(damp>w.patch.film.value?16:2.35))):0;
     w.spin.rotation.x=s.started?(w.spin.rotation.x-dt*roll/contact.r)%(2*Math.PI):0;
     if(w.rotor)w.rotor.rotation.x=w.spin.rotation.x;
     const lateral=clamp(-Math.sign(x)*s.roll*49,-1,1);
     const transfer=clamp((w.front?-1:1)*s.pitch*61,-1,1);
     const mass=(mp?.006:rb?.0068:.00865)+(w.front?0:.00062);
     const load=mass+.0024*lateral+.00145*transfer+.0031*Math.min(1,(s.speed/78)**2);
     const squash=load*(1-smooth(.0,.012,serviceLift(s)));
     w.pivot.position.y=contact.r-squash;
     w.patch.hub.value.set(Math.cos(w.spin.rotation.x),Math.sin(w.spin.rotation.x),squash,contact.r);
     links(w)
   }
   helmet.rotation.z=clamp(-s.yawRate*.089,-.083,.083);helmet.rotation.y=-s.steer*.36;
   helmet.rotation.x=.045*s.brake+.004*Math.sin(t*24);
   materials.Rain.emissiveIntensity=viewing?.37:s.brake>.13?3.5:1.1+.9*Math.cos(t*15);
   if(!s.started)materials.Brake.emissiveIntensity=0;
   else materials.Brake.emissiveIntensity+=(s.brake*smooth(14,64,s.speed)*1.28-materials.Brake.emissiveIntensity)*(1-Math.exp(-dt*2));
   lamps.forEach((g,i)=>g.visible=viewing||s.rpm>=(mp?15300+i*248:9900+i*196));
   if(fp||viewing)dash(s,t)
 }
 // Same pair of render targets across LOD changes. Each glass is a dedicated
 // pivot; putting the feed on the mesh keeps the body reflection pass intact.
 const screens=[nodes.MirrorL,nodes.MirrorR].map((g,i)=>({
    g,side:i?1:-1,rt:new T.WebGLRenderTarget(256,100,{type:hdr,depthBuffer:true})
 }));
 for(const m of screens){
   const tex=m.rt.texture;tex.repeat.set(-1,-1);tex.offset.set(1,1);
   m.feed=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,toneMapped:false})
 }
 const back=new T.PerspectiveCamera(26,2.6,.07,1450),target=vec();
 let refresh=0;
 function mirrors(show,force,cycle=2){
   // At the normal head position one or both glasses can be beyond the
   // screen edge. Never render a feed the driver can't see. When looking
   // sideways the newly visible glass must have a current image immediately.
   let visible=0,enter=0;
   for(let i=0;i<screens.length;i++){
     const m=screens[i],glass=m.g.children[0];
     glass.material=show?m.feed:materials.Glass;
     const seen=show&&visibleMirror(glass);
     if(seen)visible|=1<<i;
     if(seen&&!m.onScreen)enter|=1<<i;
     m.onScreen=seen
   }
   if(!visible)return;
   let requested=force?visible:enter;
   if(!requested){
     if(cycle===3?frame%3!==2:frame%(quality?2:4))return;
     requested=visible===3?1<<(refresh++%2):visible
   }
   const old=renderer.shadowMap.needsUpdate;
   renderer.shadowMap.needsUpdate=false;
   for(const m of screens)m.g.visible=false;
   body.updateWorldMatrix(true,false);
   const matrix=body.matrixWorld;
   reflectionDetail(true);
   for(let i=0;i<2;i++){
     if(!(requested&(1<<i)))continue;
     const {side,rt}=screens[i];
     back.position.set(side*(mp?.424:launchPaint?.597:.462),mp?.706:.69,mp?-.653:-.794).applyMatrix4(matrix);
     target.set(side*3.26,.351,5.25).applyMatrix4(matrix);
     back.up.set(0,1,0).transformDirection(matrix);back.lookAt(target);
     renderer.setRenderTarget(rt);renderer.render(scene,back)
   }
   reflectionDetail(false);
   renderer.setRenderTarget(null);
   for(const m of screens)m.g.visible=true;
   renderer.shadowMap.needsUpdate=old
 }
 // Independent joints share the trackside LOD and paint. There is one
 // player probe and one pair of live mirrors, even in a one-make race.
 function opponent(){
   const rig={};
   for(const [name,[owner,pos]] of Object.entries(data.groups)){
     const part=rig[name]=new T.Group();part.name=name;part.position.fromArray(pos);
     if(owner)rig[owner].add(part)
   }
   const rain=materials.Rain.clone();
   for(const [joint,mesh] of getLevel(0)){
     if(/^(Rev|LCD|Pedal|Ankle|Index|Thumb)/.test(joint.name))continue;
     const material=mesh.material===materials.Rain?rain:
       mesh.unloadedRubber||spareFinish.get(mesh.material)||mesh.material;
     const part=new T.Mesh(mesh.geometry,material);
     part.name=mesh.name;part.receiveShadow=true;
     part.castShadow=mesh.castShadow&&/^(Chassis|Spin|Helmet|DRS)/.test(joint.name);
     rig[joint.name].add(part)
   }
   rig[model].add(ao.clone());
   const tyres=['FL','FR','RL','RR'].map(tag=>({
     hub:rig['King'+tag],spin:rig['Spin'+tag],rotor:rig['Rotor'+tag],front:tag[0]==='F'
   }));
   function move(dt,p){
     rig.Chassis.rotation.set(p.pitch,0,p.roll);rig.Chassis.position.y=p.heave;
     rig.Rack.rotation.z=-1.4*Math.atan(6.57*p.steer);
     rig.Helmet.rotation.set(.04*p.brake,-.36*p.steer,clamp(-p.yawRate*.09,-.09,.09));
     if(!mp)rig.DRS.rotation.x=p.drs*(rb?.356:.686);
     rain.emissiveIntensity=p.brake>.12?3.8:1;
     for(const w of tyres){
       const x=w.hub.position.x,t=Math.tan(p.steer);
       w.hub.rotation.y=w.front?-Math.atan(t/(1-x*t/wheelbase)):0;
       w.hub.position.y=contact.r;
       const roll=(p.speed-x*p.yawRate)*(p.lockup&&w.front?0:1);
       w.spin.rotation.x=(w.spin.rotation.x-dt*roll/contact.r)%(2*Math.PI);
       if(w.rotor)w.rotor.rotation.x=w.spin.rotation.x
     }
   }
   return {root:rig[model],update:move}
 }
 // Build independent, poseable copies of the existing glove/arm rig for
 // imported cars. Shared surfaces are read-only. Sleeve vertices are not.
 function driverKit(tub,control,remote){
   const kit={},layer=new T.Group(),pivot=new T.Group(),size=.852;
   tub.add(layer);control.add(pivot);pivot.scale.setScalar(size);layer.scale.setScalar(size);
   layer.position.copy(control.position).addScaledVector(rackRest,-size);
   for(const key of ['Pilot','Helmet','SuitTorso','SleeveL','SleeveR','Gloves','HandL','HandR']){
     const [owner,loc]=data.groups[key],g=kit[key]=new T.Group();g.name=key;g.position.fromArray(loc);
     (key==='Pilot'?layer:key==='Gloves'?pivot:kit[owner]).add(g)
   }
   kit.Helmet.position.y+=.044;kit.Helmet.position.z+=.079;kit.Helmet.scale.setScalar(1.09);
   const paints=palette(false);const rgb=paints.image.data;
   data.plain.forEach((id,i)=>{
     const c=/^(Sun|Teal|Signal|Lime|Amber)$/.test(id)?[249,59,12]:
       /^(White|Aluminium|Steel|Graphite)$/.test(id)?[210,208,204]:
       /^(Violet|Blue|Cobalt|Oxblood)$/.test(id)?[156,160,165]:[23,26,30];
     rgb.set(c,4*i)
   });
   const shell=new T.MeshStandardMaterial({map:paints,side:T.DoubleSide,metalness:.33,roughness:.31});
   const cloth=new T.MeshStandardMaterial({color:0x222327,roughness:.74,side:T.DoubleSide,normalMap:images.Nomex1_N});
   const glove=new T.MeshStandardMaterial({color:0x37393f,roughness:.64,side:T.DoubleSide,normalMap:images.Glove1_N});
   const lens=new T.MeshPhysicalMaterial({color:0x412820,metalness:.79,roughness:.159,clearcoat:.42,side:T.DoubleSide});
   for(const [node,m] of getLevel(remote?0:1)){
     const name=node.name;
     if(!kit[name]||remote&&!['Helmet','Pilot','SuitTorso'].includes(name)||m.material===materials.Markings)continue;
     const sleeve=name.startsWith('Sleeve');
     const copy=new T.Mesh(sleeve?m.geometry.clone():m.geometry,
       name.startsWith('Hand')?glove:m.material===materials.Palette?shell:m.material===materials.Visor?lens:cloth);
     if(sleeve)copy.userData=m.userData;
     copy.name='Audi · '+name;copy.receiveShadow=true;copy.castShadow=!remote;
     kit[name].add(copy)
   }
   let prev=Infinity,gear=1,age=1,right=true;
   function pose(dt,s,fp,inspect){
     layer.visible=pivot.visible=!inspect;
     kit.Helmet.visible=kit.SuitTorso.visible=!fp;
     kit.Helmet.rotation.set(.038*s.brake,-.31*s.steer,clamp(-s.yawRate*.08,-.09,.09));
     if(remote||inspect)return;
     if(Math.abs(prev-control.rotation.z)>.0005){suit(kit,control);prev=control.rotation.z}
     if(s.gear!==gear){age=0;right=s.gear>gear;gear=s.gear}
     age+=dt;
     for(const hand of ['L','R'])for(const mesh of kit['Hand'+hand].children){
       const a=mesh.morphTargetInfluences;if(!a)continue;
       const v=right===(hand==='R')?pullAt(age):0;
       a[0]=v;a[1]=4*v*(1-v);a[2]=hand==='R'?s.drs:0;a[3]=4*a[2]*(1-a[2])
     }
   }
   return {pose}
 }
 return {root,body,helmet,update,mirrors,opponent,driverKit,reflectionDetail,reflect:plated?.capture,studioLight:plated?.studio}
}
