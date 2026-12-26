// Trace the wing from each polished side plate in chassis coordinates.
// The normal and eye vector come from the moving camera, the hit surface and
// its UVs/normals from the exported wing. Misses retain the local environment probe.
function makeMP421WingMirror(body,data,images){
 const source=data.wingTrace;
 if(!source)return null;
 const blob=atob(source.values),bytes=new Uint8Array(blob.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=blob.charCodeAt(i);
 const accel=new THREE.DataTexture(new Float32Array(bytes.buffer),source.width,source.height,THREE.RGBAFormat,THREE.FloatType);
 accel.name='MP4-21 • front flap triangle bounds and UVs';
 accel.generateMipmaps=false;accel.magFilter=accel.minFilter=THREE.NearestFilter;
 accel.needsUpdate=true;
 const worldToWing={value:new THREE.Matrix4()};
 const wingPalette={value:null},fine={value:false},inspect={value:false},signal=data.plain.indexOf('Signal');
 const keys=source.surfaces||['Markings','Signal','Ruby','Satin','Titanium','Enamel','Silver','Nickel','Carbon','Nose','WingMirror'];
 const surfaces=keys.map(key=>{
   const [rgb]=data.materials[key];
   return new THREE.Color((rgb[0]<<16)|(rgb[1]<<8)|rgb[2])
 });
 delete source.values;
 function update(){
    // Use the exact same colour texel that is sampled by the middle flap.
    // The palette becomes available after the first LOD is attached.
    wingPalette.value??=body.getObjectByName('Chassis · Palette')?.material.map;
    inspect.value=!!options.inspect;
    // Keep the primary reflection and occluders active throughout an
    // orbit. Extra subpixel rays are only needed once the view settles.
    fine.value=inspect.value&&!inspection.wingInMotion?.();
    body.updateWorldMatrix(true,false);
    worldToWing.value.copy(body.matrixWorld).invert();
 }
 function bind(shader){
   Object.assign(shader.uniforms,{wingTree:{value:accel},wingArtwork:{value:images.Markings},worldToWing,
      wingPalette,wingFine:fine,wingInspect:inspect,wingNose:{value:images.Nose},wingSignal:{value:signal},wingWeave:{value:images.Carbon},
      wingNodeCount:{value:source.count},wingPaint:{value:surfaces}});
   shader.vertexShader='varying vec3 fencePoint;\n'+shader.vertexShader.replace('#include <begin_vertex>',
     '#include <begin_vertex>\n fencePoint=position;');
   shader.fragmentShader=`
      #define MP421_WING_MIRROR
      varying vec3 fencePoint;
      uniform mat4 worldToWing;
      uniform highp sampler2D wingTree;
      uniform sampler2D wingArtwork;
      uniform int wingNodeCount;
      uniform vec3 wingPaint[11];
      uniform bool wingFine,wingInspect;
      uniform sampler2D wingPalette,wingWeave,wingNose;
      uniform int wingSignal;
      vec3 wingNormal(vec2 p){
         vec3 n=vec3(p,1.-abs(p.x)-abs(p.y));
         n.xy+=mix(vec2(1.),vec2(-1.),greaterThanEqual(n.xy,vec2(0.)))*max(0.,-n.z);
         return normalize(n);
      }
      vec4 wingTexel(int i) {
         int width=textureSize(wingTree,0).x;
         return texelFetch(wingTree,ivec2(i%width,i/width),0);
      }
      int wingRay(vec3 p,vec3 ray,out vec2 hitUV,out vec3 hitNormal,out float nearest){
         int node=0,finish=0;
         vec3 hitU=vec3(0.),hitV=vec3(0.),bary=vec3(0.);
         nearest=1.24;
         hitUV=vec2(0.);hitNormal=vec3(0.,1.,0.);
         vec3 inv=1./mix(ray,vec3(1.e-8),lessThan(abs(ray),vec3(1.e-8)));
         // A missed node jumps to the first node outside its entire branch.
         for(int iteration=0;iteration<320;iteration++){
           if(node>=wingNodeCount)break;
           vec4 a=wingTexel(2*node),b=wingTexel(2*node+1);
           vec3 d0=(a.xyz-p)*inv,d1=(b.xyz-p)*inv;
           vec3 lo=min(d0,d1),hi=max(d0,d1);
           if(max(max(lo.x,lo.y),max(lo.z,.00009))>min(min(hi.x,hi.y),min(hi.z,nearest))){
             node=int(a.w);continue;
           }
           node++;
           int leaf=int(b.w)-1;
           if(leaf<0)continue;
           int address=wingNodeCount*2+(leaf/4)*4;
           for(int i=0;i<4;i++){
             if(i>leaf%4)break;
             int k=address+i*4;
             vec4 v0=wingTexel(k),v1=wingTexel(k+1),v2=wingTexel(k+2);
             vec3 edge1=v1.xyz-v0.xyz,edge2=v2.xyz-v0.xyz;
             vec3 h=cross(ray,edge2),q=p-v0.xyz;
             float det=dot(edge1,h);
             if(abs(det)<1.e-11)continue;
             float u=dot(q,h)/det;
             if(u<-.00003||u>1.00003)continue;
             vec3 r=cross(q,edge1);
             float v=dot(ray,r)/det;
             if(v<-.00003||u+v>1.00003)continue;
             float t=dot(edge2,r)/det;
             if(t<=.00009||t>=nearest)continue;
             vec4 fourth=wingTexel(k+3);
             bary=vec3(1.-u-v,u,v);
             nearest=t;finish=int(fourth.w);
             hitU=vec3(v0.w,v1.w,v2.w);hitV=fourth.xyz;
             hitNormal=normalize(cross(edge1,edge2));
           }
         }
         if(finish==1||finish==9||finish==10){
            hitUV=vec2(dot(bary,hitU),dot(bary,hitV));
         }else if(finish!=0){
            hitNormal=normalize(bary.x*wingNormal(vec2(hitU.x,hitV.x))+
                                bary.y*wingNormal(vec2(hitU.y,hitV.y))+
                                bary.z*wingNormal(vec2(hitU.z,hitV.z)));
         }
         return finish;
      }
      vec3 wingInk(int id,vec2 uv,float lod){
         if(id==1)return textureLod(wingArtwork,uv,lod).rgb;
         if(id==2)return texelFetch(wingPalette,ivec2(wingSignal,0),0).rgb;
         if(id==9)return textureLod(wingWeave,uv,2.6).rgb;
         if(id==10)return textureLod(wingNose,uv,lod+.85).rgb;
         return wingPaint[id-1];
      }
      vec3 wingLight(int id,vec2 uv,vec3 n,float t,vec3 eye,vec3 point,
                     samplerCube room,float studio,float lod){
         vec3 ink=wingInk(id,uv,lod);
         vec3 secondary=reflect(eye,n);
         vec3 bounce=secondary*mat3(worldToWing);
         vec3 sky=textureLod(room,bounce,2.45).rgb;
         float lit=.44+.56*max(.0,n.y);
         vec3 light=ink*lit*mix(1.29,.812,studio)+min(sky,vec3(2.25))*.026;
         if(id==2){
           // A glossy highlight on the red flap also appears in its
           // reflection. Use the actual smoothly interpolated foil normal.
           float grazing=1.-clamp(abs(dot(n,eye)),0.,1.);
           float lacquer=.023+.078*pow(grazing,4.);
           light=ink*lit*mix(1.16,.715,studio)+min(sky,vec3(4.8))*lacquer;
         }else if(id==7||id==8||id==11){
           // Silver mounting strip, shaded nickel mainplane and pylons.
           bool nickel=id==8;
           float under=nickel?.238:id==7?.34:.46;
           light=(vec3(nickel?.055:.036)+min(sky,vec3(1.65))*under)*ink;
           if(nickel&&wingInspect){
             // A second reflection can see the pressure face beneath
             // the flap through the gap. No car-colour overlay is used.
             vec3 p=point+t*eye+.00024*secondary,sn;
             vec2 suv;float st;
             int next=wingRay(p,secondary,suv,sn,st);
             if(next>0&&next!=8&&st<.45){
               vec3 reflected=wingInk(next,suv,3.2);
               light=mix(light,(vec3(.057)+.40*reflected)*ink,.54);
             }
           }
         }else if(id==4||id==6||id==9){
           light=ink*.64+min(sky,vec3(1.5))*.018;
         }else if(id==10){
           float isMetal=1.-smoothstep(.14,.33,ink.r-ink.g);
           light=mix(light,ink*(vec3(.043)+min(sky,vec3(1.5))*.43),isMetal);
         }
         return light;
      }
    `+shader.fragmentShader.replace('// MP421 local mirror contribution',`
         vec3 eyeRay=normalize(mat3(worldToWing)*dir);
         vec3 hitN;vec2 hitUV;float hitT;
         int surface=wingRay(fencePoint,eyeRay,hitUV,hitN,hitT);
         vec2 du=dFdx(hitUV),dv=dFdy(hitUV);
         vec3 dpdx=dFdx(fencePoint),dpdy=dFdy(fencePoint);
         vec3 drdx=dFdx(eyeRay),drdy=dFdy(eyeRay);
         float lod=clamp(log2(max(.00025,max(length(du),length(dv)))*4096.)-.32,0.,3.8);
         vec3 total=vec3(0.);
         float coverage=0.;
         // The driving cameras use one ray. At inspection distances
         // sample the footprint of the mirror and its narrow gloss cone.
         bool closeView=wingFine&&abs(fencePoint.x)>.4&&fencePoint.z< -2.385;
         vec3 axis=normalize(cross(eyeRay,vec3(0.,1.,.001)));
         vec3 crossAxis=cross(eyeRay,axis);
         for(int pick=0;pick<4;pick++){
           vec3 launch=fencePoint,ray=eyeRay;
           if(pick>0){
             if(!closeView)break;
             vec2 q=pick==1?vec2(-.38,-.27):pick==2?vec2(.416,-.203):vec2(-.036,.473);
             launch+=q.x*dpdx+q.y*dpdy;
             ray=normalize(ray+q.x*drdx+q.y*drdy+.007*(q.x*axis+q.y*crossAxis));
             surface=wingRay(launch,ray,hitUV,hitN,hitT);
           }
           if(surface!=0){
             total+=wingLight(surface,hitUV,hitN,hitT,ray,launch,roadLight,studioLevel,lod);
             coverage+=1.;
           }
         }
         if(coverage>0.){
           float weight=coverage*(closeView?.25:1.);
           reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,
              (total/coverage)*material.specularColor,.991*weight);
           reflectedLight.directSpecular*=1.-.974*weight;
           #ifdef USE_CLEARCOAT
             clearcoatSpecularDirect*=1.-.9*weight;
             clearcoatSpecularIndirect*=1.-.8*weight;
           #endif
         }
    `);
 }
 return {bind,update};
}
