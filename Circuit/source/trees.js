// The play build contains only quantized geometry and material maps. Generation
// of the scans, curved trees and orthographic projections lives in botany/.
function woodlandLibrary(){
 const source=document.getElementById('vd-woodland'),text=source.textContent;
 source.textContent='';
 const a=Uint8Array.fromBase64?Uint8Array.fromBase64(text):Uint8Array.from(atob(text),c=>c.charCodeAt(0));
 const data=a.buffer,size=new DataView(data).getUint32(0,true);
 const header=JSON.parse(new TextDecoder().decode(a.subarray(4,4+size)));
 if(header.version!==2)throw Error('Unknown woodland format');
 function decode({offset,n,t,split,barkCount}){
   const g=new THREE.BufferGeometry(),start=4+size+size%2+offset;
   const P=new Int16Array(data,start,n*3),N=new Int8Array(data,start+n*6,n*3);
   const col=new Uint8Array(data,start+n*9,3*n),uv=new Int16Array(data,start+12*n,n*2);
   g.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(P,x=>x/20000),3));
   g.setAttribute('normal',new THREE.BufferAttribute(N,3,true));
   g.setAttribute('color',new THREE.BufferAttribute(Float32Array.from(col,x=>x/100),3));
   g.setAttribute('uv',new THREE.BufferAttribute(Float32Array.from(uv,(v,i)=>v/(i<2*barkCount?1024:29000)),2));
   g.setIndex(new THREE.BufferAttribute(new Uint16Array(data,start+16*n,t),1));
   if(split>0&&split<t){g.addGroup(0,split,0);g.addGroup(split,t-split,1)}
   return g
 }
 return header.details.map(d=>({...d,levels:d.levels.map(decode)}))
}
function makeNature() {
  // State of the original verge sampler at the first meadow tuft. New growth
  // uses separate streams to preserve the course survey and sight lines.
  const r=rng(4184091445),tau=Math.PI*2,sin=Math.sin,cos=Math.cos,mix=(a,b)=>a+r()*(b-a);
  const V=(x,y,z)=>new THREE.Vector3(x,y,z),C=h=>new THREE.Color(h);
  const mainEye={value:1},wind={value:0},grassReach={value:69},forestReach={value:979};
  const plants=woodlandLibrary(),whiteUV=[.5,.5];
  const byKind=Array.from({length:9},(_,kind)=>plants.flatMap((d,i)=>d.kind===kind?[i]:[]));
  const materials=new Map(),buffers=[];
  function builder(){
    const xyz=[],norm=[],uv=[],rgb=[],ix=[];
    return {
      vertex(p,n,c,u=whiteUV){
        xyz.push(p.x,p.y,p.z);norm.push(n.x,n.y,n.z);rgb.push(c.r,c.g,c.b);
        uv.push(u[0],1-u[1]);return xyz.length/3-1
      },
      tri(...v){ix.push(...v)},
      mesh(){
        const g=new THREE.BufferGeometry();
        for(const [k,v] of Object.entries({position:xyz,normal:norm,color:rgb,uv}))
          g.setAttribute(k,new THREE.Float32BufferAttribute(v,k==='uv'?2:3));
        g.setIndex(ix);return g
      }
    }
  }
  // The root is fixed. Use a world-space gust field for all instanced tree
  // azimuths and preserve the same branch motion in the sun's depth pass.
  const gust=`
     vec3 origin=instanceMatrix[3].xyz;
     float H=instanceMatrix[1].y;
     float wave=sin(dot(origin.xz,vec2(.177,.089))+gustTime*1.57)
       +.32*sin(dot(origin.xz,vec2(-.15,.33))+gustTime*2.34+position.y*6.);
     vec2 breeze=vec2(.91,.414);
     vec2 localWind=vec2(dot(breeze,instanceMatrix[0].xz),dot(breeze,instanceMatrix[2].xz))/max(.001,length(instanceMatrix[0].xz));
     float q=max(0.,position.y-.064);
     transformed.xz+=localWind*wave*q*q*mix(.014,.0038,smoothstep(.6,7.,H));
  `;
  const distanceGL=`
     attribute vec3 lodDistance;
     varying vec3 treeBlend;
     uniform float forestReach,mainEye;
  `;
  const distantView=`
    vec2 delta=cameraPosition.xz-origin.xz;
    vec2 localView=normalize(vec2(dot(delta,instanceMatrix[0].xz),dot(delta,instanceMatrix[2].xz))+vec2(.00001));
    transformed.xz=vec2(localView.y,-localView.x)*position.x;
    float bearing=atan(localView.x,localView.y)*1.27323954+8.;
    float base=floor(bearing);
    vec2 originUV=vec2(mod(lodDistance.z,2.)*4.,7.-floor(.5*lodDistance.z));
    vec2 st=uv;
    float flipA=step(4.,mod(base,8.)),flipB=step(4.,mod(base+1.,8.));
    vec2 uvA=(originUV+vec2(mod(base,4.)+mix(st.x,1.-st.x,flipA),st.y))*.125;
    vec2 uvB=(originUV+vec2(mod(base+1.,4.)+mix(st.x,1.-st.x,flipB),st.y))*.125;
    atlasPair=vec4(uvA,uvB);
    viewWeight=smoothstep(.14,.86,fract(bearing));
    mirrorSign=vec2(1.-2.*flipA,1.-2.*flipB);
    faceView=normalize(delta+vec2(.0001));
  `;
  const farInputs=`
    varying vec4 atlasPair;
    varying vec2 mirrorSign,faceView;
    varying float viewWeight;
  `;
  const flex=type=>type==='blade'?`
     vec2 coord=instanceMatrix[3].xz+position.xz;
     float gust=sin(dot(coord,vec2(.37,.15))+gustTime*1.82)+.33*sin(1.9*coord.y+gustTime*3.4);
     transformed.xz+=max(0.,position.y)*vec2(.186,.069)*gust;
     transformed.y-=max(.0,transformed.y+.055)*smoothstep(grassReach-17.,grassReach-5.,distance(cameraPosition.xz,instanceMatrix[3].xz));
  `:type==='stump'?'':gust+(type==='distant'?distantView:type==='canopy'?`
     float tip=smoothstep(.08,.96,fract(uv.y*4.));
     float flutter=sin(gustTime*3.7+dot(position.xz,vec2(22.,31.))+origin.z*.459);
     transformed.xz+=localWind*tip*flutter*.00157;
     transformed.y+=tip*flutter*.0018;
  `:'');
  function treeMaterial(type,tag,level){
    const uid=type+'-'+tag+'-'+level;
    if(materials.has(uid))return materials.get(uid);
    const bark=type==='bark'||type==='stump',fern=type==='fern',blade=type==='blade',far=type==='distant',near=level===0;
    const relief=!blade&&near&&type!=='canopy';
    const mat=new THREE.MeshLambertMaterial({
      vertexColors:true,map:scans[tag]||null,side:THREE.DoubleSide,shadowSide:THREE.DoubleSide,
      alphaTest:bark||blade?0:far?.29:fern?.414:.375,
      normalMap:relief?scans[tag+'N']:null,normalScale:new THREE.Vector2(fern?.506:.773,fern?.506:.773)
    });
    mat.name='Forest / '+uid;
    mat.customProgramCacheKey=()=>type+'-forest-'+level;
    mat.onBeforeCompile=sh=>{
      Object.assign(sh.uniforms,{mainEye,forestReach,gustTime:wind,grassReach,leafSun:{value:sunDir}});
      const input=far?farInputs:'';
      const levels=blade?'':distanceGL;
      const vars=blade?'':'varying vec3 treeBlend;';
      const stage=blade?'':`
        float dist=distance(cameraPosition.xz,instanceMatrix[3].xz);
        float entering=smoothstep(lodDistance.x-3.8,lodDistance.x+3.8,dist);
        float leaving=smoothstep(lodDistance.y-3.8,lodDistance.y+3.8,dist);
        treeBlend=vec3(mix(1.,entering,mainEye),leaving,dist);
      `;
      sh.vertexShader=input+levels+'uniform float gustTime,grassReach;\n'+sh.vertexShader
        .replace('#include <begin_vertex>','#include <begin_vertex>\n'+flex(type)+stage);
      sh.fragmentShader=input+vars+'uniform vec3 leafSun; uniform float forestReach;\n'+sh.fragmentShader;
      if(!blade){
        sh.fragmentShader=sh.fragmentShader.replace('#include <alphatest_fragment>',`
          #include <alphatest_fragment>
          float screenDoor=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
          if(screenDoor>=treeBlend.x || screenDoor<treeBlend.y)discard;
          ${far?'if(screenDoor>1.-smoothstep(forestReach-123.,forestReach-6.,treeBlend.z))discard;':''}`)
      }
      if(far){
        scanUniforms(sh,'woodlandN');
        sh.fragmentShader='uniform sampler2D woodlandNTex;\n'+sh.fragmentShader
          .replace('#include <map_fragment>',`
            vec4 sideA=texture2D(map,atlasPair.xy),sideB=texture2D(map,atlasPair.zw);
            vec2 contrib=vec2((1.-viewWeight)*sideA.a,viewWeight*sideB.a);
            float coverage=contrib.x+contrib.y;
            contrib/=max(.001,coverage);
            diffuseColor*=vec4(sideA.rgb*contrib.x+sideB.rgb*contrib.y,coverage);
          `)
          .replace('#include <normal_fragment_maps>',`
            vec3 a=texture2D(woodlandNTex,atlasPair.xy).xyz*2.-1.;
            vec3 b=texture2D(woodlandNTex,atlasPair.zw).xyz*2.-1.;
            a.xz*=mirrorSign.x;b.xz*=mirrorSign.y;
            vec3 n=normalize(a*contrib.x+b*contrib.y+vec3(.0,.18,.172));
            vec2 world=vec2(faceView.y,-faceView.x)*n.x+faceView*n.z;
            normal=mat3(viewMatrix)*vec3(world.x,n.y,world.y);
          `);
      }else if(!bark){
        sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal*=faceDirection;');
        if(near&&type==='canopy'){
          scanUniforms(sh,'spraysN');
          sh.fragmentShader='uniform sampler2D spraysNTex;\n'+sh.fragmentShader.replace('#include <normal_fragment_maps>',`
            vec2 n=texture2D(spraysNTex,vMapUv).rg*2.-1.;
            vec3 v=normalize(mat3(viewMatrix)*vec3(.882,.17,-.413));
            vec3 t=normalize(cross(normal,v)+.0001);
            normal=normalize(normal+.47*(n.x*t+n.y*cross(normal,t)));
          `)
        }
      }
      // Wrap the soft skylight on the underside. A small forward-scattering
      // lobe transmits amber light through clusters facing the afternoon sun.
      if(bark&&near){
        scanUniforms(sh,'lichen','lichenN');
        sh.vertexShader='varying vec3 rind;\n'+sh.vertexShader.replace('#include <project_vertex>',`
          rind=vec3(instanceMatrix[3].xz,position.y*instanceMatrix[1].y);
          #include <project_vertex>`);
        sh.fragmentShader='varying vec3 rind;uniform sampler2D lichenTex,lichenNTex;\n'+sh.fragmentShader
          .replace('#include <color_fragment>',`
            #include <color_fragment>
            vec2 lichenUV=rind.xy*.235+vMapUv*vec2(1.,1.75);
            vec3 lichen=texture2D(lichenTex,lichenUV).rgb;
            float pores=lichen.g-lichen.b*.74+.096*sin(3.5*vMapUv.y+4.9*rind.x);
            float patina=(1.-smoothstep(.36,2.864,rind.z+.41*sin(vMapUv.y*2.)))*smoothstep(-.02,.18,pores);
            diffuseColor.rgb=mix(diffuseColor.rgb,lichen*vec3(.502,.626,.357),patina*.674);
          `)
          .replace('#include <normal_fragment_maps>',`
            #include <normal_fragment_maps>
            vec3 moss=texture2D(lichenNTex,lichenUV).xyz-.5;
            normal=normalize(normal+patina*.61*mat3(viewMatrix)*vec3(moss.x,moss.y,moss.z-.42));
          `)
      }
      if(bark)sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
         outgoingLight=outgoingLight*vec3(.836,1.037,1.159)+vec3(.0029,.0034,.0036);
         #include <opaque_fragment>`);
      if(!bark)sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
         vec3 lightRay=mat3(viewMatrix)*leafSun;
         float backlit=pow(max(0.,dot(normalize(-vViewPosition),lightRay)),4.);
         float thin=smoothstep(.001,.072,diffuseColor.g-.68*diffuseColor.r);
         float bounce=max(0.,dot(-normal,lightRay));
         float filterLight=(.074+.081*bounce)+backlit*(.26+.378*bounce);
         outgoingLight+=diffuseColor.rgb*mix(vec3(.042),vec3(.988,.838,.454)*filterLight,thin);
         vec3 halfDir=normalize(normalize(vViewPosition)+lightRay);
         float wax=pow(max(0.,dot(normal,halfDir)),18.);
         outgoingLight+=vec3(.009,.012,.006)*thin*wax;
         float lum=dot(outgoingLight,vec3(.2126,.7152,.0722));
         outgoingLight=mix(outgoingLight,vec3(lum),.114*thin)+vec3(.0017,.0036,.0041)*thin;
         #include <opaque_fragment>`);
    };
    materials.set(uid,mat);return mat
  }
  const depths=new Map();
  function depthMaterial(type){
    if(!depths.has(type)){
      const mat=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});
      mat.customProgramCacheKey=()=>'woodland-shade-'+type;
      mat.onBeforeCompile=sh=>{
        sh.uniforms.gustTime=wind;
        sh.vertexShader='uniform float gustTime;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+flex(type))
      };
      depths.set(type,mat)
    }
    return depths.get(type)
  }
  function batch(geometry,mat,capacity,shadows=false,receive=true,stream=false) {
    const inst=new THREE.InstancedMesh(geometry,mat,capacity);
    inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    inst.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(capacity*3),3).setUsage(THREE.DynamicDrawUsage);
    if(stream)geometry.setAttribute('lodDistance',new THREE.InstancedBufferAttribute(new Float32Array(capacity*3),3).setUsage(THREE.DynamicDrawUsage));
    inst.frustumCulled=false;inst.castShadow=shadows;inst.receiveShadow=receive;inst.count=0;
    scene.add(inst);buffers.push(inst);return inst
  }
  // The mirror feeds are only 256 pixels wide. Their trees use the baked
  // multiview atlas even at close range. Road reflections use real branches.
  // The sun still sees all surrounding casters, including those behind the car.
  camera.layers.enable(4);mirrorCamera.layers.enable(5);
  const grass=treeMaterial('blade','',1);
  const onPass=(renderer,scene,eye)=>{
    mainEye.value=eye===camera?1:0
  };
  function restore(){this.count=this.userData.total}
  function tier(level){
    return plants.map(({name,bark,kind,levels},model)=>{
      const g=levels[level],fern=kind===7,stump=kind===8;
      const type=fern?'fern':stump?'stump':'bark';
      const base=treeMaterial(type,bark,level);
      const mat=g.groups.length?[base,treeMaterial('canopy','sprays',level)]:base;
      const inst=batch(g,mat,kind===5||fern?640:280,true,true,true);
      inst.name=name+(level?' / distance':' / near');
      // Opaque cars and track furniture reject covered leaf fragments before
      // their alpha tests. Draw distant crowns after the nearer branches.
      inst.renderOrder=level?12:11;
      inst.layers.set(4);inst.castShadow=false;inst.onBeforeRender=onPass;
      if(level)inst.customDepthMaterial=depthMaterial(type);
      return inst
    })
  }
  const trunkMeshes=tier(0),middle=tier(1);
  // The local light looks across the road. Its casting volume can contain a
  // different subset of the forest from either eye. Share geometry and depth
  // materials, and upload just the transforms intersecting the moving light.
  const sunTrees=middle.map(model=>{
    const tree=new THREE.InstancedMesh(model.geometry,model.material,model.instanceMatrix.count);
    tree.name=model.name+' / sun';
    tree.instanceColor=model.instanceColor;
    tree.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    tree.layers.set(6);tree.frustumCulled=false;tree.castShadow=true;
    tree.customDepthMaterial=model.customDepthMaterial;
    tree.count=0;tree.visible=false;scene.add(tree);
    return tree
  });
  const flat=builder(),sky=V(0,1,0);
  for(let k=0;k<4;k++){
    const x=k%2,y=k>>1;
    flat.vertex(V((x-.5)*1.68,y*1.405-.113,0),sky,C(0xffffff).multiplyScalar(y?1.19:.91),[x,1-y]);
  }
  flat.tri(0,1,2,2,1,3);
  const cards=batch(flat.mesh(),treeMaterial('distant','woodland',2),16000,false,false,true);
  cards.name='Woodland / horizon';cards.renderOrder=13;
  cards.onBeforeRender=function(renderer,scene,eye){
    const direct=eye===camera||eye===mirrorCamera&&eye.layers.isEnabled(5);
    mainEye.value=direct?1:0;
    this.count=direct?this.userData.primary:this.userData.total
  };
  cards.onAfterRender=restore;
  scans.sprays.anisotropy=4;scans.spraysN.anisotropy=2;
  scans.woodland.anisotropy=scans.woodlandN.anisotropy=1;
  // Groups of tapered blades share one draw, with dark bases, bright tips
  // and a second segment so the prevailing wind bends the whole blade.
  function meadow(n,flowers) {
    const g=builder();
    for(let j=0;j<n;j++){
      const x=mix(-.73,.73),z=mix(-.73,.73),h=mix(.096,.287),a=tau*r();
      const dx=cos(a),dz=sin(a),w=mix(.0037,.0091),bend=mix(.21,1.09)*h;
      const lit=C(0x526131).lerp(C(0xa9af58),r()).multiplyScalar(mix(.48,1.1));
      const N=V(-dz,1.82,dx).normalize();
      const v=(u,t,b,l)=>g.vertex(V(x+u*dx*w-b*dz*bend,t*h-.055,z+u*dz*w+b*dx*bend),N,lit.clone().multiplyScalar(l));
      const a0=v(-1,0,0,.345),a1=v(1,0,0,.36),a2=v(-.55,.66,.31,.88),a3=v(.55,.66,.31,.93),a4=v(.3,1,1,1.46);
      g.tri(a0,a1,a2,a1,a3,a2,a2,a3,a4);
    }
    if(flowers){
      const wild=rng(10993),tint=C(r()<.44?0xe8a933:0xeee5bb);
      const dark=C(0x59652a),leaf=C(0x788338),stem=C(0x677337);
      for(let j=0;j<8;j++){
        const x=mix(-.45,.45),z=mix(-.45,.45),h=mix(.16,.33);
        const a=wild()*tau,reach=.02+wild()*.092;
        const across=V(-sin(a),0,cos(a)),axis=V(cos(a),0,sin(a));
        const tilt=.27+wild()*.48;
        const N=V(cos(a)*sin(tilt),cos(tilt),sin(a)*sin(tilt));
        const head=V(x,h,z).addScaledVector(axis,reach);
        const normal=V(0,1,0);
        // Thin, leaning stalk with opposite lanceolate leaves and a bud.
        for(let k=0;k<=4;k++){
          const v=k/4,p=V(x,-.041+(h+.041)*v,z).addScaledVector(axis,v*v*reach);
          const left=g.vertex(p.clone().addScaledVector(across,-.0022),normal,dark);
          g.vertex(p.clone().addScaledVector(across,.0022),normal,stem);
          if(k)g.tri(left-2,left-1,left,left-1,left+1,left)
        }
        for(let k=1;k<=3;k++){
          const v=k*.206,c=V(x,-.041+(h+.041)*v,z).addScaledVector(axis,v*v*reach);
          const imp=k%2===0?1:-1;
          const dx=.029+.02*wild();
          const tip=c.clone().addScaledVector(across,imp*dx).addScaledVector(normal,.031);
          const mid=c.clone().lerp(tip,.64).addScaledVector(normal,.011);
          const i=g.vertex(c,normal,dark);
          g.vertex(mid.clone().addScaledVector(axis,-.0075),normal,leaf);
          g.vertex(tip,normal,leaf);g.vertex(mid.clone().addScaledVector(axis,.0075),normal,stem);
          g.tri(i,i+1,i+2,i+2,i+3,i)
        }
        const radial=V().crossVectors(N,across),count=5+j%4,L=.012+.011*wild();
        const pos=(theta,r,y)=>head.clone().addScaledVector(across,L*r*cos(theta))
              .addScaledVector(radial,L*r*sin(theta)).addScaledVector(N,y*L);
        const centre=g.vertex(pos(0,0,.175),N,C(0xffc343));
        for(let k=0;k<count;k++){
          const t=tau*k/count,dt=2.62/count;
          const i=g.vertex(pos(t-dt,.27,0),N,C(0xd58014));
          g.vertex(pos(t+tau/count-dt,.27,0),N,C(0xdb8812));
          g.tri(centre,i,i+1);
          const glint=tint.clone().multiplyScalar(.718+.33*wild());
          const q=g.vertex(pos(t,.15,.043),N,C(0xe8a42a));
          g.vertex(pos(t-dt,.63,.097),N,glint);g.vertex(pos(t+dt,.63,.097),N,glint);
          g.vertex(pos(t+.69*dt,.94,.186),N,glint);g.vertex(pos(t-.69*dt,.94,.186),N,tint);
          g.vertex(pos(t,1.07,.241),N,tint);
          g.tri(q,q+1,q+2,q+2,q+1,q+4,q+2,q+4,q+3,q+3,q+4,q+5)
        }
      }
    }
    return g.mesh();
  }
  const blades=[batch(meadow(63,false),grass,1900),batch(meadow(57,true),grass,280)];
  // Bend the same individual blades into a ridged, twisting ribbon near the
  // camera. Endpoints, stalks and flower heads agree with the simpler mesh.
  function nearGrass(source,n){
    const a=source.attributes,out=builder(),src=source.index.array;
    const read=k=>V(0,0,0).fromBufferAttribute(a.position,k);
    const col=k=>new THREE.Color().fromBufferAttribute(a.color,k);
    const up=V(0,1,0);
    for(let j=0;j<n;j++){
      const off=j*5,left=read(off),right=read(off+1),tip=read(off+4);
      const side=right.clone().sub(left).multiplyScalar(.5);
      const width=side.length(),base=left.add(side),delta=tip.clone().sub(base);
      const tint=col(off+2),light=col(off+4);
      const twist=sin(12.314*j+.51)*.88,arch=.018+.007*cos(j*3.01);
      let prev=0;
      for(const u of [0,.295,.545,.736,.893]){
        const h=u+arch*4.2*sin(Math.PI*u);
        const p=base.clone().addScaledVector(delta,u**2.78);
        p.y=base.y+delta.y*h;
        const w=side.clone().applyAxisAngle(up,twist*u*u);
        const N=V(-w.z,width*(.93+2.87*u*u),w.x).normalize();
        const edge=w.clone().normalize();
        w.multiplyScalar((1-u**1.61)*(.93+.127*sin(u*4)));
        const c=tint.clone().lerp(light,u*u*.86).multiplyScalar(.33+u*.759);
        const i=out.vertex(p.clone().sub(w),N.clone().addScaledVector(edge,-.45).normalize(),c.clone().multiplyScalar(.84));
        out.vertex(p.clone().addScaledVector(N,width*.357),N,c.clone().multiplyScalar(1.19));
        out.vertex(p.clone().add(w),N.clone().addScaledVector(edge,.43).normalize(),c);
        if(u)out.tri(prev,prev+1,i,i,prev+1,i+1,prev+1,prev+2,i+1,i+1,prev+2,i+2);
        prev=i
      }
      const apex=out.vertex(tip,up,light);
      out.tri(prev,prev+1,apex,prev+1,prev+2,apex)
    }
    // Five vertices in the meadow pass become sixteen at close range.
    for(let i=5*n;i<a.position.count;i++)out.vertex(read(i),V(0,0,0).fromBufferAttribute(a.normal,i),col(i));
    for(let i=9*n;i<src.length;i+=3)out.tri(src[i]+11*n,src[i+1]+11*n,src[i+2]+11*n);
    return out.mesh()
  }
  const fineGrass=blades.map((b,k)=>batch(nearGrass(b.geometry,k?57:63),grass,240));
  const flecks=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});
  const grit=builder();
  for(let j=0;j<31;j++){
    const x=mix(-.51,.51),z=mix(-.73,.73),a=tau*r(),L=mix(.02,.063),w=L*mix(.31,.9);
    let tint=C([0x817765,0xb9ac93,0x8e753c,0x775030,0x75746c][j%5]);
    const n=V(cos(a),2,sin(a)).normalize();
    const v=(u,t,h,b)=>grit.vertex(V(x+cos(a)*u*L-sin(a)*t*w,h,z+sin(a)*u*L+cos(a)*t*w),n,tint.clone().multiplyScalar(b));
    const a0=v(-1,0,0,.54),a1=v(0,1,.003,.86),a2=v(1,0,.016,1),a3=v(0,-.88,.012,.71),a4=v(0,0,mix(.017,.032),1.13);
    grit.tri(a0,a1,a4,a1,a2,a4,a2,a3,a4,a3,a0,a4);
  }
  const wayside=batch(grit.mesh(),flecks,290);
  for(const b of [...blades,...fineGrass,wayside])b.layers.set(4);
  const rockGeo=new THREE.IcosahedronGeometry(1,3),coords=rockGeo.attributes.position,shades=[];
  for(let k=0;k<coords.count;k++){
    const x=coords.getX(k),y=coords.getY(k),z=coords.getZ(k);
    const f=1+.135*sin(x*5+y*4)+.104*cos(z*6+x*8)+.052*sin(12*y+17*x-7*z);
    const stratum=.03*sin(x*14+z*8);
    coords.setXYZ(k,x*f+.25*y,Math.min(y*f,.74-.16*z+stratum),z*f);
    const tint=C(0x8c7970).lerp(C(0xe4e7c8),clamp(y*.58+.53,0,.98)).multiplyScalar(1.2+.24*stratum);
    shades.push(tint.r,tint.g,tint.b);
  }
  rockGeo.setAttribute('color',new THREE.Float32BufferAttribute(shades,3));rockGeo.computeVertexNormals();
  // Keep the independent plant distribution stable when the geology changes.
  for(let j=0;j<240;j++)r();
  const rock=new THREE.MeshStandardMaterial({map:scans.cliff,normalMap:scans.cliffN,normalScale:new THREE.Vector2(.89,.89),vertexColors:true,roughness:.942});
  rock.name='Weathered granite / granite outcrops';
  const boulders=batch(rockGeo,rock,470,true);
  const obj=new THREE.Object3D(),woods=[],grasses=[],rocks=[];
  const pits=(x,z)=>x>-38&&x<41&&z>-151&&z<101||x>29&&x<101&&z>-129&&z<86;
  const speciesAt=(s,f)=>{
    const high=(s>700&&s<1160)||(s>2030&&s<2570);
    return f<.03?4:f<.10?6:f<.23?2:f<(high?.65:.36)?3:f<.72?0:1;
  };
  function plant(x,z,id,h,w=1,garden=false){
    if(pits(x,z)||(typeof signageZone==='function'&&signageZone(x,z)))return;
    let wh=w*mix(.79,1.15);
    const y=verge(x,z)-Math.min(.118,h*.006),colour=C(0xbec9be).lerp(C(0xffefd4),r()).multiplyScalar(mix(.89,1.48));
    const cluster=noise2(x*.029+13,z*.028)*.66+noise2(x*.137,z*.139)*.34;
    const pollen=smooth(.426,.78,cluster);
    colour.r*=1.09+.82*pollen;colour.g*=.861+.096*pollen;colour.b*=1.168-.19*pollen;
    const angle=r()*tau,q=nearRoad(x,z),side=Math.sign(q.d),barrier=limit(q.s,side);
    const clearance=Math.abs(q.d)-7.95,rail=Math.abs(q.d)-barrier-.316;
    if(!garden&&reserveScenery(x,z,q,id)||verge(x,z)-Math.min(.37,h*.025)<lakeLevel+.35)return;
    // Allow the upper canopy to cross the racing line, but reserve the lower
    // corridor for the car, close cameras and guard rails, including bank.
    const variants=byKind[id];
    const key=Math.abs(sin(17.359*x+13.92*z)*9617.291)%1;
    const model=variants[Math.floor(key*variants.length)];
    if(clearance<.32)return;
    if(clearance<h*.83*wh||rail<h*.86*wh){
      const p=sample(q.s),low=p.y+4.32+Math.abs(p.bank)*9,railTop=p.y+side*barrier*Math.tan(p.bank)+1.73;
      const c=cos(angle),sn=sin(angle);
      const dx=-side*(p.rx*c-p.rz*sn)*h;
      const dz=-side*(p.rz*c+p.rx*sn)*h;
      for(const geom of plants[model].levels){
        const v=geom.attributes.position.array;
        for(let i=0;i<v.length;i+=3){
          const roof=y+v[i+1]*h;
          if(roof>low+1.82)continue;
          const projected=dx*v[i]+dz*v[i+2];
          if(roof<low){
            const setback=roof<railTop&&rail>.22?Math.min(clearance,rail):clearance;
            if(projected*wh>setback)wh=setback/projected
          }
          if(projected*wh<clearance-2.53||projected<=0)continue;
          // At a crest, a low branch can span stations of different height.
          // Reproject only these tips onto the actual curved, banked road.
          const x0=(c*v[i]+sn*v[i+2])*h,z0=(-sn*v[i]+c*v[i+2])*h;
          const near=nearRoad(x+x0*wh,z+z0*wh);
          if(Math.abs(near.d)<8.19&&roof<roadY(near.s,near.d)+4.04){
            wh*=Math.max(.26,1-(8.29-Math.abs(near.d))/(wh*projected));
          }
        }
      }
    }
    if(id===5&&wh<.77){h*=wh/.77;wh=.77}
    obj.position.set(x,y,z);obj.scale.set(h*wh,h,h*wh);obj.rotation.set(0,angle,0);obj.updateMatrix();
    if(id<4)r(); // Preserve the next station on the original layout stream.
    woods.push({x,z,colour,m:obj.matrix.clone(),id,model,radius:h*wh*(id===5?.77:id===3?.368:id===6?.445:.612),lod:mix(.86,1.15)});
  }
  function outcrop(x,z,l){
    if(typeof signageZone==='function'&&signageZone(x,z))return;
    if(reserveScenery(x,z,nearRoad(x,z),5))return;
    const elevation=verge(x,z)-l*.22;
    obj.position.set(x,elevation,z);obj.rotation.set(mix(-.32,.32),tau*r(),mix(-.31,.31));
    obj.scale.set(l,l*mix(.4,1.22),l*mix(.7,1.53));
    obj.updateMatrix();
    rocks.push({x,z,m:obj.matrix.clone(),colour:C(0xeadbd1).multiplyScalar(mix(.6,1.19))});
  }
  // Match the actual pair of triangles in each terrain cell. The analytic
  // height field alone would leave pebbles suspended above steeper verges.
  const heights=new Map();
  function lattice(x,z){
    const key=x+z*8192;
    if(!heights.has(key))heights.set(key,ground(x,z));
    return heights.get(key);
  }
  function verge(x,z) {
    const a=Math.floor(x/2)*2,b=Math.floor(z/2)*2,u=(x-a)/2,v=(z-b)/2;
    return lattice(a,b)*(1-Math.max(u,v))+lattice(a+2,b+2)*Math.min(u,v)
        +(u>v?lattice(a+2,b)*(u-v):lattice(a,b+2)*(v-u));
  }
  // Closed forest, the sunny outside of the ridge and the two valley views.
  for(let side of [-1,1]){
    for(let s=0;s<trackLength;s+=mix(3.25,7.9)) {
      const p=sample(s),border=limit(s,side),t=relative(s);
      const arch=s>1170&&s<1337||s>2685&&s<2860;
      const open=side<0&&(s>816&&s<1110||s>2160&&s<2520||s>1590&&s<1760);
      const cut=side>0&&(s>716&&s<1140||s>2240&&s<2480);
      const base=border+mix(1.7,4.2);
      const X=d=>p.x+p.rx*side*d,Z=d=>p.z+p.rz*side*d;
      if(!open&&(!cut||r()<.48)) {
        let h=arch?mix(20,29):mix(9,21);
        const id=arch?(r()<.46?0:1):speciesAt(s,r());
        plant(X(base),Z(base),id,h,arch?1.51:1);
      }
      if(!open) {
        let d=base+mix(5.5,11.5),id=speciesAt(s,r());
        if(id===4)id=0;
        plant(X(d),Z(d),id,mix(14,28));
        d=base+mix(13,20);
        if(Math.abs(nearRoad(X(d),Z(d)).d)>12)plant(X(d),Z(d),speciesAt(s,r()),mix(14,31));
      }
      if(!open||r()<.43) {
        for(let k=0;k<2;k++){
          const d=border+mix(1.18,6.62),u=mix(-2.7,2.7);
          plant(X(d)+p.tx*u,Z(d)+p.tz*u,5,mix(1.1,3.84),mix(1.1,1.76));
        }
      }
      if(cut||r()<.19) {
        const d=border+mix(3.9,8.2);
        if(!pits(X(d),Z(d)))outcrop(X(d),Z(d),cut?mix(1.84,4.31):mix(.52,1.82));
      }
    }
    // Large crowns are visible above the hospitality roof and the bleachers.
    for(let z=-149;z<103;z+=mix(5.1,10.7)){
      const x=side*mix(42,49);
      plant(x,z,r()<.29?2:r()<.35?0:1,mix(19,34),1.12);
      plant(x+side*mix(8,15),z,speciesAt(0,r()),mix(16,32));
    }
    for(let s=0;s<trackLength;s+=1.464) {
      if(relative(s)>-106&&relative(s)<154)continue;
      const p=sample(s),border=limit(s,side),hasGrass=surfaceAt(s,side*7.43)==='grass';
      function patch(d,slot) {
        const x=p.x+p.rx*side*d,z=p.z+p.rz*side*d;
        if(pits(x,z))return;
        const y=verge(x,z),rough=slot===2;
        const ax=(verge(x+.68*p.rx,z+.68*p.rz)-verge(x-.68*p.rx,z-.68*p.rz))*.5;
        const az=(verge(x-.68*p.tx,z-.68*p.tz)-verge(x+.68*p.tx,z+.68*p.tz))*.5;
        const tuft=noise2(x*.27,z*.296);
        let scale=rough?1:d<8.8?mix(.45,.76):mix(.66,1.33)*(.79+.94*tuft);
        const m=new THREE.Matrix4().set(p.rx,0,-p.tx,x,ax/.68,scale,az/.68,y+(rough?.009:-.002),p.rz,0,-p.tz,z,0,0,0,1);
        const colour=C(0xe3edbe).lerp(C(0xfbeac6),r()).multiplyScalar(mix(.69,1.25));
        if(!rough){colour.r*=.922+.64*smooth(.52,.87,tuft);colour.g*=.937+.105*tuft}
        const tuftM=m.clone();
        if(!rough){
          const angle=6.28*noise2(x*2.4+17,z*3.6);
          const stretch=.79+.346*sin(x+z*2.14);
          const height=.607+.621*tuft+.199*cos(x*2.3-z);
          tuftM.multiply(new THREE.Matrix4().makeRotationY(angle))
               .scale(V(stretch,height,1.52-.51*stretch));
        }
        grasses.push({x,z,m,tuftM,colour,slot});
      }
      if(r()<.72)patch(7.47,2);
      for(let d=hasGrass?7.98:border+1.21;d<border+4.05;d+=1.44) {
        patch(d,d>8.6&&r()<.09?1:0);
      }
    }
  }
  // Broken, irregular skyline. Leave the outer ridges more exposed.
  for(let x=-333;x<=1040;x+=12.3)for(let z=-751;z<=713;z+=12.3){
    const xx=x+mix(-5.92,5.92),zz=z+mix(-5.92,5.92);
    const q=nearRoad(xx,zz),d=Math.abs(q.d);
    if(xx>1005||zz< -668||zz>668||d<28||d>363||q.d<0&&(q.s>816&&q.s<1110||q.s>2160&&q.s<2520)&&d<128)continue;
    if(d>170&&r()<.44)continue;
    plant(xx,zz,speciesAt(q.s,mix(.11,1)),mix(11,27),1.13);
  }
  for(const [x,z,id,h,w] of orchards)plant(x,z,id,h,w,true);
  // Windbreaks and stands of secondary forest beyond the track marshals.
  // Vary the edge of each stand at three scales to leave irregular clearings.
  for(let x=-480;x<1150;x+=13.18)for(let z=-822;z<997;z+=13.18){
    const xx=x+mix(-6.12,6.12),zz=z+mix(-6.12,6.12);
    const q=nearRoad(xx,zz),d=Math.abs(q.d);
    if(d<146)continue;
    if(xx>327&&xx<794&&zz>-559&&zz<-316)continue;
    if(xx>165&&zz>175){
      if(inlet(xx,zz)>.001||zz<320&&xx<961||!avenue.clear(xx,zz,14.2))continue;
      const [a,b]=avenue.coords(xx,zz);
      if(a>avenue.east-.1&&a<avenue.west+.1&&b<103)continue;
    }
    if(zz>354&&Math.abs(.1217*(xx-613)+.99256*(zz-495))<29)continue;
    const patch=noise2(xx*.0085,zz*.0085)*.65+noise2(xx*.023,zz*.023)*.24+noise2(xx*.057,zz*.057)*.11;
    const ridge=smooth(145,322,d)*(1-smooth(424,644,d));
    const edge=smooth(0,112,Math.min(498+xx,1172-xx,837+zz,1004-zz));
    const chance=(.04+smooth(.312,.747,patch)*.89)*ridge*edge;
    if(r()>chance||ground(xx,zz)<-4.8)continue;
    const height=mix(12.66,28.33)*(.82+.28*patch);
    plant(xx,zz,speciesAt(q.s,mix(.109,1)),height,mix(.929,1.426),true);
    if(patch>.673&&r()>.524)plant(xx+5.1,zz-3.711,6,height*.644,.96,true)
  }
  // Secondary growth follows the first two rows of trees. Keep open
  // spectator banks, emergency roads, braking boards and the lake clear.
  // Append rather than reseed the established tree, meadow or rock layouts.
  const treeline=woods.length;
  for(let i=0;i<treeline;i++){
    const tree=woods[i];
    if(tree.id===5||tree.id===4||tree.m.elements[5]<9)continue;
    const q=nearRoad(tree.x,tree.z),depth=Math.abs(q.d);
    if(depth>64||depth<limit(q.s,Math.sign(q.d))+3.8)continue;
    const patch=noise2(tree.x*.057+2.28,tree.z*.047);
    if(patch<.464)continue;
    const n=patch>.7?4:2;
    for(let j=0;j<n;j++){
      const a=tau*r(),rad=mix(1.32,5.15),x=tree.x+rad*cos(a),z=tree.z+rad*sin(a);
      const p=nearRoad(x,z);
      if(Math.abs(p.d)<limit(p.s,Math.sign(p.d))+1.63)continue;
      plant(x,z,5,mix(.76,2.97),mix(1.02,1.96))
    }
  }
  // Fine ferns, fallen timber and tufts break up the hard boundary between a
  // mown verge and the understory. Root every patch on the terrain triangles.
  const understory=[],debris=[],seedlings=rng(827632);
  const between=(a,b)=>a+(b-a)*seedlings(),up=V(0,1,0),twist=new THREE.Quaternion();
  const beds=new Set();
  function floorPatch(x,z,kind,size){
    const cell=Math.floor(2*x)+8192*Math.floor(2*z);
    if(beds.has(cell)||pits(x,z)||signageZone(x,z))return;
    const q=nearRoad(x,z),space=Math.abs(q.d)-limit(q.s,Math.sign(q.d));
    if(space<.44+size*(kind===8?.887:.52)||reserveScenery(x,z,q,5))return;
    const a=verge(x+.27,z)-verge(x-.27,z),b=verge(x,z+.27)-verge(x,z-.27);
    if(a*a+b*b>(kind===8?.045:.273))return;
    const y=verge(x,z);
    if(y<lakeLevel+.66)return;
    const groundNormal=V(-a,.54,-b).normalize();
    const options=byKind[kind];
    const model=options[Math.floor(seedlings()*options.length)];
    obj.quaternion.setFromUnitVectors(up,groundNormal);
    obj.quaternion.multiply(twist.setFromAxisAngle(up,between(0,tau)));
    obj.scale.set(size,size*between(.90,1.28),size);
    obj.position.set(x,y-(kind===8?.044:.013)*size,z);
    obj.updateMatrix();
    const colour=C(kind===8?0xe5d4bb:0xc3daad).lerp(C(kind===8?0xf3f1ec:0xfff5ce),seedlings()).multiplyScalar(between(.74,1.38));
    understory.push({x,z,m:obj.matrix.clone(),id:kind,model,colour});
    beds.add(cell);
    if(kind===8||seedlings()<.118){
      obj.scale.multiplyScalar(Math.min(kind===8?1.28:1.13,1.53/size));
      obj.position.set(x,y+.007,z);obj.updateMatrix();
      debris.push({x,z,colour:C(0xf2ddc4).multiplyScalar(between(.64,1.11)),m:obj.matrix.clone()})
    }
  }
  for(let side of [-1,1])for(let s=182;s<trackLength-155;s+=between(1.53,3.81)){
    const p=sample(s),border=limit(s,side);
    const shade=noise2(p.x*.048+22.5,p.z*.063);
    if(shade<.25)continue;
    const base=border+between(1.37,4.83);
    const patch=shade>.62?5:shade>.469?3:1;
    const ix=p.x+p.rx*side*base,iz=p.z+p.rz*side*base;
    if(seedlings()<.116)floorPatch(ix,iz,8,between(.76,1.81));
    for(let j=0;j<patch;j++){
      const a=tau*seedlings(),d=between(.23,2.32);
      floorPatch(ix+d*cos(a),iz+d*sin(a),7,between(.94,2.21))
    }
  }
  for(const item of woods){
    if(item.id===5||item.id===6)continue;
    const q=nearRoad(item.x,item.z);
    if(Math.abs(q.d)>35||seedlings()>.77)continue;
    const amount=1+Math.floor(seedlings()*4);
    for(let j=0;j<amount;j++){
      const th=between(0,tau),d=between(.66,3.51);
      floorPatch(item.x+d*sin(th),item.z+d*cos(th),7,between(1.08,2.87))
    }
  }
  // Leaf litter follows the slope in small groups. Folded margins and arched
  // midribs pick up thin edges of sunlight between the roots.
  function leafPaper(){
    // Three venation patterns and a strip of mottled twig bark. Each folded
    // leaf maps its ridge to the midrib irrespective of the leaf's width.
    const random=rng(41976);
    const stamp=tex(512,512,c=>{
      c.fillStyle='#d3c4ac';c.fillRect(0,0,512,512);
      for(let j=0;j<3;j++){
        const center=64+128*j;
        const fade=c.createLinearGradient(0,center-64,0,center+64);
        for(const [k,col] of [[0,'#a38b77'],[.268,'#e3dbc9'],[.5,'#e5e2da'],[.61,'#e6ddce'],[1,'#8d806e']])fade.addColorStop(k,col);
        c.fillStyle=fade;c.fillRect(0,center-64,512,128);
        for(let i=0;i<470;i++){
          c.fillStyle=random()>.48?'#795c452e':'#4935273c';
          c.beginPath();c.ellipse(random()*512,center+random()*124-62,.8+random()**3*12,.7+random()**2*3.7,random()-.5,0,tau);c.fill()
        }
        for(let side of [-1,1])for(let x=3;x<491;x+=21+random()*19){
          const end=x+30+random()*72;
          c.beginPath();c.moveTo(x,center);
          c.quadraticCurveTo(x+47,center+side*(9+random()*26),end,center+side*61);
          c.strokeStyle='#69523e59';c.lineWidth=3.8;c.stroke();
          c.strokeStyle='#fff3ca96';c.lineWidth=1.7;c.stroke();
          for(let i=0;i<4;i++){
            const t=(i+1)*.172,x0=x+(end-x)*t;
            c.beginPath();c.moveTo(x0,center+side*58*t);
            c.lineTo(x0+15+random()*46,center+side*(58*t+random()*16));c.strokeStyle='#ffecd45a';c.lineWidth=.97;c.stroke()
          }
        }
        c.fillStyle='#675846ac';c.fillRect(0,center-3,512,7);
        c.fillStyle='#fff2cd';c.fillRect(0,center-1.5,512,3.1)
      }
      for(let i=0;i<790;i++){
        c.fillStyle=i%3?'#684f3f56':'#fff7df9a';
        c.fillRect(random()*512,388+random()*123,2+random()**2*79,.6+random()**2*6)
      }
    });
    stamp.anisotropy=4;
    return new THREE.MeshLambertMaterial({map:stamp,side:THREE.DoubleSide,vertexColors:true})
  }
  function leafFall(){
    const g=builder(),palette=[0xad7b42,0x60402e,0x927331,0x745c32,0x9f873f,0x5c6735,0x514032];
    for(let j=0;j<39;j++){
      const d=between(.18,1.01),a=between(0,tau);
      const p=V(d*cos(a),between(.001,.014),d*sin(a)),f=between(0,tau);
      const dir=V(cos(f),between(-.123,.146),sin(f)),side=V(dir.z,between(-.244,.528),-dir.x);
      const L=between(.035,.086),w=between(.154,.316)*L;
      const lit=C(palette[j%palette.length]).multiplyScalar(between(.49,1.29));
      const v=(u,t,b)=>{
        const pos=p.clone().addScaledVector(dir,(u-.45)*L).addScaledVector(side,t*w).addScaledVector(up,b*w);
        const n=up.clone().addScaledVector(side,t*.52).addScaledVector(dir,(.51-u)*.39).normalize();
        const c=lit.clone().multiplyScalar(.988+.162*t+.191*b);
        return g.vertex(pos,n,c,[.02+u*.96,(j%3+.5+.455*t)*.25])
      };
      let previous=v(0,0,0);
      for(let k=1;k<5;k++){
        const u=k*.196,b=Math.sin(u*Math.PI);
        const left=v(u,-.8*b,.08+.17*b),mid=v(u,0,.32+.19*b),right=v(u+.06,b,.07);
        if(k===1)g.tri(previous,left,mid,previous,mid,right);
        else g.tri(previous-1,left,mid,mid,previous,previous-1,previous,mid,right,right,previous+1,previous);
        previous=mid
      }
      const end=v(1,0,.11);
      g.tri(previous-1,end,previous,previous,end,previous+1)
    }
    for(let j=0;j<5;j++){
      const p=V(between(-.51,.51),.004,between(-.67,.67)),t=between(0,tau);
      const length=between(.113,.49);
      // A thin taper and the bark wrapping the same joints prevent gaps
      // between the individual segments of each fallen twig.
      const width=.0046+.0016*cos(2.73*j);
      for(let k=0;k<=4;k++){
        const f=t+sin(k*2.38)*.28;
        const u=V(cos(f),0,sin(f)),n=V(-u.z,0,u.x);
        if(k)p.addScaledVector(u,length*.25);
        for(let m=0;m<=6;m++){
          const a=m*tau/6,rad=width*(1-k*.15)*(1+.119*cos(m*2.76+k));
          const normal=up.clone().multiplyScalar(cos(a)).addScaledVector(n,sin(a));
          const q=p.clone().addScaledVector(normal,rad);
          q.y+=.003*cos(1.4*k+j);
          const tint=C(0x775439).multiplyScalar(.704+.295*cos(a));
          const b=g.vertex(q,normal,tint,[.013+.24*k,.763+.037*m]);
          if(k&&m)g.tri(b-8,b-1,b,b,b-7,b-8)
        }
      }
    }
    return g.mesh()
  }
  const fall=batch(leafFall(),leafPaper(),400);
  fall.layers.set(4);
  function tussocks(){
    const g=builder();
    for(let j=0;j<16;j++){
      const x=between(-.67,.67),z=between(-.67,.67),a=j*2.399+between(-.35,.35);
      const p=V(x,-.043,z),height=between(.149,.346),w=between(.242,.592),d=V(cos(a),0,sin(a));
      const n=V(-d.z*.39,1,d.x*.39).normalize(),tint=C(0xf4d2ae).multiplyScalar(between(.637,1.107));
      for(let v=0;v<2;v++)for(let u=0;u<3;u++){
        const q=p.clone().addScaledVector(d,(u-1)*.5*w).addScaledVector(n,v*height+.011*(u%2));
        const k=g.vertex(q,n,tint.clone().multiplyScalar(v?1.035:.379),[.753+(j%2)*.125+.059*u,.999-.114*v]);
        if(u&&v)g.tri(k-4,k-3,k-1,k-1,k-3,k)
      }
    }
    return g.mesh()
  }
  const tuftMat=treeMaterial('blade','sprays',1);
  tuftMat.alphaTest=.47;
  const tufts=batch(tussocks(),tuftMat,1680);
  tufts.layers.set(4);
  bedShadow(woods,rocks,understory);
  // Stream cells in front-to-back order. A generous circular bound covers
  // each square and the extra padding needed by sun and rear-view cameras.
  function partition(items,side){
    const grid=new Map(),cells=[],span=side*Math.SQRT1_2;
    for(const p of items){
      const i=Math.floor(p.x/side),j=Math.floor(p.z/side),key=i+4096*j;
      let cell=grid.get(key);
      if(!cell){
        cell={x:(i+.5)*side,z:(j+.5)*side,r:0,items:[],d:0};
        grid.set(key,cell);cells.push(cell)
      }
      cell.items.push(p);cell.r=Math.max(cell.r,p.radius||0)
    }
    const visible=[];
    return (x,z,radius,fx=0,fz=0,cone=-1)=>{
      visible.length=0;
      const limit=(radius+span)**2;
      for(const c of cells){
        const dx=c.x-x,dz=c.z-z,d2=dx*dx+dz*dz;
        if(d2>limit)continue;
        if(cone>0&&d2>(173+span)**2&&
          dx*fx+dz*fz+span+c.r+3.6<cone*(Math.sqrt(d2)-span))continue;
        c.d=d2;visible.push(c)
      }
      if(radius>500)visible.sort((a,b)=>a.d-b.d);
      return visible
    }
  }
  const woodCells=partition(woods,72),floorCells=partition(understory,48);
  const grassCells=partition(grasses,48),litterCells=partition(debris,48),rockCells=partition(rocks,100);
  const front=V(0,0,-1);
  let lastFov,lastAspect,lastPitch,prevX=-1e5,prevZ=-1e5,prevQ=-1,lastFX=0,lastFZ=0;
  let branchRange=85,underRange=69,previousBranch=-1,previousUnder=-1;
  const closeTrees=[],reflections=[];
  // The local orthographic light moves with the car. Test in light space,
  // so trees behind the driver are retained when their shadows reach the
  // road. The stationary valley shadow map still includes every tree.
  const shadowFocus=V(0,0,0),shadowGate=new THREE.Box3();
  const sunBounds=new Float32Array((woods.length+understory.length)*6);
  function moveShadowGate(){
    shadowFocus.copy(sun.target.position);
    const {left,right,top,bottom,near,far}=sun.shadow.camera;
    const u=shadowFocus.dot(lightEast),v=shadowFocus.dot(lightNorth),d=sun.position.dot(sunDir);
    // The light can move two metres before the next streaming update.
    const pad=2.05;
    shadowGate.min.set(u+left-pad,v+bottom-pad,d-far-pad);
    shadowGate.max.set(u+right+pad,v+top+pad,d-near+pad)
  }
  function reachesSun(p){
    const i=p.sunOffset,b=sunBounds,{min,max}=shadowGate;
    return b[i]<=max.x&&b[i+3]>=min.x&&b[i+1]<=max.y&&b[i+4]>=min.y&&b[i+2]<=max.z&&b[i+5]>=min.z
  }
  function cast(p){
    const b=sunTrees[p.model];
    if(b.count>=b.instanceMatrix.count)throw Error('Sun instance capacity: '+b.name);
    b.setMatrixAt(b.count++,p.m)
  }
  function push(b,item,m,enter,leave) {
    const i=b.count;
    if(i>=b.instanceMatrix.count)throw Error('Instance capacity: '+b.name);
    if(enter!==undefined)b.geometry.attributes.lodDistance.setXYZ(i,enter,leave,item.model);
    b.setMatrixAt(i,m);b.setColorAt(i,item.colour);b.count++;
  }
  function upload(b){
    b.userData.total=b.count;b.visible=b.count>0;
    if(!b.visible)return;
    const radius=b.geometry.attributes.lodDistance;
    if(radius){radius.clearUpdateRanges();radius.addUpdateRange(0,b.count*3);radius.needsUpdate=true}
    b.instanceMatrix.clearUpdateRanges();b.instanceMatrix.addUpdateRange(0,b.count*16);
    b.instanceMatrix.needsUpdate=true;
    b.instanceColor.clearUpdateRanges();b.instanceColor.addUpdateRange(0,b.count*3);
    b.instanceColor.needsUpdate=true
  }
  // Retain broad-phase candidates between stream updates. The colour and
  // reflected views share the same bounds but see different subsets.
  const primary=new Map(),reflected=new Map(),shared=[];
  const frustum=new THREE.Frustum(),vp=new THREE.Matrix4();
  for(const b of buffers){
    if(!b.layers.isEnabled(4)){shared.push(b);continue}
    b.geometry.computeBoundingBox();
    const box=b.geometry.boundingBox.clone(),h=Math.max(0,box.max.y);
    if(b.geometry.attributes.lodDistance){
      // Bound both gust harmonics and canopy flutter in local space.
      // XZ scale is uniform; the steepest fern bed tilts by <27 degrees.
      const sway=1.2*(1.32*.014*Math.max(0,h-.064)**2+.00157);
      box.expandByVector(V(sway,.0018,sway))
    }else if(b!==wayside&&b!==fall){
      // The blade shader bends in XZ and sinks fading grass to y=-.055.
      box.expandByVector(V(h*1.33*.186,0,h*1.33*.069));
      box.min.y=Math.min(box.min.y,-.055)
    }
    primary.set(b,{box,rows:[],count:0})
  }
  // The sun translates but never rotates. Project each wind-expanded
  // shadow model once, retaining the actual tilt and nonuniform scale.
  {
    const light=new THREE.Matrix4().makeBasis(lightEast,lightNorth,sunDir).transpose();
    const transform=new THREE.Matrix4(),box=new THREE.Box3();
    let i=0;
    for(const list of [woods,understory])for(const p of list){
      box.copy(primary.get(middle[p.model]).box).applyMatrix4(transform.multiplyMatrices(light,p.m));
      p.sunOffset=i;
      box.min.toArray(sunBounds,i);box.max.toArray(sunBounds,i+3);i+=6
    }
  }
  // The reflected eye is below the road and tilted in the other direction.
  // Share immutable vertex/index data and the shader. Each eye needs its own
  // instance transforms, tints and fade distances, in the original order.
  for(const b of middle){
    const g=new THREE.BufferGeometry();
    g.attributes={...b.geometry.attributes};g.setIndex(b.geometry.index);
    g.groups=b.geometry.groups;
    const copy=batch(g,b.material,b.instanceMatrix.count,false,true,true);
    copy.name=b.name+' / reflection';copy.renderOrder=b.renderOrder;
    copy.matrixAutoUpdate=copy.matrixWorldAutoUpdate=false;copy.matrixWorld=b.matrixWorld;
    copy.layers.set(5);copy.onBeforeRender=onPass;copy.visible=false;
    reflected.set(copy,primary.get(b))
  }
  const mirrorTrees=[...reflected.keys()];
  function candidate(b,item,m,leave,enter=-20){
    const batch=primary.get(b),i=batch.count++;
    const row=batch.rows[i]??={box:new THREE.Box3()};
    // A slot can move or change its fade band even if the old and new
    // instances are both visible. Invalidate each lens independently.
    if(row.m!==m||row.leave!==leave||row.enter!==enter)row.visible=row.reflected=undefined;
    if(row.m!==m){
      row.item=item;row.m=m;
      row.box.copy(batch.box).applyMatrix4(m).expandByScalar(.04)
    }
    row.leave=leave;row.enter=enter
  }
  function selectInstances(eye,groups=primary){
    const mirror=groups===reflected,key=mirror?'reflected':'visible';
    const cull=eye.isPerspectiveCamera&&state.started&&!options.inspect&&!woodlandTrip;
    if(cull)frustum.setFromProjectionMatrix(vp.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse));
    const {x,z}=eye.position;
    for(const [b,batch] of groups){
      const count=mirror?batch.count:batch.mainCount??batch.count;
      let changed=false,n=0;
      for(let i=0;i<count;i++){
        const row=batch.rows[i],p=row.item;
        let visible=!cull||frustum.intersectsBox(row.box);
        if(visible&&cull&&row.leave!==undefined){
          // The reflected shader suppresses the entering fade. Keep a
          // tenth of a metre beyond both 3.8 m dither boundaries.
          const d2=(x-p.x)**2+(z-p.z)**2;
          visible=d2<(row.leave+3.9)**2&&(mirror||row.enter<=3.9||d2>(row.enter-3.9)**2)
        }
        if(visible)n++;
        if(visible!==row[key]){row[key]=visible;changed=true}
      }
      if(!changed&&n===b.userData.total)continue;
      b.count=0;
      for(let i=0;i<count;i++){
        const row=batch.rows[i];
        if(row[key])push(b,row.item,row.m,row.leave===undefined?undefined:row.enter,row.leave)
      }
      upload(b)
    }
  }
  function prepareReflection(eye){
    if(!eye.layers.isEnabled(5))return;
    selectInstances(eye,reflected)
  }
  // Stream only the neighbourhood surrounding the active camera, including
  // the sun-facing forest behind it so the shadow and mirror passes agree.
  function update(time,camera,quality=2,load=0){
    wind.value=time;
    const x=camera.position.x,z=camera.position.z;
    const useCull=camera.isPerspectiveCamera;
    if(useCull)front.set(0,0,-1).applyQuaternion(camera.quaternion);
    const pitch=useCull?Math.abs(front.y):0;
    front.y=0;front.normalize();
    const fx=useCull?front.x:0,fz=useCull?front.z:0;
    // Move the real-branch / multiview boundary through its existing dither
    // transition. The near trees and the full forest horizon stay in place.
    const branch=51+quality*17-[0,10,21,29][load],under=43+quality*13-[0,6,13,18][load];
    if(prevQ!==quality||!load&&(!state.started||options.inspect)){
      branchRange=branch;underRange=under
    }else{
      branchRange+=clamp(branch-branchRange,-.8,.43);
      underRange+=clamp(under-underRange,-.66,.41)
    }
    if(prevQ===quality&&Math.abs(previousBranch-branchRange)<1&&Math.abs(previousUnder-underRange)<1&&
        (x-prevX)**2+(z-prevZ)**2<4&&(fx-lastFX)**2+(fz-lastFZ)**2<.0036&&
        Math.abs(lastFov-camera.fov)<.52&&Math.abs(lastAspect-camera.aspect)<.012&&Math.abs(pitch-lastPitch)<.026&&
        sun.target.position.distanceToSquared(shadowFocus)<4)return selectInstances(camera);
    moveShadowGate();
    lastFov=camera.fov;lastAspect=camera.aspect;lastPitch=pitch;
    lastFX=fx;lastFZ=fz;
    // Project the top and bottom corners of the camera frustum into XZ.
    // When the optical axis approaches vertical the film gate can see trees
    // behind the camera's XZ bearing as well as those ahead of it.
    const slope=useCull?Math.tan(camera.fov*Math.PI/360):0;
    const axial=Math.sqrt(Math.max(0,1-pitch*pitch))-slope*pitch;
    const cone=useCull&&axial>.02?Math.cos(Math.atan2(slope*camera.aspect,axial)+.154):-1;
    prevX=x;prevZ=z;prevQ=quality;
    for(const b of shared)b.count=0;
    for(const batch of primary.values())batch.count=0;
    for(const b of sunTrees)b.count=0;
    const near=previousBranch=branchRange,range=[423,692,979][quality],close=previousUnder=underRange;
    grassReach.value=close;forestReach.value=range;
    const detail=useCull?[12,18,26][quality]:0;
    const reflTail=closeTrees,mirrorTail=reflections;
    reflTail.length=mirrorTail.length=0;
    // Near trees have a separate full-detail mesh in the main view only.
    for(const cell of woodCells(x,z,range,fx,fz,cone))for(const p of cell.items){
      const dx=p.x-x,dz=p.z-z,d2=dx*dx+dz*dz;
      const small=p.id===5;
      if(d2>range*range||small&&d2>156*156)continue;
      const ahead=dx*fx+dz*fz,d=Math.sqrt(d2);
      const toward=!useCull||ahead+p.radius+3.6>=cone*d;
      const span=near*p.lod*(small?.441:1),full=detail*p.lod*(small?.675:1);
      const far=small?147:range+12;
      if(toward&&d>=span-6)push(cards,p,p.m,span,far);
      else if(d<173)mirrorTail.push(p);
      if(d>span+6)continue;
      if(toward){
        if(d<full+6&&useCull)candidate(trunkMeshes[p.model],p,p.m,full);
        if(d>full-6||!useCull)candidate(middle[p.model],p,p.m,span,full);
        else reflTail.push(p)
      }
      if((toward||!small||d<32)&&reachesSun(p))cast(p)
    }
    for(const cell of floorCells(x,z,close))for(const p of cell.items){
      const dx=p.x-x,dz=p.z-z,d2=dx*dx+dz*dz,full=detail*.71;
      if(d2>close*close)continue;
      if(dx*fx+dz*fz+3.7<cone*Math.sqrt(d2))continue;
      if(reachesSun(p))cast(p);
      if(d2<(full+6)**2&&useCull)candidate(trunkMeshes[p.model],p,p.m,full);
      if(d2>(full-6)**2||!useCull)candidate(middle[p.model],p,p.m,close-6,full);
      else reflTail.push(p)
    }
    for(const batch of reflected.values())batch.mainCount=batch.count;
    for(const p of reflTail)candidate(middle[p.model],p,p.m,180);
    for(const b of sunTrees){
      b.userData.total=b.count;
      b.visible=b.count>0;
      if(!b.visible)continue;
      b.instanceMatrix.clearUpdateRanges();b.instanceMatrix.addUpdateRange(0,b.count*16);
      b.instanceMatrix.needsUpdate=true
    }
    cards.userData.primary=cards.count;
    for(const p of mirrorTail)push(cards,p,p.m,-20,p.id===5?147:range+12);
    const grassDetail=[7,11,17][quality]**2;
    for(const cell of grassCells(x,z,close))for(const p of cell.items){
      const d2=(x-p.x)**2+(z-p.z)**2;
      // Patch radius, wind displacement and up to two metres of travel
      // between stream updates all fit inside this guard band.
      if(d2>close*close||(p.x-x)*fx+(p.z-z)*fz+4.5<cone*Math.sqrt(d2))continue;
      if(p.slot===2){if(d2<34*34)candidate(wayside,p,p.m)}
      else {
        candidate((d2<grassDetail?fineGrass:blades)[p.slot],p,p.m);
        if(d2<(close-1)**2)candidate(tufts,p,p.tuftM)
      }
    }
    for(const cell of litterCells(x,z,38))for(const p of cell.items){
      const dx=p.x-x,dz=p.z-z,d2=dx*dx+dz*dz;
      if(d2<38*38&&dx*fx+dz*fz+5>=cone*Math.sqrt(d2))candidate(fall,p,p.m)
    }
    for(const cell of rockCells(x,z,225))for(const p of cell.items)
      if((x-p.x)**2+(z-p.z)**2<225*225)push(boulders,p,p.m);
    for(const b of shared)upload(b);
    selectInstances(camera)
  }
  // The grid has almost no close foliage. Prime each dormant material and
  // vertex layout in the real HDR pass, including its multisample variant.
  // An instance below the valley issues a draw but never covers a pixel.
  function warm(){
    // Colour and sun use distinct programs. Prepare the fern and stump
    // depth variants before the moving light reaches the first forest.
    const missing=allBuffers.filter(b=>!b.visible);
    const below=new THREE.Matrix4().makeTranslation(0,-20000,0);
    for(const b of missing){
      b.setMatrixAt(0,below);b.instanceMatrix.needsUpdate=true;
      b.visible=true;b.count=1;
      if(b.userData.primary===0)b.userData.primary=1
    }
    return ()=>{
      for(const b of missing){
        b.visible=false;b.count=0;
        if(b.userData.primary===1)b.userData.primary=0
      }
    }
  }
  update(0,{position:V(0,2,20)},2);
  const allBuffers=buffers.concat(sunTrees);
  return Object.assign(update,{warm,prepareReflection,layout:()=>({buffers:allBuffers,trunkMeshes,middle,mirrorTrees,plants,understory,fall,debris,tufts,woods,grasses,blades,fineGrass,wayside,rocks,boulders})});
}


// Aurora Serra 1.4 i.e. / dimensions in metres, origin midway between contact patches
