// The surveyed scene and offline photo foliage use the same metric roots.
// Keep the existing woodland library for ferns and bark.
// The complete loop uses 48 m canopy sectors and 10 m grass tiles. Only
// cells within the camera, mirror or sun range are expanded into instances.
async function makeKarussellForest(scene) {
 const T = THREE;
 const bytes = window.krRuntime['vd-woodland'];
 const binary = Uint8Array.fromBase64 ? Uint8Array.fromBase64(bytes) : Uint8Array.from(atob(bytes), c => c.charCodeAt(0));
 const buffer = binary.buffer;
 const textSize = new DataView(buffer).getUint32(0, true);
 const library = JSON.parse(new TextDecoder().decode(binary.subarray(4, 4 + textSize)));
 if (library.version !== 2) throw Error('Karussell requires woodland geometry v2');
 if(!K.ringTrees||K.ringTrees.length%7||K.ringSward.length%7||K.krMeadow.length%7)
    throw Error('Invalid Nordschleife plant table');
 // Geometry and maps are preprocessed from the packed Poly Haven models.
 // The road and mirror views share eight views of each specimen.
 const botany={...scans},loader=new T.TextureLoader();
 const photoSources={woodland:'krLeafAtlas',woodlandN:'krLeafShape',sprig:'krLeafSprays',trunk:'krTrunkSkin'};
 for(let i=2;i<6;i++)photoSources['shoot'+i]='krBranch'+i;
 await Promise.all(Object.entries(photoSources).map(async([name,key])=>{
   const src=K[key];
   if(!src)throw Error('Missing photographic forest asset '+key);
   const url=URL.createObjectURL(new Blob([src],{type:'image/webp'}));
   try{
     const tex=await loader.loadAsync(url);
     tex.name='Eifel / '+name;
     tex.anisotropy=name.startsWith('woodland')?1:Math.min(4,renderer.capabilities.getMaxAnisotropy());
     if(name!=='woodlandN')tex.colorSpace=T.SRGBColorSpace;
     botany[name]=tex;
   }finally{URL.revokeObjectURL(url)}
 }));
 botany.trunk.wrapS=botany.trunk.wrapT=T.RepeatWrapping;
 botany.trunkN=scans.barkN;
 const models=[],table=K.krTreeMeshes;
 for(let i=0,v=0,f=0;i<table.length;i+=5){
    const [id,level,n,t,trunk]=table.subarray(i,i+5);
    const xyz=new Float32Array(n*3),nor=new Float32Array(n*3),uv=new Float32Array(n*2),rgb=new Float32Array(n*3);
    const source=K.krTreeVertices;
    const faces=K.krTreeFaces.subarray(f,f+t*3);
    let bark=0;
    for(let j=0;j<trunk*3;j++)bark=Math.max(bark,faces[j]+1);
    for(let j=0;j<n;j++,v+=9){
       const isBark=j<bark;
       const ao=source[v+8]/250;
       for(let k=0;k<3;k++){
          xyz[3*j+k]=source[v+k]*.00005;
          nor[3*j+k]=source[v+3+k]/127;
          rgb[3*j+k]=ao;
       }
       uv[j*2]=source[v+6]*(isBark?3:1)/16383;
       uv[j*2+1]=source[v+7]*(isBark?10:1)/16383;
    }
    if(!models[id])models[id]=[];
    models[id][level]=()=>{
       const g=new T.BufferGeometry();
       g.setAttribute('position',new T.BufferAttribute(xyz,3));
       g.setAttribute('normal',new T.BufferAttribute(nor,3));
       g.setAttribute('color',new T.BufferAttribute(rgb,3));
       g.setAttribute('uv',new T.BufferAttribute(uv,2));
       g.setIndex(new T.BufferAttribute(faces,1));
       if(trunk){g.addGroup(0,trunk*3,0);g.addGroup(trunk*3,(t-trunk)*3,1)}
       return g;
    };
    f+=t*3;
 }
 const photoIndex=[0,1,0,-1,-1,-1,-1,-1,2,3,4,-1,5,6,7];
 const photoTag=['sprig','sprig','shoot2','shoot2','shoot2','sprig','sprig','sprig'];
 const rowFor='float krRow(float id){return id<7.5?mod(id,2.):(id<11.5?id-6.:id-7.);}';
 const wind = {value:0},telephoto={value:0};
 const hasSunMap=!!maps.sunlight;
 const eye = new T.Vector3(), frustum = new T.Frustum(), clip = new T.Matrix4();
 const root = new T.Group();
 root.name = 'Nordschleife / Eifel woodland';
 scene.add(root);
 const random = rng(54523);
 const mats = new Map(), batches = [];
 const shaderBase = `
   attribute vec4 krBand;
   varying vec3 krFade;
   varying float krShade;
   uniform float krClock,krLens;
   uniform sampler2D krFloorLight;`;
 const cardsVS = rowFor+`
   varying vec4 krAtlas;
   varying float krWeight;
   varying vec2 krFace;`;
 const sway = `
   vec3 krBase=instanceMatrix[3].xyz;
   float krDistance=distance(cameraPosition.xz,krBase.xz);
   float krShift=mix(1.16,2.85,smoothstep(2.,12.,instanceMatrix[1].y));
   krFade=vec3(smoothstep(krBand.x-krShift,krBand.x+krShift,krDistance),
               smoothstep(krBand.y-krShift,krBand.y+krShift,krDistance),krDistance);
   if(krBand.y>340.)krFade.y=smoothstep(krBand.y-117.,krBand.y,krDistance);
   krShade=1.;
   vec2 krW=normalize(vec2(dot(vec2(.91,.41),instanceMatrix[0].xz),dot(vec2(.91,.41),instanceMatrix[2].xz))+.0001);
   float krGust=sin(dot(krBase.xz,vec2(.116,.053))+krClock*1.37)+.32*sin(dot(krBase.xz,vec2(-.115,.31))+krClock*2.55+position.y*7.2);
   transformed.xz+=krW*krGust*pow(max(position.y-.03,0.),2.)*mix(.013,.004,smoothstep(.45,4.,instanceMatrix[1].y));`;
 const atlas = `
   vec2 krRay=cameraPosition.xz-instanceMatrix[3].xz;
   vec2 krEye=normalize(vec2(dot(krRay,instanceMatrix[0].xz),dot(krRay,instanceMatrix[2].xz))+.00001);
   // Retain the densely sampled interior behind the separate 3D branch tips.
   float krCore=(1.-krFade.x)*(1.-smoothstep(7.5,8.,krBand.z));
   transformed.xz=vec2(krEye.y,-krEye.x)*position.x*(1.-krCore*.13)-krEye*.065*krCore;
   transformed.y*=1.-.045*krCore;
   krFade.x=mix(1.,krFade.x,max(krLens,step(7.5,krBand.z)));
   float az=atan(krEye.x,krEye.y)*1.273239545+8.;
   float a=floor(az);
   vec2 ua=mod(vec2(a,a+1.),8.)+uv.x;
   vec2 vv=vec2(7.-krRow(krBand.z)+uv.y);
   krAtlas=vec4(ua.x,vv.x,ua.y,vv.y)*.125;
   krWeight=smoothstep(.23,.77,fract(az));
   krFace=normalize(krRay+vec2(.0001));
`;
 // Vary silhouette independently of the atlas azimuth. A single height
 // profile is shared by branch geometry, sprites and solar silhouettes.
 const shape=`
   float krRoom=fract(krBand.w)*2.;
   float krSeed=dot(krBase.xz,vec2(.2193,.971));
   float krPine=step(7.5,krBand.z)*(1.-step(10.5,krBand.z));
   float krH=position.y*mix(1.,3.3,step(15.5,krBand.z));
   float krScale=1.+krRoom*(.057*sin(krSeed+krH*8.1)+.038*cos(krSeed*3.01-krH*17.37)
       +(.043+.064*krPine)*sin(krSeed*.431)*smoothstep(.35,.93,krH));
   transformed.xz*=krScale;`;
 const crown=shape+`
   float krSky=floor(krBand.w)*.00392157;
   float krTop=smoothstep(.135,1.035,krH);
   float krContact=mix(.67,.33,krSky);
   krShade=mix(krContact,1.08-.088*krSky,krTop);
   // Sky and direct transmission at each surveyed root. Understorey shrubs
   // remain in the shade of taller trees even near their own top leaves.
   ${hasSunMap?`
   vec2 krRootUV=(vec2(krBase.x,-krBase.z)+vec2(3200.,2048.))/vec2(6528.,5248.);
   vec2 krTrans=texture2D(krFloorLight,krRootUV).rg;
   vec2 krMargin=min(krRootUV,1.-krRootUV);
   float krMeasured=smoothstep(.005,.057,min(krMargin.x,krMargin.y));
   float krCover=mix(.69,.29+.32*krTrans.g+.39*krTrans.r,krMeasured);
   float krRises=mix(smoothstep(.37,1.1,krH),.27*krTop,step(11.5,krBand.z));
   krShade*=mix(krCover,1.,krRises);`:''}
   krShade*=1.+.066*sin(krSeed*1.2+krH*12.)+.033*sin(krSeed*.91+krH*28.);`;
 // The far slope uses the same atmospheric falloff as its canopy. Keep
 // the skyline darker than the sky at long sight lines over the valley.
 function haze(sh){
   sh.fragmentShader=sh.fragmentShader.replace('#include <fog_fragment>',ringHazeGLSL);
 }
 function material(type, tag, close=false) {
   const id=type+'-'+tag+'-'+Number(close);
   if(mats.has(id))return mats.get(id);
   const far=type==='card', bark=type==='bark', grass=type==='grass', floor=type==='herb';
   const mat=new T.MeshLambertMaterial({
     vertexColors:true, side:T.DoubleSide, shadowSide:T.DoubleSide,
     map:botany[tag]||null, alphaTest:grass?(tag?.34:0):floor||bark?0:far?.195:tag==='shoot2'?.185:.273,
     normalMap:bark&&close?botany[tag+'N']:null,
     normalScale:new T.Vector2(.62,.62)
   });
   mat.name='Eifel / '+id;
   mat.customProgramCacheKey=()=> 'kr-woods-4-'+id;
   mat.onBeforeCompile=sh=>{
    haze(sh);
    sh.uniforms.krClock=wind;sh.uniforms.krLens=telephoto;
    if(hasSunMap)sh.uniforms.krFloorLight={value:maps.sunlight};
    sh.uniforms.krSun={value:sunDir};
    let header=far?cardsVS:'';
    sh.vertexShader=header+shaderBase+'\n'+sh.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n'+sway+(far?atlas:'')+(grass||floor?`
        transformed.y=mix(transformed.y,-.17,krFade.y);
        transformed.xz+=.066*max(transformed.y,0.)*vec2(.74,.35)*krGust*smoothstep(.047,.22,instanceMatrix[1].y);`:crown));
    sh.fragmentShader=header+'varying vec3 krFade; varying float krShade; uniform vec3 krSun;\n'+sh.fragmentShader;
    if(!grass&&!floor){
      sh.fragmentShader=sh.fragmentShader.replace('#include <alphatest_fragment>',`
        #include <alphatest_fragment>
        float maskKR=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005838))));
        if(maskKR>=krFade.x||maskKR<krFade.y)discard;`);
    }
    if(far){
      sh.uniforms.krAtlasN={value:botany.woodlandN};
      sh.fragmentShader='uniform sampler2D krAtlasN;\n'+sh.fragmentShader
       .replace('#include <map_fragment>',`
         vec4 krA=texture2D(map,krAtlas.xy,-.47),krB=texture2D(map,krAtlas.zw,-.47);
         vec2 krC=vec2((1.-krWeight)*krA.a,krWeight*krB.a);
         float alphaKR=krC.x+krC.y;
         krC/=max(alphaKR,.001);
         diffuseColor*=vec4((krC.x*krA.rgb+krC.y*krB.rgb)*vec3(.55,.575,.54),alphaKR);`)
       .replace('#include <normal_fragment_maps>',`
         vec3 krNA=texture2D(krAtlasN,krAtlas.xy,-.26).xyz*2.-1.;
         vec3 krNB=texture2D(krAtlasN,krAtlas.zw,-.26).xyz*2.-1.;
         vec3 krN=normalize(krNA*krC.x+krNB*krC.y+vec3(0.,.18,.16));
         vec2 krD=vec2(krFace.y,-krFace.x)*krN.x+krFace*krN.z;
         normal=mat3(viewMatrix)*vec3(krD.x,krN.y,krD.y);`);
    }else if(!bark){
      sh.fragmentShader=sh.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal*=faceDirection;');
    }
    if(bark){
     sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight*=mix(.47,1.,krShade);\n#include <opaque_fragment>');
    }else if(grass||floor){
     sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
        outgoingLight+=diffuseColor.rgb*vec3(.263,.265,.201);
        #include <opaque_fragment>`);
    }else{
     sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 krLight=mat3(viewMatrix)*krSun;
        float back=pow(max(0.,dot(normalize(-vViewPosition),krLight)),4.);
        float thin=smoothstep(.001,.071,diffuseColor.g-.62*diffuseColor.r);
        outgoingLight+=diffuseColor.rgb*vec3(1.,.91,.61)*thin*(.129+max(-dot(normal,krLight),0.)*.068+back*.24);
        outgoingLight=mix(outgoingLight,vec3(dot(outgoingLight,vec3(.2126,.7152,.0722))),thin*.235);
        outgoingLight=outgoingLight*krShade+vec3(.0045,.0068,.0082);
        #include <opaque_fragment>`);
    }
   };
   if((grass||floor)&&typeof useTrackLight==='function'&&maps.sunlight)useTrackLight(mat,'terrain');
   mats.set(id,mat);
   return mat;
 }
 // Keep a separate draw prefix for the camera and the light. The shadow
 // renderer calls onBeforeShadow, not onBeforeRender. Thus trees behind a
 // car can cast across its path without shading every hidden leaf twice.
 function batch(name,g,mat,max,order,shadow=false,main=true) {
   const m=new T.InstancedMesh(g,mat,max);
   m.instanceMatrix.setUsage(T.DynamicDrawUsage);
   m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(max*3),3).setUsage(T.DynamicDrawUsage);
   const band=new T.InstancedBufferAttribute(new Float32Array(max*4),4).setUsage(T.DynamicDrawUsage);
   g.setAttribute('krBand',band);
   m.name=name;m.frustumCulled=false;m.renderOrder=order;m.castShadow=shadow;m.receiveShadow=true;
   if(main)m.layers.set(4);
   m.count=0;root.add(m);
   const b={m,band,visible:0,total:0,shadowOnly:shadow};
   if(shadow){
     m.onBeforeRender=()=>{m.count=b.visible};
     m.onAfterRender=()=>{m.count=b.total};
   }
   batches.push(b);return b
 }
 function decode(level){
    const {offset,n,t,split,barkCount}=level;
    const start=4+textSize+textSize%2+offset,g=new T.BufferGeometry();
    const p=new Int16Array(buffer,start,n*3);
    const normals=new Int8Array(buffer,start+n*6,n*3);
    const rgb=new Uint8Array(buffer,start+n*9,3*n);
    const uv=new Int16Array(buffer,start+12*n,n*2);
    g.setAttribute('position',new T.BufferAttribute(Float32Array.from(p,x=>x/20000),3));
    g.setAttribute('normal',new T.BufferAttribute(normals,3,true));
    g.setAttribute('color',new T.BufferAttribute(Float32Array.from(rgb,x=>x*.01),3));
    g.setAttribute('uv',new T.BufferAttribute(Float32Array.from(uv,(v,i)=>v/(i<2*barkCount?1024:29000)),2));
    g.setIndex(new T.BufferAttribute(new Uint16Array(buffer,start+16*n,t),1));
    if(split>0&&split<t){g.addGroup(0,split,0);g.addGroup(split,t-split,1)}
    return g;
 }
 const trees=K.ringTrees,count=Math.min(40000,trees.length/7);
 const cells=[],sizes=new Uint32Array(library.details.length);
 for(let i=0;i<trees.length;i+=7){
   const bx=Math.floor(trees[i]/384),bz=Math.floor(trees[i+2]/384),key=bx+bz*208;
   let cell=cells.at(-1);
   if(!cell||cell.key!==key){
      cell={first:i,end:i,key,x:48*bx+24,z:48*bz+24,min:Infinity,max:-Infinity,
            high:false,items:null,seen:0};
      cells.push(cell)
   }
   const id=trees[i+6],base=trees[i+1]*.01;
   sizes[id]++;
   cell.min=Math.min(cell.min,base);cell.max=Math.max(cell.max,base+trees[i+4]*.002);
   cell.end=i+7;
   if(id<12)cell.high=true;
 }
 // Only a few thousand nearby plants of any one type can intersect a
 // 170 m sphere, including the dense surveyed Karussell clearing.
 for(let j=0;j<sizes.length;j++)sizes[j]=Math.min(sizes[j],j>=12?2800:1700);
 for(const c of cells){
   c.box=new T.Box3(new T.Vector3(c.x-46,c.min-2,c.z-46),new T.Vector3(c.x+46,c.max+2,c.z+46))
 }
 const species=library.details.map(({name,bark,levels},id)=>{
   if(!sizes[id])return null;
   const index=photoIndex[id],photo=models[index];
   const full=photo?photo[0]():decode(levels[0]),mid=photo?photo[1]():decode(levels[1]);
   full.computeBoundingBox();
   const dims=full.boundingBox.getSize(new T.Vector3());
   const tier=(g,close)=>{
     const base=material(id>=16?'leaf':'bark',id>=16?bark:'trunk',close);
     const mats=g.groups.length?[base,material('leaf',photoTag[index],close)]:base;
     return batch(name+' • '+(close?'near':'distance'),g,mats,sizes[id],close?9:10)
   };
   const near=tier(full,true),distance=tier(mid,false);
   // Separate the shadow list so view-dependent frustum culling cannot erase a
   // shadow falling in front of the driver. Only the draw count changes.
   let caster=null;
   if(id<16){
     const dup=new T.BufferGeometry();
     dup.attributes={...mid.attributes};dup.setIndex(mid.index);dup.groups=mid.groups;
     caster=batch(name+' • shadow',dup,distance.m.material,sizes[id],15,true);
     caster.m.receiveShadow=false;
   }
   return {w:photo?1:(dims.x+dims.z)*.5,h:photo?1:full.boundingBox.max.y,near,mid:distance,caster};
 });
 const cardGeo=new T.PlaneGeometry(1.84,1.16,1,7);
 cardGeo.translate(0,.5,0);
 cardGeo.setAttribute('color',new T.Float32BufferAttribute(new Float32Array(cardGeo.attributes.position.count*3).fill(1.07),3));
 const cards=batch('Eifel / distant crowns',cardGeo,material('card','woodland'),count,11,false,false);
 botany.woodland.anisotropy=botany.woodlandN.anisotropy=1;
 // The far tree layer projects its cut-out from the solar azimuth. The
 // image is stable when the player pans, looks back or changes the chase lens.
 const shadowPlane=new T.PlaneGeometry(1.84,1.16,1,6);
 shadowPlane.translate(0,.5,0);
 const canopyShadow=batch('Eifel / solar silhouettes',shadowPlane,new T.MeshBasicMaterial({
   map:botany.woodland,alphaTest:.39,colorWrite:false,depthWrite:false,side:T.DoubleSide,shadowSide:T.DoubleSide
 }),Math.min(7900,count),15,true);
 canopyShadow.m.receiveShadow=false;
 const shadowDepth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,alphaTest:.39,map:botany.woodland,side:T.DoubleSide});
 shadowDepth.customProgramCacheKey=()=> 'kr-shadow-4';
 shadowDepth.onBeforeCompile=sh=>{
    sh.vertexShader=rowFor+'attribute vec4 krBand;\n'+sh.vertexShader.replace('#include <uv_vertex>',`
        #include <uv_vertex>
        vec2 kTile=vec2(krBand.y,7.-krRow(krBand.z));
        vMapUv=(kTile+uv)*.125;`)
        .replace('#include <begin_vertex>','#include <begin_vertex>\nvec3 krBase=instanceMatrix[3].xyz;\n'+shape);
 };
 canopyShadow.m.customDepthMaterial=shadowDepth;
 const sunAngle=Math.atan2(sunDir.x,sunDir.z);

 const mat4=new T.Matrix4();
 const decoded=new Set();
 function itemsIn(cell,serial){
   cell.seen=serial;
   if(cell.items)return cell.items;
   decoded.add(cell);
   const wood=cell.items=[];
   // A per-cell stream preserves the exact tree when it re-enters view.
   const random=rng(734561+cell.key);
   for(let i=cell.first;i<cell.end;i+=7){
    const x=trees[i]*.125,z=trees[i+2]*.125,id=trees[i+6],model=species[id];
    const h=trees[i+4]*.002,w=trees[i+3]*.002;
    const hScale=h/model.h,wScale=w/model.w;
    const y=trees[i+1]*.01-Math.min(.14,h*(id>=12?.097:.049));
    const effect=noise2(x*.087+5.8,z*.087+4.6);
    const sunny=smooth(.37,.82,effect);
    const ci=4*(i/7);
    const shelter=K.ringCrowns[ci]??182,room=(K.ringCrowns[ci+3]??218)/255;
    const profile=shelter+.5*room;
    // Orthophoto ratios retain local cool and warm groups while leaving
    // direct sunlight, shadows and atmospheric depth to the renderer.
    const key=3*(i/7),palette=K.ringChroma;
    const warmth=palette?(palette[key]-128)/127:0;
    const cool=palette?(palette[key+1]-128)/127:0;
    const lum=palette?(palette[key+2]-128)/127:0;
    const multiplier=(.815+random()*.32)*(1.+lum*.19);
    const color=new T.Color().setRGB(1.04+sunny*.21+warmth*.278,
      .968+sunny*.082,1.03-sunny*.086+cool*.27).multiplyScalar(multiplier);
    if(id>=8&&id<=10)color.multiply(new T.Color().setRGB(.96,1.03,1.09));
    const angle=trees[i+5]*.0001;
    mat4.makeRotationY(angle).scale(new T.Vector3(wScale,hScale,wScale)).setPosition(x,y,z);
    const bounds=new T.Sphere(new T.Vector3(x,y+h*.47,z),Math.hypot(h*.62,w*.77)+.7);
    const shadowMatrix=new T.Matrix4().makeRotationY(sunAngle)
      .scale(new T.Vector3(wScale,hScale,wScale)).setPosition(x,y,z);
    // Crown eccentricity shifts the upper branches without shifting roots.
    // Matrix shear is shared by the real mesh and both silhouette passes.
    const lean=Math.min(w*.14,h*.047)*room;
    const east=(((K.ringCrowns[ci+1]??128)-128)/124+.37*Math.cos(angle*2.1))*lean;
    const south=(((K.ringCrowns[ci+2]??128)-128)/124+.37*Math.sin(angle*2.1))*lean;
    mat4.elements[4]=shadowMatrix.elements[4]=east;
    mat4.elements[6]=shadowMatrix.elements[6]=south;
    const shadowView=(Math.round((sunAngle-angle)*4/Math.PI)+16)%8;
    const isolated=(1.-smooth(.675,.885,shelter/255))*smooth(6.,14.,h);
    wood.push({x,y,z,h,w,id,model,color,bounds,profile,isolated,room,matrix:mat4.clone(),shadowMatrix,shadowView,bias:.87+random()*.24});
 }
   return wood;
 }
 // Wind-bent fine fescue. Separate near and medium layers keep a continuous
 // distribution as the tall blades are joined by shorter folded leaves.
 function meadowBlade(close){
   const xyz=[],norm=[],rgb=[],ix=[];
   for(let i=0;i<(close?9:10);i++){
      const az=random()*Math.PI*2,angle=az+random()*1.98-.99;
      const r=Math.sqrt(random())*(close?.533:.43),c=Math.cos(angle),s=Math.sin(angle);
      const x=Math.cos(az)*r,z=Math.sin(az)*r,y=(close?.43:.55)+.51*random();
      const bend=.118+random()*.288,w=close?.005+random()*.006:.006+random()*.007;
      const lean=random()*.19-.095,clipped=random()<.42,arc=.16+random()*.33;
      const dry=random()**2.4,base=xyz.length/3;
      function leaf(t,a,light){
        const curl=.73*t*t*(close?1:.55),ac=Math.cos(angle+curl),as=Math.sin(angle+curl);
        xyz.push(x+w*ac*a-bend*s*t*t+lean*t*c,y*(t-arc*t*t*t)-.113,z+w*as*a+bend*c*t*t+lean*t*s);
        const tilt=.34+.36*t;
        norm.push(-as*tilt,Math.sqrt(1.-tilt*tilt),ac*tilt);
        rgb.push(light*(.089+.154*dry),light*(.123+.069*dry),light*(.034+.057*dry))
      }
      leaf(0,-1,.53);leaf(0,1,.53);leaf(.5,-.84,.92);leaf(.5,.84,.92);
      if(close){
         leaf(.78,-.57,1.18);leaf(.78,.57,1.18);leaf(1,clipped?.31:0,1.37);
         for(const j of [0,1,2,1,3,2,2,3,4,3,5,4,4,5,6])ix.push(j+base);
      }else{
         leaf(1,clipped?.39:0,1.34);
         for(const j of [0,1,2,1,3,2,2,3,4])ix.push(j+base);
      }
   }
   const g=new T.BufferGeometry();
   for(const [name,a] of Object.entries({position:xyz,normal:norm,color:rgb}))
      g.setAttribute(name,new T.Float32BufferAttribute(a,3));
   g.setIndex(ix);return g;
 }
 const meadow=K.krMeadow,turf=K.krTurf;
 const grass=batch('Eifel / fescue and dry blades',meadowBlade(false),material('grass',''),Math.min(60000,meadow.length/7),8);
 const shoots=batch('Eifel / curled grass tips',meadowBlade(true),material('grass',''),11000,8);
 const grassDetail=Array.from({length:7},(_,j)=>{
    const geo=models[8+j][0]();
    const key=j<3?'shoot4':j<6?'shoot5':'shoot3';
    return batch('Eifel / field grass '+j,geo,material('grass',key),j===6?250:4100,8);
 });
 const floor=[],herbs=K.krHerbs,totals=new Uint16Array(5);
 for(let k=6;k<K.krFloor.length;k+=10)totals[K.krFloor[k]]++;
 for(let start=0,kind=0;start<herbs.length;kind++){
   const n=herbs[start++],m=herbs[start++];
   const xyz=new Float32Array(n*3),rgb=new Float32Array(n*3);
   for(let i=0;i<n;i++){
      for(let j=0;j<3;j++)xyz[i*3+j]=herbs[start++]*.0001;
      for(let j=0;j<3;j++)rgb[i*3+j]=herbs[start++]*.0001;
   }
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.BufferAttribute(xyz,3));g.setAttribute('color',new T.BufferAttribute(rgb,3));
   g.setIndex(new T.BufferAttribute(Uint16Array.from(herbs.subarray(start,start+m)),1));start+=m;
   g.computeVertexNormals();
   floor.push(batch('Eifel / '+['dry leaves','twigs','wood sorrel','seed heads','daisies'][kind],g,material('herb',''),totals[kind]+330,8));
 }
 // Preserve the closely sampled infield and its original herb layer.
 const plots=new Map();
 function meadowTiles(data,slope,local){
   const factor=local?.01:.125;
   const dx=local?1783.2:0,dy=local?75:0,dz=local?-1925.4:0;
   let block;
   for(let i=0;i<data.length;i+=7){
      const ix=Math.floor(data[i]*factor/10),iz=Math.floor(data[i+2]*factor/10);
      const cell=ix+1024*iz;
      if(!block||block.key!==cell){
        const x=10*ix+5+dx,z=10*iz+5+dz;
        block={key:cell,first:i,end:i,x,z,data,slope,factor,dx,dy,dz,local};
        const cluster=Math.floor(x/60)+Math.floor(z/60)*160;
        if(!plots.has(cluster))plots.set(cluster,[]);
        plots.get(cluster).push(block);
      }
      block.end=i+7;
   }
 }
 meadowTiles(meadow,turf,true);meadowTiles(K.ringSward,K.ringSlope,false);
 // Full-size and distant representations use complementary dither intervals.
 // Secondary cameras see the entire card list; the main pass uses a prefix.
 const farPrimary={value:1};
 const cardShader=cards.m.material.onBeforeCompile;
 cards.m.material.onBeforeCompile=sh=>{
    cardShader(sh);
    sh.uniforms.krPrimary=farPrimary;
    sh.vertexShader='uniform float krPrimary;\n'+sh.vertexShader.replace('vec2 krRay=', 'krFade.x=mix(1.,krFade.x,krPrimary); vec2 krRay=');
 };
 cards.m.onBeforeRender=(r,s,cam)=>{
    const isMain=cam===camera;
    farPrimary.value=isMain?1:0;
    cards.m.count=isMain?cards.visible:cards.total;
 };
 cards.m.onAfterRender=()=>{cards.m.count=cards.total};
 const reverseViews=[];
 function push(batch,p,enter,leave){
   if(batch.total>=batch.m.instanceMatrix.count)return;
   const slot=batch.total++;
   batch.m.setMatrixAt(slot,p.matrix);
   batch.m.setColorAt(slot,p.color);
   batch.band.setXYZW(slot,enter,leave,p.id,p.profile);
 }
 function upload(b){
   const m=b.m;
   m.count=b.total;m.visible=b.total>0;
   if(!m.visible)return;
   for(const a of [m.instanceMatrix,m.instanceColor,b.band]){
      a.clearUpdateRanges();a.addUpdateRange(0,m.count*a.itemSize);a.needsUpdate=true
   }
 }
 const point=new T.Vector3();
 // Local ground tangent tilts the whole patch, not just its centre.
 function plant(b,x,y,z,h,a,c,sx,sz,tone,dry,reach){
   const attr=b.m.instanceMatrix.array;
   if(b.total>=b.m.instanceMatrix.count)return;
   const slot=b.total++,k=16*slot;
   attr[k]=a;attr[k+1]=sx*a-sz*c;attr[k+2]=-c;attr[k+3]=0;
   attr[k+4]=0;attr[k+5]=h;attr[k+6]=0;attr[k+7]=0;
   attr[k+8]=c;attr[k+9]=sx*c+sz*a;attr[k+10]=a;attr[k+11]=0;
   attr[k+12]=x;attr[k+13]=y;attr[k+14]=z;attr[k+15]=1;
   b.m.instanceColor.setXYZ(slot,tone*(1.+dry*.22),tone,tone*(1.-dry*.047));
   b.band.setXYZW(slot,-12,reach,0,0)
 }
 function updateGrass(q){
   const range=[16,23,30][q],far=range+3,cellLimit=(far+7.5)**2;
   const bx=Math.floor(eye.x/60),bz=Math.floor(eye.z/60);
   for(let j=-1;j<=1;j++)for(let l=-1;l<=1;l++){
    const group=plots.get(bx+l+(bz+j)*160);
    if(!group)continue;
    for(const patch of group){
     const {data:meadow,slope:turf,factor,dx,dy,dz,local}=patch;
     if((patch.x-eye.x)**2+(patch.z-eye.z)**2>cellLimit)continue;
     for(let i=patch.first;i<patch.end;i+=7){
       const x=meadow[i]*factor+dx,z=meadow[i+2]*factor+dz;
       const distance=(x-eye.x)**2+(z-eye.z)**2;
       if(distance>far*far)continue;
       const index=i/7,k=4*index;
       const y=meadow[i+1]*.01+dy+(turf[k+2]-128)*.00005;
       point.set(x,y,z);
       if(!frustum.intersectsSphere(testGrass))continue;
       const key=index%13;
       const reach=range*(.63+.37*key/12);
       if(distance>(reach+3)**2)continue;
       const weed=meadow[i+6]===21;
       const w=Math.max(.109,meadow[i+3]*(local?(weed?.00173:.00307):.00181));
       const h=meadow[i+4]*(local?(weed?.00098:.00172):.00206);
       const angle=meadow[i+5]*.0001,a=Math.cos(angle)*w,c=Math.sin(angle)*w;
       const sx=(turf[k]-128)/150,sz=(turf[k+1]-128)/150;
       const light=(.83+.029*key)*(1.-turf[k+3]*.00143),dry=key/12;
       plant(grass,x,y-.002,z,h,a,c,sx,sz,light,dry,reach);
       if(!local && q>0 && distance<225){
          // Secondary shoots share the same surveyed root and slope.
          const innerW=weed?.68:.72;
          plant(grass,x,y-.003,z,h*.84,c*innerW,-a*innerW,sx,sz,light*.91,dry,12);
          if(q>1 && distance<80)
            plant(grass,x,y-.002,z,h*.71,-a*.81,-c*.81,sx,sz,light*1.065,dry,7);
       }
       const inner=[3,5.7,7.8][q]+key*.13+(local?0:1.9);
       if(q>0 && distance<(inner+3)**2)
           plant(shoots,x,y-.001,z,h*.93,a,c,sx,sz,light*.935,dry,inner);
       if(distance<(inner+2.4)**2 && q>0 && (weed||index%5<2||!local)){
          const leaf=weed&&index%31===0?6:weed?index%3:3+index%3;
          const spread=leaf===6?.52:weed?.54:.32;
          plant(grassDetail[leaf],x,y-.003,z,h*(weed?.83:.88),a*spread,c*spread,sx,sz,
                 light*(leaf===6?.8:.89),dry,inner-.62);
       }
       if(!local&&distance<175&&q>0&&index%19===0){
          const herb=turf[k+3]>120?index%3:(index%7===0?4:3);
          const scale=[.171,.226,.152,.144,.073][herb]/w;
          const stem=[.036,.04,.092,.197,.098][herb];
          plant(floor[herb],x,y-.003,z,stem,a*scale,c*scale,sx,sz,light*.89,0,10);
       }
     }
    }
   }
   if((eye.x-1803.2)**2+(eye.z+1945.4)**2>255**2)return;
   const layer=K.krFloor;
   for(let i=0;i<layer.length;i+=10){
      const x=layer[i]*.01+1783.2,z=layer[i+2]*.01-1925.4,kind=layer[i+6];
      const reach=(kind===3?1.3:1)*[6,10,13][q];
      if((x-eye.x)**2+(z-eye.z)**2>(reach+3)**2)continue;
      const y=layer[i+1]*.001+75;
      point.set(x,y,z);if(!frustum.intersectsSphere(testGrass))continue;
      const w=layer[i+3]*.001,h=layer[i+4]*.001,angle=layer[i+5]*.0001;
      const tone=(.87+.115*Math.sin(x*5.72+z*11.3))*(1.-.0004*layer[i+9]);
      plant(floor[kind],x,y-h*.048,z,h,w*Math.cos(angle),w*Math.sin(angle),
            layer[i+7]*.001,layer[i+8]*.001,tone,0,reach);
   }
 }
 const testGrass=new T.Sphere(point,.68);
 const shadeEast=new T.Vector3().crossVectors(new T.Vector3(0,1,0),sunDir).normalize();
 const shadeNorth=new T.Vector3().crossVectors(sunDir,shadeEast).normalize();
 const shadeOrigin=new T.Vector3(),lightPos=new T.Vector3();
 function casts(p){
   lightPos.copy(p.bounds.center).sub(shadeOrigin);
   return Math.abs(lightPos.dot(shadeEast))<43+p.w*.78&&Math.abs(lightPos.dot(shadeNorth))<40+p.bounds.radius;
 }
 const oldPos=new T.Vector3(1e5,1e5,1e5),oldDir=new T.Quaternion();
 let oldQuality=-1,oldFov=0,oldAspect=0,serial=0;
 function update(cam,quality,frame){
    cam.layers.enable(4);
    wind.value=frame*.0166667;
    eye.copy(cam.position);
    const target=typeof sun==='undefined'?eye:sun.target.position;
    if(quality===oldQuality && eye.distanceToSquared(oldPos)<.11 && Math.abs(oldDir.dot(cam.quaternion))>.999976
       && Math.abs(cam.fov-oldFov)<.23 && cam.aspect===oldAspect && target.distanceToSquared(shadeOrigin)<.49)return;
    oldQuality=quality;oldFov=cam.fov;oldAspect=cam.aspect;oldDir.copy(cam.quaternion);oldPos.copy(eye);
    shadeOrigin.copy(target);
    clip.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
    frustum.setFromProjectionMatrix(clip);
    reverseViews.length=0;
    for(const b of batches)b.total=0;
    // Increase real geometry with focal length. A low field of view can
    // expose individual branches even several rows into the woodland.
    const lens=telephoto.value=smooth(0.,1.,(46-cam.fov)/27);
    const detail=[8,14,21][quality]+[12,21,31][quality]*lens;
    const branches=[26,41,55][quality]+[21,37,61][quality]*lens;
    const ferns=[11,18,24][quality]+12*lens;
    serial++;
    const sight=[617,829,1040][quality];
    for(const cell of cells){
      const dd=(cell.x-eye.x)**2+(cell.z-eye.z)**2;
      if(dd>(cell.high?(sight+47)**2:180*180))continue;
      if(dd>251*251&&!frustum.intersectsBox(cell.box))continue;
      for(const p of itemsIn(cell,serial)){
      const d=Math.hypot(p.x-eye.x,p.z-eye.z);
      const fern=p.id>=16,shrub=p.id>=12&&!fern;
      const full=detail*p.bias*(fern?.42:shrub?.46+.31*lens:1);
      const span=fern?ferns:(branches+[0,14,32][quality]*p.isolated)*p.bias*(shrub?.47+.29*lens:1);
      const far=shrub?128:fern?ferns:sight*p.bias*.94;
      if(d>far+4)continue;
      const show=frustum.intersectsSphere(p.bounds);
      if(!fern){
        if(show&&(d>span-3.7||(p.id<8&&lens<.995)))push(cards,p,span,far);
        else if(d<213)reverseViews.push(p)
      }
      if(show && d<full+3.7)push(p.model.near,p,-8,full);
      if(castTrees&&!fern&&casts(p)){
        if(quality>0&&(p.room<.77||(!shrub&&p.h>16)))push(p.model.caster,p,-12,450);
        else{
           const slot=canopyShadow.total++;
           canopyShadow.m.setMatrixAt(slot,p.shadowMatrix);
           canopyShadow.band.setXYZW(slot,0,p.shadowView,p.id,p.profile);
        }
      }
      if(show&&d>=full-3.7&&d<span+3.7)push(p.model.mid,p,full,span);

    }
    }
    if(serial%48===0)for(const c of decoded){
       if(serial-c.seen>144){c.items=null;decoded.delete(c)}
    }
    updateGrass(quality);
    for(const b of batches)b.visible=b.shadowOnly?0:b.total;
    for(const p of reverseViews)push(cards,p,-12,p.id>=12?128:sight);
    for(const b of batches)upload(b)
 }
 let castTrees=true;
 function setCastShadow(enabled){
    if(castTrees===!!enabled)return;
    castTrees=!!enabled;oldQuality=-1;
    for(const caster of treeCasters)caster.castShadow=!!enabled;
    renderer.shadowMap.needsUpdate=true;
 }
 const treeCasters=batches.filter(b=>b.m.castShadow).map(b=>b.m);
 if(maps.sunlight)setCastShadow(false);
 return {update,root,setCastShadow};
}
