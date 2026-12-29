// A single set of textures and four contact positions feed all the terrain batches.
// The surface material is evaluated in the same survey coordinates as the wheels.
function makePavingSurface(style){
 const T=THREE,carFrame=new T.Vector4(1e4,1e4,0,1);
 const tyres=Array.from({length:4},()=>new T.Vector4(1e4,1e4,.17,.22));
 const uniforms={krCarFrame:{value:carFrame},krTires:{value:tyres}};
 for(const [name,value] of Object.entries({
    krField:maps.land,krGrass:maps.meadow,krGravel:maps.sand,krFloor:scans.humus,
    krPaint:maps.paint,krPatina:maps.patina,krLane:maps.lane,krMineral:maps.stone,krMineralNR:maps.stoneNR,krTraffic:maps.traffic,
    krAsphalt:scans.asphalt,krAsphaltNR:scans.asphaltNR,krStyle:style
 }))uniforms[name]={value};

 const base=`
   varying vec2 krLocal;
   uniform vec4 krCarFrame,krTires[4];
   uniform sampler2D krField,krGrass,krGravel,krFloor;
   float krSat(float v){return clamp(v,0.,1.);}
   float krRange(float a,float b,float c,float d,float v){return mix(c,d,krSat((v-a)/(b-a)));}
   float krNearOcclusion(vec2 p) {
     vec2 d=p-krCarFrame.xy;
     if(dot(d,d)>14.)return 1.;
     vec2 f=krCarFrame.zw,r=vec2(-f.y,f.x);
     vec2 body=vec2(dot(r,d),dot(f,d));
     float keel=dot(body*vec2(.94,.404),body*vec2(.94,.404));
     // Softer penumbra under the floor and a short, sharp contact
     // patch under each tyre. Sample the actual four suspension points.
     vec2 skirt=max(vec2(0.),abs(body+vec2(.0,.37))-vec2(.542,1.17));
     float shadowFloor=.79*exp(-dot(skirt,skirt)*6.7);
     float shade=max(shadowFloor,.89*exp(-1.67*keel));
     for(int i=0;i<4;i++){
       vec2 e=p-krTires[i].xy;
       vec2 tyre=vec2(dot(r,e),dot(f,e))/krTires[i].zw;
       float dd=dot(tyre,tyre);
       vec2 shoe=max(abs(tyre)-vec2(.52,.23),vec2(0.));
       float footprint=.66*exp(-3.76*dot(shoe,shoe))+.328*exp(-.55*dd);
       shade=max(shade,footprint);
     }
     return max(.052,1.-shade);
   }
   vec3 krLand(vec2 p){
     vec3 field=texture2D(krField,(p+140.)/320.).rgb;
     vec3 summer=texture2D(krGrass,p*.141).rgb;
     #ifdef KR_PAVING
     // The road mesh carries a narrow grass fringe. Reuse the grass scan on
     // that fringe and leave an extra sampler available on WebGL 2 devices.
     vec3 dry=summer;
     #else
     vec3 dry=texture2D(krGravel,p*.276).rgb;
     #endif
     vec3 twig=texture2D(krFloor,p*.214).rgb;
     vec3 color=mix(vec3(.146,.12,.061),vec3(.061,.099,.034),smoothstep(.22,.69,field.b));
     vec3 grass=mix(summer*vec3(.54,.75,.56),color,.62);
     grass*=mix(.61,1.23,smoothstep(.03,.78,field.b));
     grass*=mix(.69,1.32,krSat(twig.g*5.25));
     vec3 clay=dry*vec3(.97,.935,.91);
     return mix(mix(grass,twig*vec3(.83,.79,.69),field.r),clay,field.g*.96);
   }
 `;
 const surface=`
   varying vec2 krSD,krCell; varying float krPlate;
   uniform sampler2D krStyle,krLane,krPaint,krPatina,krMineral,krMineralNR,krAsphalt,krAsphaltNR,krTraffic;
   // The two metre aggregate scan carries exposed stone, laitance and porosity.
   // The second, rotated tap is deliberately not commensurate with the first.
   // This separates broad weather stains from grains in the original scan.
   vec3 krPaving(out float rough,out vec2 normalXY,out vec2 physical,out float relief){
     vec4 face=texture2D(krStyle,krCell);
     vec3 tint=face.rgb*(255./110.);
     float kind=face.a*255.;
     physical=vec2(krSD.x,-krSD.y);
     float st=krSD.x,row=krCell.x*122.;
     vec2 strip=(krSD-vec2(154.,-8.))/vec2(242.,20.);
     vec2 lane=(krSD-vec2(10.,-8.))/vec2(506.,20.);
     vec3 ink=texture2D(krPaint,strip).rgb;
     vec3 marks=texture2D(krPatina,strip).rgb;
     float span=step(154.,st)*step(st,396.);
     ink*=span;marks*=span;
     vec3 field=texture2D(krLane,lane).rgb;
     vec3 traffic=texture2D(krTraffic,lane).rgb;
     vec2 drift=vec2(.071*sin(physical.y*1.3+st*.928),.067*sin(.74*st-.617*physical.y));
     vec2 metric=physical*.5+drift+.024*field.rb;
     vec2 patchUV=mat2(.841,.541,-.541,.841)*physical*.173+vec2(.033*field.r,.044*traffic.g);
     vec3 grain=texture2D(krMineral,metric).rgb;
     vec3 mortarData=texture2D(krMineral,patchUV).rgb;
     vec3 stone=texture2D(krMineralNR,metric).rgb;
     vec2 pitchUV=physical*.487+drift*.52;
     vec3 asphalt=texture2D(krAsphalt,pitchUV).rgb;
     vec3 coat=texture2D(krAsphaltNR,pitchUV).rgb;
     float eyeDistance=length(vViewPosition);
     float detail=1.-smoothstep(7.,34.,eyeDistance);
     float stain=field.r-.49, shade=traffic.g-.52;
     float grit=grain.r-.475, sand=grain.g-.565;
     float scar=traffic.b;
     float opacity=smoothstep(.14,.83,scar+.31*(mortarData.r-.49));
     float wear=krSat(traffic.r*1.17+ink.b*.93);
     // The high-gloss strip is narrower than the entire stained line.
     float polish=smoothstep(.066,.64,traffic.r+ink.b*.54);
     float fines=clamp((asphalt.g-.014)*21.,-.3,.86);
     float silica=smoothstep(.687,.98,grain.r);
     float pore=smoothstep(.04,.79,grain.b+.21*(.52-grain.g));
     float fault=smoothstep(.073,.49,mortarData.b)*opacity;
     float tone=clamp(.99+stain*.69+shade*.47+(mortarData.g-.55)*.14,.57,1.42);
     float binder=clamp(.973+fines*.51+grit*.215+sand*.115,.27,2.13);
     vec3 color=vec3(.064,.065,.067)*binder*tint*tone;
     float dirt=krSat((.09+.48*scar+.22*(mortarData.r-.5))*field.g);
     color=mix(color,vec3(.12,.112,.098)*(.37+grain.r),dirt);
     color+=vec3(.021,.016,.0108)*silica*(.23+scar);
     rough=krRange(.745,.908,.52,.71,coat.b)+.10*(stone.b-.765);
     normalXY=(coat.rg-.5)*.86+(stone.rg-.5)*.15;
     relief=.00014*fines+.000085*grit;
     // uv.x follows the actual variable-width topology. Distances below are
     // measured on the two edges of the concrete and both 152 mm paint strips.
     float boundary=min(abs(row-22.),abs(row-54.));
     float bowl=smoothstep(203.3,204.1,st)*(1.-smoothstep(344.2,344.9,st));
     float lip=(1.-smoothstep(.03,.46+.64*mortarData.b+.58*grain.b,boundary))*bowl;
     float delta=abs(krPlate-floor(krPlate+.5));
     float foot=max(.00001,fwidth(krPlate)), pitch=3.799;
     float fray=clamp(.38*mortarData.b+.51*grain.b+.23*grain.g+.22*marks.b,.0,1.);
     float m=(.0087+.0052*fray)/pitch;
     float joint=clamp((min(m,delta+.5*foot)-max(-m,delta-.5*foot))/foot,0.,1.);
     if(kind>3.5&&kind<4.5)kind=1.;
     if(kind>.5&&kind<1.5){
       // Brighter laser returns denote smoother, newer castings. Older faces
       // reveal warm stone, small dark pores, pockets of sealant and tyre glaze.
       float old=krRange(.81,1.14,.975,.055,tint.r);
       old=krSat(old+shade*.22+grit*.038);
       float margin=krSat(1.-smoothstep(.12,1.85,boundary)+1.-smoothstep(.018,.084,delta*pitch)+.57*marks.b);
       float finish=.99-.41*polish+1.3*margin;
       float mineral=1.+finish*mix(sand*.31+grit*.12,grit*.42+sand*.195,old);
       vec3 wetStone=mix(vec3(.32,.305,.28),vec3(.163,.161,.157),old);
       color=wetStone*max(.205,mineral)*clamp(1.+stain*.48+shade*.37+.14*(mortarData.r-.49),.58,1.38);
       color+=silica*old*vec3(.011,.009,.007);
       color*=mix(vec3(1.),vec3(.89,.875,.84),pore*finish);
       rough=.535+.29*(stone.b-.755)+.036*old+.04*shade+.11*margin;
       normalXY=(stone.rg-.5)*(.21+.184*old)*finish;
       relief=finish*((.000105+.00015*old)*(grit+.53*sand)-.00026*pore);
       fault*=.38+.22*old+.33*margin;
     }else if(kind>1.5&&kind<2.5){
       // Eroded paint reveals a different material underneath. Grains exposed
       // at the outer shoulder continue into the porous concrete, not red dust.
       float erosion=.43*field.b+.91*grain.b+.43*scar+.46*mortarData.b-.32*grit+.092*wear;
       float lacquer=1.-smoothstep(.38,.75,erosion);
       vec3 stoneBed=vec3(.201,.184,.151)*clamp(1.+1.41*grit+sand*.4,.32,1.9);
       vec3 enamel=tint*vec3(.322,.30,.269)*max(.43,1.+sand*.85+grit*.28);
       color=mix(stoneBed,enamel,lacquer)*tone*(1.-field.g*.21);
       rough=mix(.839,.58,lacquer)+.19*(stone.b-.76);
       normalXY=(stone.rg-.5)*(1.93-.58*lacquer);
       relief=.0011*grit+.00081*lacquer;
     }else if(kind>2.5&&kind<3.5){
       color=vec3(.16,.152,.139)*tint*max(.21,1.+grit*1.74+sand*.68)*tone;
       rough=.82+.27*(stone.b-.76);
       normalXY=(stone.rg-.5)*1.77;
       relief=.00124*grit;
     }else if(kind>4.5&&kind<5.5){
       float rim=min(abs(row-13.),abs(row-110.));
       float flake=grain.b+.75*mortarData.b-.43*grit+.35*shade;
       float feather=smoothstep(.65,1.04,rim+.235*flake+.099*scar);
       float rub=smoothstep(.35,.74,flake+.29*field.b+.09*wear);
       float coverage=krSat(1.-.93*feather-.78*rub);
       vec3 bead=vec3(.645,.621,.546)*max(.32,1.+sand*.74+grit*.31)*(.97+.25*shade);
       color=mix(color,bead,coverage);
       rough=mix(rough,.662+.11*sand,coverage);
       relief+=coverage*.00076;
     }
     if(kind<1.5){
       color*=mix(vec3(1.),vec3(.456,.469,.493),marks.g);
       color*=mix(vec3(1.),vec3(.19,.194,.196),marks.r);
       color=mix(color,vec3(.387,.35,.294)*(.63+.83*grain.r),marks.b*.57);
       rough+=dot(marks,vec3(-.172,-.104,.074));
       relief+=dot(marks,vec3(-.0022,.00045,-.00146));
       if(kind<.5){
          float film=krSat(1.01-.34*grain.b-.58*scar-.32*pore+.24*sand);
          vec3 chalk=vec3(.61,.596,.553)*max(.31,1.+grit*.62+sand*.51);
          color=mix(color,chalk,ink.r*film);
          color=mix(color,vec3(.652,.412,.058),ink.g*film);
          relief+=ink.r*.00028;
       }
     }
     float rim=krSat(.21+.72*grain.b+.23*mortarData.g);
     color*=1.-lip*(.27+.55*rim);
     relief-=.0024*lip;
     if(kind>.5&&kind<1.5){
       float chip=1.-smoothstep(.009,.019+.053*fray,delta*pitch);
       float exposed=1.-smoothstep(.003,.031,foot);
       color=mix(color,vec3(.061,.051,.041)*(.53+grain.r),.83*chip*exposed);
       color=mix(color,vec3(.023,.021,.018)*(.39+grain.g+.24*fray),joint);
       relief-=.0028*chip;
       rough=mix(rough,.53,joint);
     }
     color*=1.-.41*fault;
     relief-=fault*.0015;
     // A dry, burnished path catches a softer, longer sky reflection. Braking
     // transfers dark rubber locally, with small interruptions by exposed chips.
     float rubber=krSat(ink.b*.78+.53*traffic.r);
     color*=1.-min(.71,rubber*(.91-.23*silica));
     color=mix(color,vec3(.19,.15,.101)*(.24+grain.r),.14*scar*field.g);
     rough=clamp(rough-.087*polish-.044*ink.b+.076*fault+.023*dirt,.394,.91);
     if(kind<.5||kind>1.5)normalXY*=1.-.42*polish;
     if(kind>5.5){color=krLand(krLocal);normalXY=vec2(0.);rough=.92;relief=0.;}
     normalXY*=.09+.91*detail;
     relief*=detail;
     return max(color,vec3(.0025));
   }
   vec3 krPerturb(vec3 n,vec2 uv,vec2 slope,float height){
     vec3 ax=dFdx(-vViewPosition),ay=dFdy(-vViewPosition);
     vec2 dx=dFdx(uv),dy=dFdy(uv);
     vec3 rx=cross(ay,n),ry=cross(n,ax);
     vec3 t=rx*dx.x+ry*dy.x,b=rx*dx.y+ry*dy.y;
     float inv=inversesqrt(max(1.e-17,max(dot(t,t),dot(b,b))));
     float determinant=dot(ax,rx);
     vec3 bump=(rx*dFdx(height)+ry*dFdy(height))*sign(determinant)/max(1.e-9,abs(determinant));
     bump*=min(1.,.45/max(.0001,length(bump)));
     return normalize(n+inv*(t*slope.x+b*slope.y)-bump);
   }
 `;
 function material(isRoad){
  const mat=new T.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.9});
  mat.name=isRoad?'Karussell • binder, aggregate and tyre transfer':'Eifel • woodland floor';
  mat.customProgramCacheKey=()=>isRoad?'kr-surface-rock-1':'kr-soil-17';
  mat.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,uniforms);if(isRoad)sh.defines.KR_PAVING=1;
    const extra=isRoad?'attribute vec2 krMeter; attribute float krJoint; varying vec2 krSD,krCell; varying float krPlate;':'';
    sh.vertexShader='varying vec2 krLocal;'+extra+'\n'+sh.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nkrLocal=vec2(position.x,-position.z);'+(isRoad?'krSD=krMeter;krCell=uv;krPlate=krJoint;':''));
    sh.fragmentShader=sh.fragmentShader.replace('void main() {',base+(isRoad?surface:'')+'\nvoid main() {')
      .replace('#include <color_fragment>','#include <color_fragment>\n'+(isRoad?
         'float krR,krH; vec2 krN,krM; diffuseColor.rgb*=krPaving(krR,krN,krM,krH);':
         'diffuseColor.rgb*=krLand(krLocal);'))
      .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.specularColor*=.585;')
      .replace('#include <opaque_fragment>','outgoingLight*=krNearOcclusion(vec2(krLocal.x,-krLocal.y));\n#include <opaque_fragment>');
    if(isRoad)sh.fragmentShader=sh.fragmentShader
       .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=krR;')
       .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=krPerturb(normal,krM,krN,krH);');
  };
  return mat
 }
 function update(v,q){
    if(!v || !v.wheels)return;
    carFrame.set(v.x,v.z,Math.sin(v.yaw),-Math.cos(v.yaw));
    const foot=contactFor(v);
    for(let i=0;i<4;i++){
      const wheel=v.wheels[i],a=i<2?(foot.front||foot):foot;
      tyres[i].set(wheel.x,wheel.z,Math.max(.205,(a.width||.34)*.62),.293);
    }
 }
 return {material,update};
}

function addRoadsideRelief(){
 const T=THREE;
 const groups=[];
 const drain=new T.MeshStandardMaterial({roughness:.823,vertexColors:true});
 drain.name='Precast stone • rolled edge';
 drain.onBeforeCompile=sh=>{
    sh.uniforms.krMineral={value:maps.stone};
    sh.vertexShader='varying vec2 krUV;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nkrUV=uv;');
    sh.fragmentShader='uniform sampler2D krMineral;varying vec2 krUV;\n'+sh.fragmentShader.replace('#include <color_fragment>',
      '#include <color_fragment>\ndiffuseColor.rgb*=vec3(.324,.309,.293)*(.23+1.53*texture2D(krMineral,krUV/2.048).r);');
 };
 const loose=new T.MeshStandardMaterial({roughness:.89,vertexColors:true,flatShading:true});
 const east=(x,y)=>Math.floor(x/18)+64*Math.floor(y/18);
 for(const block of [true,false]){
   const pos=block?K.blocks:K.gravel,faces=block?K.blockFaces:K.gravelFaces;
   if(!pos||!faces)continue;
   const colors=block?K.blockTint:K.gravelTint, chunks=new Map();
   const size=block?4:3;
   for(let i=0;i<faces.length;i+=size){
     const j=faces[i]*3,cell=east(pos[j],pos[j+2]);
     let group=chunks.get(cell);
     if(!group){group={v:[],d:[],uv:[],idx:[],keys:new Map()};chunks.set(cell,group)}
     let tail=[];
     for(let k=0;k<size;k++){
       const v=faces[i+k],key=block?v:Math.floor(v/7);
       let at=group.keys.get(v);
       if(at===undefined){
         at=group.v.length/3;group.keys.set(v,at);
         group.v.push(pos[v*3],pos[v*3+1],pos[v*3+2]);
         group.d.push(0,0,0,0);
         if(block)group.uv.push(K.blockUV[2*v],K.blockUV[2*v+1]);
       }
       const mat=block?i/4:key;
       for(let z=0;z<3;z++)group.d[4*at+z]+=colors[3*mat+z];
       group.d[4*at+3]++;
       tail.push(at);
     }
     group.idx.push(tail[0],tail[1],tail[2]);
     if(block)group.idx.push(tail[0],tail[2],tail[3]);
   }
   for(const {v,d,uv,idx} of chunks.values()){
     const geometry=new T.BufferGeometry(),color=new Float32Array(v.length);
     for(let k=0;k<v.length/3;k++)for(let z=0;z<3;z++)color[k*3+z]=d[k*4+z]/(186*d[4*k+3]);
     geometry.setAttribute('position',new T.Float32BufferAttribute(v,3));
     geometry.setAttribute('color',new T.BufferAttribute(color,3));
     if(block)geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
     geometry.setIndex(idx);geometry.computeVertexNormals();geometry.computeBoundingBox();
     const mesh=new T.Mesh(geometry,block?drain:loose);
     mesh.name=block?'Karussell • chamfered drainage':'Karussell • marbles and gravel';
     mesh.receiveShadow=true;scene.add(mesh);groups.push({mesh,block})
   }
 }
 // Deposit pockets occupy the surveyed shoulder rows and casting lips. Keep
 // them out of the collision mesh. A low crown breaks the silhouette at the
 // white line; the skirts of these small facets disappear into the substrate.
 {
   let seed=521777;
   function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
   const chunks=new Map(),n=K.s.length,nc=K.road.length/(3*n);
   const pockets=Array.from({length:119},()=>207+132*rnd());
   const v=new T.Vector3(),t=new T.Vector3(),axis=new T.Vector3(),up=new T.Vector3(),u=new T.Vector3();
   const A=new T.Vector3(),B=new T.Vector3(),C=new T.Vector3(),D=new T.Vector3();
   const dir=new T.Vector3(),across=new T.Vector3();
   function frame(s,j){
      let lo=0,hi=n-1;
      while(lo+1<hi){const m=(hi+lo)>>>1;if(K.s[m]<=s)lo=m;else hi=m}
      const x=(s-K.s[lo])/(K.s[lo+1]-K.s[lo]),k=Math.floor(j),y=j-k,base=3*(lo*nc+k);
      A.fromArray(K.road,base);B.fromArray(K.road,base+3);
      C.fromArray(K.road,base+nc*3+3);D.fromArray(K.road,base+nc*3);
      if(x<y){u.subVectors(B,A);t.subVectors(C,B)}else{u.subVectors(C,D);t.subVectors(D,A)}
      v.copy(A).addScaledVector(u,y).addScaledVector(t,x);
      up.crossVectors(u,t).normalize();
      t.normalize();axis.crossVectors(t,up).normalize();
   }
   const mineral=[[.18,.155,.123],[.1,.09,.075],[.32,.285,.231],[.056,.061,.056],[.05,.036,.022],[.241,.208,.163]];
   const N=13200;
   for(let i=0;i<N;i++){
      const choice=rnd(),side=rnd()<.5,roll=rnd();
      const seam=choice<.13,rubber=choice>=.13&&choice<.245,lip=choice>=.245&&choice<.52;
      let s,j;
      if(seam){
        s=K.joints[Math.floor(rnd()*K.joints.length)]+(side?1:-1)*(.011+.041*rnd()**2);
        j=side?53.96-15.95*roll**2.6:22.04+15.95*roll**2.6;
      }else if(rubber||lip){
        s=rnd()<.56?pockets[Math.floor(rnd()*pockets.length)]+(rnd()+rnd()+rnd()-1.5)*1.09:208+131*rnd();
        j=rubber?83+24.5*Math.pow(roll,.38):side?54.012+3.2*roll*roll:21.983-.78*roll;
      }else{
        s=rnd()<.39?pockets[Math.floor(rnd()*pockets.length)]+(rnd()-.5)*3.2:13+500*rnd();
        j=choice>.79?(side?110.74+2.1*roll:12.25-1.97*roll):(side?114.6+7.1*roll:4.25+7.59*roll);
      }
      frame(s,j);
      const angle=(rnd()-.5)*(rubber?1.04:6.283);
      const half=(.00152+.00698*rnd()**2.08)*(rubber?2.45:seam?.44:1.);
      const width=half*(.43+.495*rnd())*(rubber?.347:1.);
      const height=width*(.39+.39*rnd())*(rubber?.54:1.);
      dir.copy(t).multiplyScalar(Math.cos(angle)).addScaledVector(axis,Math.sin(angle)).multiplyScalar(half);
      across.copy(axis).multiplyScalar(Math.cos(angle)).addScaledVector(t,-Math.sin(angle)).multiplyScalar(width);
      const k=Math.floor(s/18);
      let part=chunks.get(k);
      if(!part){part={pos:[],rgb:[],idx:[]};chunks.set(k,part)}
      const idx=part.pos.length/3;
      const tone=rubber?[.011,.0105,.0099]:mineral[Math.floor(rnd()*mineral.length)];
      const value=(.63+.535*rnd())*(seam?.71:1.);
      for(let z=0;z<6;z++){
         const turn=1.256637*z+.48*(rnd()-.5);
         const a=z===5?(rnd()-.5)*.53:Math.cos(turn)*(.68+.41*rnd());
         const b=z===5?(rnd()-.5)*.46:Math.sin(turn)*(.68+.41*rnd());
         const c=(z===5?1.:.31*rnd()-.29)*height;
         const shade=value*(z===5?1.19:.49+.33*rnd());
         part.pos.push(v.x+dir.x*a+across.x*b+up.x*c,
                       v.y+dir.y*a+across.y*b+up.y*c,
                       v.z+dir.z*a+across.z*b+up.z*c);
         part.rgb.push(shade*tone[0],shade*tone[1],shade*tone[2]);
         if(z<5)part.idx.push(idx+(z+1)%5,idx+z,idx+5);
      }
   }
   for(const {pos,rgb,idx} of chunks.values()){
      const g=new T.BufferGeometry();
      g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
      g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
      g.setIndex(idx);g.computeBoundingBox();
      const mesh=new T.Mesh(g,loose);mesh.receiveShadow=true;
      mesh.name='Track deposits • casting fragments and rubber';
      scene.add(mesh);groups.push({mesh,block:false});
   }
 }

 return (cam,q)=>{
    for(const {mesh,block} of groups){
      const distance=mesh.geometry.boundingBox.distanceToPoint(cam.position);
      mesh.visible=block||distance<(q===2?29:q===1?16:9);
    }
 };
}
