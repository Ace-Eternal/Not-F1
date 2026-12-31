// A display-only road pose. It never enters the lap timer or physics state.
function x01Portrait(vehicle){
 const s=1268,d=-2.6,q=sample(s);
 return {...vehicle,s,d,x:q.x+q.rx*d,z:q.z+q.rz*d,y:roadY(s,d),
    yaw:Math.atan2(q.tx,-q.tz),slope:q.slope,bank:q.bank}
}
// UNO X-01 Unlimited • dimensions in metres, local nose toward -Z.
// Unit of construction is a skin between measured sections. Continuous
// coordinates are shared by paint boundaries, pinstripes, ducts and decals.
let x01Finishes;
function makeX01(remote=false){
 const T=THREE,V=vec,pi=Math.PI,tau=pi*2,sides=[-1,1];
 const {cos,sin,sqrt,abs,pow}=Math;
 const root=new T.Group();root.name='UNO X-01 Unlimited • 01';
 function group(parent,name,x=0,y=0,z=0){
   const g=new T.Group();g.name=name;parent.add(g);g.position.set(x,y,z);return g
 }
 const body=group(root,'Monocoque'),shell=group(body,'Crimson / woven carbon');
 // Match the 2.07 m swept envelope of the grid. Tyre sideloads and
 // attachment stations are specified at the finished track width.
 body.scale.x=.965;
 const std=(color,roughness=.42,metalness=.1,extra={})=>new T.MeshStandardMaterial({color,roughness,metalness,side:T.DoubleSide,...extra});
 const lacquer=(color,roughness,metalness,extra={})=>new T.MeshPhysicalMaterial({
    color,roughness,metalness,clearcoat:1,clearcoatRoughness:.097,side:T.DoubleSide,...extra});
 // Two-over-two twill in the coordinate frame of each carbon panel.
 // Individual filaments, bundle curvature and crossings have distinct
 // albedo, surface slope and specular response, under a smooth resin coat.
 const fabrics=x01Finishes??=buildSurfaces();
 function buildSurfaces(){
   const out={};
   const data=(name,n,repeat,angle,albedo,fn)=>{
     const t=tex(n,n,(ctx,w,h)=>{
       const d=ctx.createImageData(w,h);
       for(let j=0;j<n;j++)for(let i=0;i<n;i++){
         fn(d.data,(i+j*n)*4,i/n,j/n);
         d.data[(i+j*n)*4+3]=255
       }
       ctx.putImageData(d,0,0)
     });
     t.name='UNO • '+name;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(repeat,repeat);
     t.rotation=angle;t.anisotropy=renderer.capabilities.getMaxAnisotropy();
     if(!albedo)t.colorSpace=T.NoColorSpace;
     out[name]=t
   };
   const fibres=14,n=512,rand=rng(14465);
   for(const normal of [false,true]){
     data(normal?'braidN':'braid',n,11.25,.463,!normal,(d,q,u,v)=>{
       const x=u*16+.02*sin(v*tau*4),y=v*16+.018*cos(u*tau*5);
       const a=Math.floor(x),b=Math.floor(y),warp=((a+b)&3)<2;
       const across=warp?x:y,along=warp?y:x;
       const t=across-Math.floor(across),strand=along-Math.floor(along)+((a+b)&1);
       const crown=pow(Math.max(0,sin(t*pi)),.45);
       const wave=sin(.5*pi*strand);
       const filament=sin(tau*fibres*across+.16*cos(along*pi));
       if(normal){
         const fy=cos(pi*t)*.43+.125*filament,fx=.31*cos(.5*pi*strand);
         d[q]=127+116*(warp?fy:fx);
         d[q+1]=127+116*(warp?-fx:-fy);
         d[q+2]=255-55*(fy*fy+fx*fx)
       }else{
         const base=15+(warp?51:21)*crown*(.69+.31*wave)+9*filament+rand()*9;
         d[q]=base;d[q+1]=base+1;d[q+2]=base+3
       }
     })
   }
   // Mica in the basecoat has a different spatial frequency from the
   // fine orange-peel normal of the polish. All maps are mip-filtered.
   data('flake',768,2.1,0,true,(d,q,u,v)=>{
     const m=rand(),spark=m>.959?1:0;
     const f=(.515+.448*m+.024*sin(u*113-v*51)*sin(v*63+u*17));
     d[q]=f*255+spark*72;d[q+1]=f*200+spark*51;d[q+2]=f*227+spark*28
   });
   data('peel',512,2.12,0,false,(d,q,u,v)=>{
     const k=rand()-.5;
     d[q]=128+32*k+5*sin(tau*19*u+sin(39*tau*v))+9*cos(tau*56*(u+v)+7*sin(62*tau*u));
     d[q+1]=128-31*k+6*cos(tau*23*v+sin(47*tau*u))+9*sin(tau*56*(v-u)+5*cos(51*tau*v));d[q+2]=252
   });
   const g=out.flake.image.getContext('2d');
   for(let j=0;j<4600;j++){
     const x=rand()*768,y=rand()*768,a=rand()*tau;
     const r=1+44*rand()**5;
     g.strokeStyle=rand()<.5?'#fcc99543':'#53182437';
     g.lineWidth=.32+.89*rand();g.beginPath();g.moveTo(x,y);
     g.quadraticCurveTo(x+r*.56*cos(a+.17),y+r*.56*sin(a+.17),x+r*cos(a),y+r*sin(a));g.stroke()
   }
   return out
 }
 const carbon=lacquer(0xe7e6e3,.36,.17,{map:fabrics.braid,normalMap:fabrics.braidN,
   normalScale:new T.Vector2(.392,.392),clearcoat:.542,clearcoatRoughness:.18,envMapIntensity:.76});
 const red=lacquer(0xa41024,.254,.565,{map:fabrics.flake,normalMap:fabrics.peel,
   normalScale:new T.Vector2(.29,.29),clearcoat:.75,clearcoatRoughness:.114,envMapIntensity:.78});
 const darkRed=lacquer(0x780f19,.29,.46,{map:fabrics.flake,clearcoat:.74});
 const gold=std(0xffc86a,.218,.78,{emissive:0x502300,emissiveIntensity:.27});
 carbon.name='2 × 2 carbon / satin resin';red.name='Oxblood / metallic candy';
 darkRed.name='Garnet';gold.name='Brushed champagne';
 const ink=std(0x08090c,.72,.035),edge=std(0x161820,.32,.43),gun=std(0x40444a,.31,.76),chrome=std(0xbdc6c9,.19,.88);
 const white=std(0xfff9ef,.31,.22),rubber=std(0x181719,.72,.01);
 const lamp=std(0xf4f9ff,.11,.1,{emissive:0xc9e5ff,emissiveIntensity:6});
 const tail=std(0xff1d0c,.19,.22,{emissive:0xff0b02,emissiveIntensity:2});
 const up=V(0,1,0);
 function add(parent,m,geo,x=0,y=0,z=0,rx=0,ry=0,rz=0){
   const o=new T.Mesh(geo,m);parent.add(o);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);
   o.receiveShadow=true;o.castShadow=!m.transparent&&!m.alphaTest;return o
 }
 function box(parent,m,x,y,z,w,h,d,r=0,rx=0,ry=0,rz=0){
   return add(parent,m,r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d),x,y,z,rx,ry,rz)
 }
 function ball(parent,m,x,y,z,w,h,d,r=0){
   const o=add(parent,m,new T.SphereGeometry(1,24,16),x,y,z,r);o.scale.set(w,h,d);return o
 }
 function rod(parent,m,a,b,r,r2=r,n=12){
   const dir=b.clone().sub(a),c=a.clone().lerp(b,.5);
   const o=add(parent,m,new T.CylinderGeometry(r2,r,dir.length(),n),c.x,c.y,c.z);
   o.quaternion.setFromUnitVectors(up,dir.normalize());return o
 }
 function wire(parent,m,path,r,n=40,k=7,closed=false){
   const pts=typeof path==='function'?Array.from({length:n+(closed?0:1)},(_,i)=>path(i/n)):path;
   const line=new T.CatmullRomCurve3(pts,closed);
   return add(parent,m,new T.TubeGeometry(line,n,r,k,closed))
 }
 const grids=new WeakMap(),reflected=[];
 function skin(parent,m,nu,nv,fn,w=1,h=1){
   if(remote){nu=Math.max(1,Math.round(nu*.54));nv=Math.max(1,Math.round(nv*.54))}
   const g=new T.BufferGeometry(),pos=[],uv=[],index=[];
   for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){
     const u=i/nu,v=j/nv,p=fn(u,v);pos.push(p.x,p.y,p.z);uv.push(w*u,h*v);
     const q=j*(nu+1)+i;
     if(i&&j)index.push(q-nu-2,q-nu-1,q,q-nu-2,q,q-1)
   }
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(index);g.computeVertexNormals();
   if(!remote)grids.set(g,[nu,nv]);
   return add(parent,m,g)
 }
 // The wet road sees a smaller, roughness-filtered image. Make a second
 // index buffer while the source grids are available. Keep every seam
 // vertex, the original winding and all material/visibility attributes.
 function roadMesh(mesh,parts){
   const full=mesh.geometry,idx=full.index.array;
   if(idx.length<2400||mesh.material.transparent||mesh.material.alphaTest)return;
   const faces=new idx.constructor(idx.length);
   let base=0,count=0;
   for(const g of parts){
     const params=g.parameters;
     const grid=g.type==='TorusGeometry'?[params.tubularSegments,params.radialSegments]:
       g.type==='TubeGeometry'?[params.radialSegments,params.tubularSegments]:grids.get(g);
     const src=g.index.array,n=g.attributes.position.count;
     if(!grid||Math.max(...grid)<12){
       for(let i=0;i<src.length;i++)faces[count++]=base+src[i]
     }else{
       const [w,h]=grid,stride=w+1,remap=new Uint32Array(n);
       // Avoid bridging sharp wheel cutouts and creases. If an omitted
       // midpoint deviates by over 4 mm, keep its entire grid line.
       const u=new Uint8Array(w+1),v=new Uint8Array(h+1),p=g.attributes.position.array;
       if(w>=12)for(let i=3;i<w;i+=2)u[i]=1;
       if(h>=12)for(let j=3;j<h;j+=2)v[j]=1;
       function bent(k,step){
         let d2=0;
         for(let a=3*k;a<3*k+3;a++){
           const error=p[a]-.5*(p[a-3*step]+p[a+3*step]);
           d2+=error*error
         }
         return d2>.004*.004
       }
       const diagonal=g.type==='TubeGeometry'?stride-1:stride+1;
       for(let j=1;j<h;j++)for(let i=1;i<w;i++){
         const k=j*stride+i;
         if(u[i]&&bent(k,1))u[i]=0;
         if(v[j]&&(bent(k,stride)||u[i]&&bent(k,diagonal)))v[j]=0
       }
       for(let j=0,k=0;j<=h;j++)for(let i=0;i<=w;i++,k++){
         const inside=i>0&&i<w&&j>0&&j<h;
         remap[k]=base+k-(inside?u[i]+stride*v[j]:0)
       }
       for(let i=0;i<src.length;i+=3){
         const a=remap[src[i]],b=remap[src[i+1]],c=remap[src[i+2]];
         if(a===b||b===c||a===c)continue;
         faces[count++]=a;faces[count++]=b;faces[count++]=c
       }
     }
     base+=n
   }
   if(count>=idx.length*.96)return;
   const low=new T.BufferGeometry();
   low.attributes=full.attributes; // visibility() adds baked colours later
   low.setIndex(new T.BufferAttribute(faces.slice(0,count),1));
   full.computeBoundingSphere();low.boundingSphere=full.boundingSphere;
   reflected.push({mesh,full,low})
 }
 let roadDetail=false;
 function reflectionDetail(on,preserveCasters=false){
   if(roadDetail===on)return;
   roadDetail=on;
   // In the overhead view the moving sun map is rendered by the same
   // draw. Leave live casters, including the articulated flap, untouched.
   for(const {mesh,low,full} of reflected)
     mesh.geometry=on&&!(preserveCasters&&mesh.castShadow)?low:full
 }
 function bake(parent){
   const bins=new Map();
   for(const o of [...parent.children]){
     if(!o.isMesh)continue;
     o.updateMatrix();const geo=o.geometry;geo.applyMatrix4(o.matrix);
     if(!geo.index)geo.setIndex(Array.from({length:geo.attributes.position.count},(_,i)=>i));
     if(!bins.has(o.material))bins.set(o.material,[]);
     bins.get(o.material).push(geo);parent.remove(o)
   }
   for(const [mat,geos] of bins){
     const out=add(parent,mat,mergeGeometries(geos,false));
     out.name=parent.name+' / '+mat.color.getHexString();
     if(!remote)roadMesh(out,geos);
     for(const g of geos)g.dispose()
   }
 }
 // Monotone cubic interpolation prevents overshoot near the wheel arch
 // and retains a continuously varying normal across longitudinal stations.
 function curve(rows){
   const slopes=rows.map((r,i)=>r.map((v,j)=>{
     const a=rows[Math.max(0,i-1)],b=rows[Math.min(rows.length-1,i+1)];
     const l=(v-a[j])/(r[0]-a[0]),h=(b[j]-v)/(b[0]-r[0]);
     return !i?h:i===rows.length-1?l:l*h<=0?0:2*l*h/(l+h)
   }));
   return z=>{
     let k=0;while(k<rows.length-2&&z>rows[k+1][0])k++;
     const a=rows[k],b=rows[k+1],d=b[0]-a[0],u=clamp((z-a[0])/d,0,1);
     return a.slice(1).map((v,i)=>mix(v,b[i+1],u*u*(3-2*u))+d*u*(1-u)*((1-u)*slopes[k][i+1]-u*slopes[k+1][i+1]))
   }
 }
 function decal(word,aspect){
   const map=tex(1024,Math.round(1024/aspect),(g,w,h)=>{
     g.scale(w/(word==='UNO'?338:190),h/100);
     g.strokeStyle=g.fillStyle='#fff9ee';g.lineCap='butt';g.lineJoin='round';g.lineWidth=17;
     const ring=(x,width)=>{g.beginPath();g.roundRect(x+11,11,width-22,78,14);g.stroke()};
     if(word==='UNO'){
       g.beginPath();g.moveTo(11,3);g.lineTo(11,68);g.quadraticCurveTo(11,89,33,89);
       g.lineTo(73,89);g.quadraticCurveTo(94,89,94,68);g.lineTo(94,3);g.stroke();
       g.beginPath();g.moveTo(127,97);g.lineTo(127,11);g.lineTo(208,89);g.lineTo(208,3);g.stroke();
       ring(230,107)
     }else{
       ring(0,108);g.beginPath();g.moveTo(123,11);g.lineTo(162,11);g.lineTo(162,98);g.stroke()
     }
   });
   map.anisotropy=12;
   return std(0xffffff,.28,.16,{map,alphaTest:.39,polygonOffset:true,polygonOffsetUnits:-2,polygonOffsetFactor:-1})
 }
 const number=decal('01',1.66),uno=decal('UNO',3.4);
 // Splitter rises toward the venturi tunnels. Thin outer lips follow the
 // leading edge rather than sharing a flat rectangular floor.
 function floor(x,z){
   const a=abs(x);
   return V(x,.052+.016*(1-smooth(-2.52,-1.86,z))+.061*sin(pi*clamp((a-.156)/.552,0,1))*
     (1-smooth(-2.42,-1.48,z))+.145*smooth(1.12,2.04,z)*(1-smooth(.48,.78,a)),z)
 }
 const tip=x=>-2.588+.105*x*x+.072*pow(abs(x)/1.063,14);
 function width(z){return 1.063-.022*smooth(-1.04,.31,z)*(1-smooth(.58,1.3,z))}
 for(const s of sides){
   function tread(u,v){
     const x=u*1.063,z=mix(tip(x),2.024,v),a=abs(z+1.55),b=abs(z-1.49);
     const cut=.45*(1-smooth(.356,.399,Math.min(a,b)))*smooth(.582,.645,x);
     return floor(s*u*(width(z)-cut),z)
   }
   skin(shell,carbon,46,154,tread,1.1,4.6);
   skin(shell,edge,58,2,(u,v)=>tread(u,0).add(V(0,-.008*v,.002*v)));
   wire(shell,gun,u=>tread(u,0),.004,54);
   const plate=(u,v)=>V(s*u*1.061,.049+.006*v,tip(1.061*u)-.012+.686*v);
   skin(shell,carbon,65,14,plate,1.067,.69);
   skin(shell,carbon,64,3,(u,v)=>plate(u,0).add(V(0,-.016*v,.007*v)),1.067,.016);
   wire(shell,gun,u=>plate(u,0),.0035,58);
   for(let j=0;j<8;j++){
     const p=plate(.216+.095*j,.026);
     rod(shell,gun,p,p.clone().add(V(0,.003,0)),.004,.004,8)
   }
   wire(shell,gold,u=>tread(u,0).add(V(0,.002,.011)),.0035,67);
   for(const [a,b] of [[-2.354,-1.95],[-1.15,1.09],[1.89,2.024]]){
     skin(shell,carbon,18,3,(u,v)=>{
       const z=mix(a,b,u);return floor(s*width(z),z).add(V(0,-v*.019,0))
     },b-a,.019);
     wire(shell,gun,u=>{const z=mix(a,b,u);return floor(s*width(z),z)},.004,20)
   }
 }
 // Nose bridge. Central inlet is open all the way to its internal grille.
 const noseProfile=curve([
   [-2.532,.196,.252,.059],[-2.37,.188,.305,.078],[-1.96,.182,.408,.107],
   [-1.61,.239,.469,.131],[-1.49,.291,.497,.116],[-1.369,.347,.516,.069]
 ]);
 function nose(q,z){
   const [w,h,low]=noseProfile(z),a=abs(q);
   return V(q*w,h-(h-low)*(.136*a*a+.864*pow(a,9)),z+.028*a*a*(1-smooth(-2.53,-2.11,z)))
 }
 for(const s of sides){
   const top=(u,v)=>nose(s*u,mix(-2.532,-1.369,v));
   skin(shell,red,28,63,(u,v)=>top(u*.77,v),.239,1.223);
   skin(shell,carbon,22,63,(u,v)=>top(.77+.23*u,v),.394,1.223);
   wire(shell,gold,v=>top(.77,v),.0051,74);
   wire(shell,red,u=>top(u,0),.009,42);
   wire(shell,gold,u=>top(u*.36,.036).add(V(0,.002,0)),.0031,18);
   for(const z of [-2.424,-2.08,-1.757]){
     const bolt=nose(s*.883,z);
     rod(shell,gun,bolt,bolt.clone().add(V(.003*s,.003,0)),.004,.004,8)
   }
   skin(shell,ink,25,12,(u,v)=>top(u,0).add(V(-.04*s*u*v,-.027*v,.28*v)),.27,.28);
   skin(shell,carbon,3,40,(u,v)=>top(1,v).add(V(-s*.059*u,-.009*u,0)),.06,1.76);
   for(let i=0;i<12;i++)rod(shell,gun,V(s*i*.013,.086,-2.27),V(s*i*.013,.213,-2.27),.0018,.0018,5);
   wire(shell,ink,u=>top(.93*u,.402),.0011,32);
   wire(shell,gun,u=>top(.94*u,.401),.0008,32)
 }
 skin(shell,darkRed,36,9,(u,v)=>{
   const p=nose(2*u-1,-2.532);return p.add(V(0,-.023*v,.023*v))
 },.52,.04);
 box(shell,ink,0,.142,-2.231,.32,.157,.029);
 skin(shell,number,24,16,(u,v)=>nose(.992*(.5-u),-2.333+v*.199).add(V(0,.0012,0)));
 // The four pods have separate inner channels and flared outboard lips.
 // Section values: Z, inboard wall, outboard lip, crown, inner sill, side.
 const fwd=curve([[-2.275,.598,1.016,.352,.234,.208],
  [-2.149,.601,1.026,.431,.22,.156],[-1.974,.608,1.044,.549,.21,.139],
  [-1.765,.598,1.057,.671,.277,.161],[-1.55,.595,1.059,.719,.313,.213],
  [-1.295,.594,1.055,.676,.31,.16],[-1.097,.563,1.017,.566,.287,.207],
  [-.905,.535,.924,.487,.265,.32],[-.768,.518,.794,.466,.226,.436]]);
 const aft=curve([[.253,.444,.905,.484,.207,.487],[.648,.503,.975,.529,.18,.344],
  [.932,.547,1.031,.59,.22,.105],[1.223,.55,1.056,.699,.273,.135],
  [1.49,.56,1.06,.724,.299,.201],[1.726,.568,1.057,.695,.296,.132],
  [1.945,.567,1.021,.535,.223,.076],[2.019,.565,.993,.483,.201,.074]]);
 
 for(const s of sides)for(const front of [true,false]){
   const z0=front?-2.275:.253,z1=front?-.768:2.019,ax=front?-1.55:1.49;
   const profile=front?fwd:aft;
   const arch=z=>{
     const dz=abs(z-ax);return .332+sqrt(Math.max(0,.364**2-dz**2))-.265*smooth(.362,.409,dz)
   };
   // A separate curve around the tyre follows its true circular clearance.
   function fair(u,z){
     const [a,b,h,base,outer]=profile(z),f=2*u-1;
     const outerY=Math.max(outer,arch(z));
     const drop=f<0?h-base:h-outerY;
     const y=h-drop*(.29*f*f+.71*pow(abs(f),5.68));
     const nose=front?1-smooth(-2.275,-1.865,z):0;
     const x=mix(a,b,u)-.014*sin(pi*u*2);
     const leading=.295+.064*u-.094*smooth(.8,1,u);
     return V(s*x,mix(y,leading,nose*(1-smooth(-2.275,-2.108,z))),z+.118*u*u*nose)
   }
   const band=z=>front?.397+.134*smooth(-2.26,-1.43,z)-.34*smooth(-1.21,-.794,z):
      .277+.244*smooth(.65,1.51,z);
   const face=(u,v)=>fair(u,mix(z0,z1,v));

   const crown=(u,v)=>{const z=mix(z0,z1,v);return fair(u*band(z),z)};
   const outer=(u,v)=>{const z=mix(z0,z1,v);return fair(mix(band(z),1,u),z)};
   skin(shell,carbon,26,134,crown,.39,z1-z0);
   skin(shell,red,29,134,outer,.42,z1-z0);
   wire(shell,gold,v=>crown(1,v),.0046,116);
   for(const inside of [0,1]){
     const wall=(u,v)=>{
       const z=mix(z0,z1,u),p=fair(inside,z);
       const sideCut=front?.079+.309*smooth(-1.1,-.768,z)+.181*(1-smooth(-2.275,-1.919,z)):.067+.417*(1-smooth(.253,.929,z));
       const end=inside?Math.max(sideCut,arch(z)-.008):front?.069+.175*(1-smooth(-2.275,-2.014,z))+
         .32*smooth(-2.11,-1.7,z)*(1-smooth(-1.292,-1.087,z)):.071;
       p.y=mix(p.y,end,v);p.x+=s*v*(inside?-.014:.012);return p
     };
     skin(shell,inside?darkRed:carbon,128,10,wall,z1-z0,.265);
     wire(shell,inside?edge:gun,u=>wall(u,1),.004,105);
   }
   const lip=t=>{
     const angle=mix(-.667,pi+.667,t),z=ax+.364*cos(angle);
     const pt=fair(1,z);pt.y=.333+.364*sin(angle);return pt
   };
   wire(shell,edge,lip,.011,90);
   wire(shell,gold,t=>lip(t).add(V(.009*s,.006,0)),.0041,94);
   skin(shell,carbon,120,4,(u,v)=>{
     const p=lip(u),angle=mix(-.667,pi+.667,u);
     return p.add(V(s*.005,.018*v*sin(angle),.018*v*cos(angle)))
   },1.64,.018);
   skin(shell,ink,96,6,(u,v)=>lip(u).add(V(-s*.375*v,-.004,0)),1.64,.375);
   // Open trailing edge / cooling extractor.
   skin(shell,ink,35,8,(u,v)=>{
     const p=face(u,1);p.y=mix(front?.262:.075,p.y,v);return p
   });
   for(const z of (front?[-2.17,-1.062]:[1.013,1.812])){
     wire(shell,ink,u=>fair(u,z+.022*sin(pi*u)),.0018,50);
     for(const u of [.24,.72]){
       const p=fair(u,z+.02*sin(pi*u)-.024);
       rod(shell,gun,p,p.clone().add(V(0,.004,0)),.006,.006,8)
     }
   }
   if(front){
     // A continuous upper lip carries the lens. Three separate structural
     // walls below it form a recessed brake duct and an outer air curtain.
     const seam=u=>fair(u,z0);
     const bezel=(u,v,offset=0)=>{
       const p=seam(u);
       p.y-=v*(.051-.011*u);p.z-=offset+.022*v-.026*smooth(.78,1,u)*v;
       p.x+=s*(.011*v-.004*sin(pi*u));return p
     };
     const leading=(u,v)=>{
       const p=bezel(.32+.68*u,1);
       const end=V(s*(.735+.212*u+.081*smooth(.64,1,u)),.078+.124*smooth(.71,1,u),
         -2.443+.068*u+.365*smooth(.67,1,u));
       return p.lerp(end,v).add(V(s*.006*sin(pi*v),.018*sin(pi*v)*u,-.012*sin(pi*v)))
     };
     // The outer cheek is open underneath. A short flexible fillet
     // connects its upper edge to the inboard radius of the wheel lip.
     skin(shell,red,36,19,leading,.43,.29);
     wire(shell,gold,u=>leading(u,1),.0045,49);
     wire(shell,gold,v=>leading(1,1).lerp(V(s*1.054,.214,-1.92),v),.004,21);
     skin(shell,carbon,18,10,(u,v)=>{
       const p=leading(.756+.244*u,1);
       return p.lerp(V(1.053*s,.061,-2.39+.488*u),v)
     },.37,.21);
     wire(shell,darkRed,v=>leading(0,v),.005,24);
     const outerFill=(u,v)=>{
       const a=leading(1,v),b=fair(1,mix(-2.139,-1.926,v));
       b.y=mix(.319,.196,v);b.x+=s*.002;
       return a.lerp(b,u)
     };
     skin(shell,darkRed,12,8,outerFill,.256,.093);
     const pillar=(u,v)=>{
       const p=bezel(u*.132,1);
       return p.lerp(V(s*(.615+.063*u),.075,-2.365+.014*u),v)
     };
     skin(shell,carbon,10,18,pillar,.069,.26);
     // Recess the throat by 26 cm. The outside opening is wider at
     // its base; the copper insert is visible only at shallow angles.
     const duct=(u,v)=>pillar(1,v).lerp(leading(0,v),u);
     const channel=(u,v,t)=>{
       const p=duct(u,v);
       p.z+=.272*t;p.y+=t*.025*(1-v);p.x+=s*.039*t;return p
     };
     for(const mark of [0,1]){
       skin(shell,carbon,15,20,(u,v)=>channel(mark,u,v),.231,.28);
       skin(shell,carbon,12,17,(u,v)=>channel(u,mark,v),.081,.28)
     }
     skin(shell,ink,8,13,(u,v)=>channel(u,v,1));
     for(let j=1;j<11;j++)wire(shell,gun,u=>channel(u,j/11,.93),.002,7,5);
     for(const v of [.35,.68])skin(shell,edge,9,7,(u,q)=>channel(u,v+.036*q,.22+.6*q),.072,.16);
     skin(shell,ink,58,7,(u,v)=>bezel(u,v,.0007),.469,.05);
     // Separate light guide, recessed reflector, projector segments,
     // black gasket and a bright hairline along the top of the lens.
     function lens(u,v,extra){
       const t=.02+.736*u;
       const a=smooth(.0,.079,u)*(1-smooth(.938,1,u));
       return bezel(t,.084+.457*(1-a)+v*(.326+.324*a),extra)
     }
     skin(shell,gun,48,6,(u,v)=>lens(u,v,.003));
     skin(shell,chrome,48,6,(u,v)=>lens(.042+.941*u,.048+.892*v,.005));
     skin(shell,lamp,54,5,(u,v)=>lens(.061+.81*u,.156+.675*v,.008));
     wire(shell,edge,u=>bezel(u,0,.002),.0024,60);
     wire(shell,gun,u=>bezel(u,1,.003),.0022,60);
     // Continue the lamp recess as a narrow bedding seam to the arch.
     const crease=(u,v)=>{
       const a=seam(1),b=V(s*1.056,.368,-1.915);
       return a.lerp(b,u).add(V(s*.003*sin(pi*u),-.011*v,0))
     };
     skin(shell,ink,22,2,crease,.248,.012);
     wire(shell,gun,u=>crease(u,0),.0018,22);
     for(const u of [.879,.908,.949]){
       skin(shell,u===.908?lamp:edge,4,4,(a,v)=>lens(u+.025*a,.126+.69*v,.009))
     }
     // Small splitter fences and the triangular dive plane behind the cheek.
     const fin=(u,v)=>{
       const z=-2.411+.481*v+.078*u*v;
       return V(s*(1.059-.035*u-.051*(1-v)),.062+u*(.016+.126*v),z)
     };
     skin(shell,carbon,18,27,fin,.179,.542);
     wire(shell,gun,v=>fin(1,v),.0031,32);
     skin(shell,ink,15,16,(u,v)=>fin(u,v).lerp(V(s*.949,.066,-2.349+.442*v),u*.86),.088,.442);
     wire(shell,edge,v=>pillar(0,v),.004,20);
     wire(shell,gold,v=>leading(0,v),.0021,28);
     for(const dz of [-.354,.352]){
       const back=dz>0;
       const flange=(u,v)=>{
         const z=-1.55+dz+(back?1:-1)*v*(.047+.081*u);
         const r=V(s*(1.057-.014*v),.082+.251*u,z);
         return r.add(V(-.025*s*v,-.033*v,0))
       };
       skin(shell,carbon,13,11,flange,.273,.125);
       wire(shell,gun,v=>flange(0,v),.004,14)
     }
     for(let i=0;i<3;i++){
       const z=-1.186+i*.053;
       skin(shell,ink,14,3,(u,v)=>fair(.105+.349*u,z+.036*v+.013*u).add(V(0,.005,0)));
       wire(shell,gun,u=>fair(.105+.349*u,z+.033+.013*u).add(V(0,.006,0)),.003,22)
     }
   }
 }
 // Side channels flare out around each inlet then tuck under the UNO panel.
 const podRows=curve([[-1.004,.819,.465,.192],[-.789,.936,.47,.165],[-.603,.987,.511,.151],
   [-.261,.987,.529,.189],[.22,.976,.539,.217],[.63,.931,.513,.195],[.95,.864,.494,.18],
   [1.23,.694,.435,.141],[1.75,.562,.418,.124],[1.969,.514,.395,.109]]);
 const railRows=curve([[-1.51,.247,.46],[-1.37,.343,.482],[-1.18,.372,.468],[-.883,.379,.493],
   [-.35,.387,.494],[.16,.368,.554],[.57,.335,.577],[1.01,.283,.499],[1.68,.243,.44],[1.966,.23,.414]]);
 for(const s of sides){
   const side=(z,u)=>{
     const [w,h,b]=podRows(z);
     return V(s*(w-.089*pow(1-u,4)-.064*pow(u,5)+.011*sin(pi*u)),mix(b,h,u),z)
   };
   const rail=(z,u)=>{
     const [w,h]=railRows(z);return V(s*w*(.964+.044*sin(pi*u)),mix(.073,h,u),z)
   };
   const deck=(z,u)=>{
     const a=rail(z,1),b=side(z,1),p=a.lerp(b,u);
     p.y+=.025*sin(pi*u)-.067*sin(pi*u)**2*smooth(.18,1,z);return p
   };
   skin(shell,carbon,16,54,(u,v)=>rail(mix(-1.51,1.963,v),u),.44,3.5);
   skin(shell,red,18,70,(u,v)=>side(mix(-.438,1.969,v),u),.43,2.7);
   skin(shell,carbon,30,67,(u,v)=>deck(mix(-.676,1.969,v),u),.61,3);
   const upper=(u,v)=>deck(mix(-.863,1.961,v),u*(.309+.201*sin(pi*v)));
   skin(shell,red,12,58,(u,v)=>upper(u,v).add(V(0,.002,0)),.26,2.83);
   wire(shell,gold,v=>upper(1,v).add(V(0,.002,0)),.0036,64);
   for(const u of [.074,.946])wire(shell,gold,v=>side(mix(-.433,.605,v),u),.004,50);
   skin(shell,carbon,14,35,(u,v)=>{
     const z=mix(-.844,1.13,v),p=side(z,0);
     return p.lerp(V(s*.612,.057,z),u).add(V(0,-.039*sin(u*pi),0))
   },.34,2.03);
   // Side radiator. Rolled carbon leading lip, recessed core, diagonal
   // outer fences and a separate red skin around the cooling opening.
   const duct=(u,v,t=0)=>{
     const z=-.601-.122*v+.077*pow(2*v-1,2)+.248*t;
     return V(s*(.65+.388*u-.055*pow(2*v-1,4)-.123*t),.112+.354*v+.027*t,z+.033*(1-u))
   };
   const throat=(u,v)=>duct(u,v,.76);
   skin(shell,ink,32,24,throat);
   for(let i=0;i<22;i++){
     wire(shell,gun,v=>throat((i+.5)/22,v).add(V(0,0,-.002)),.0011,8,4)
   }
   for(const mark of [0,1]){
     skin(shell,carbon,18,24,(u,v)=>duct(mark,u,v),.42,.26);
     skin(shell,carbon,16,18,(u,v)=>duct(u,mark,v),.41,.26);
     wire(shell,edge,v=>duct(mark,v),.011,32);
     wire(shell,gun,u=>duct(u,mark),.0046,21)
   }
   for(const h of [.28,.58,.795]){
     skin(shell,edge,20,7,(u,v)=>duct(u,h+.04*v,.109+.435*v),.37,.158);
     wire(shell,gun,u=>duct(u,h,.109),.003,26)
   }
   const intakeSide=(u,v)=>{
     const p=duct(1,v),q=side(-.438,v);
     return p.lerp(q,u).add(V(s*.008*sin(pi*u),.01*sin(pi*v)*sin(pi*u),0))
   };
   skin(shell,red,19,31,intakeSide,.24,.39);
   wire(shell,red,v=>intakeSide(0,v),.008,44);
   wire(shell,gold,v=>intakeSide(.066,v),.0026,38);
   skin(shell,carbon,21,18,(u,v)=>duct(u,1).lerp(deck(-.438,.52+.48*u),v),.416,.22);
   // The dive plane sweeps from the rear of the front arch to the
   // collector. Its underside remains open to the ground channel.
   const fence=(u,v)=>{
     const z=mix(-1.16,-.581,v)+.101*u*(1-v);
     const x=1.044-.023*v-.056*u*v;
     return V(x*s,.063+u*(.343-.231*v+.035*sin(pi*v)),z)
   };
   skin(shell,carbon,12,29,fence,.273,.564);
   wire(shell,gun,v=>fence(1,v),.0052,29);
   wire(shell,edge,v=>fence(0,v),.0072,28);
   for(const t of [.203,.58,.843]){
     const p=fence(.19,t);rod(shell,gun,p,p.clone().add(V(.005*s,0,0)),.006,.006,8)
   }
   // Gold inlay rolls around the top of the rear wheel duct and returns
   // along the sculpted undercut. Keep both apertures visibly open.
   const sill=(u,v)=>{
     const p=side(.442+.435*u,.088+.784*u);
     return p.add(V(s*(.023+.017*v),-.149*v,.04*v))
   };
   skin(shell,carbon,26,12,sill,.617,.223);
   wire(shell,gold,u=>sill(u,0),.0037,30);
   wire(shell,edge,u=>sill(u,1),.0063,28);
   skin(shell,ink,20,16,(u,v)=>sill(u,v).add(V(-s*.022,0,.033)),.62,.19);
   // Raised scoop on the crown of the rear pod. The upper surface is a
   // continuation of the carbon weave across the wheel fairing.
   const scoop=(u,v)=>{
     const z=1.104+.637*v;
     const [a,b,h]=aft(z),q=.191+.457*u;
     return V(s*(mix(a,b,q)-.014*sin(pi*q*2)),h+.045*(1-v)*sin(pi*u)-.06*pow(1-u,3)+.002,z+.06*u)
   };
   skin(shell,carbon,26,24,scoop,.271,.643);
   skin(shell,ink,21,9,(u,v)=>scoop(u,0).add(V(0,-.078*v,.016)),.276,.095);
   for(const u of [0,1])skin(shell,edge,14,5,(v,j)=>scoop(u,v).add(V(0,-.065*j,0)));
   wire(shell,gun,u=>scoop(u,0),.004,28);
   wire(shell,gold,v=>scoop(1,v),.0034,33);
   skin(shell,uno,36,16,(u,v)=>side(s*(.5-u)*.723+.035,.327+.375*v).add(V(s*.002,0,0)));
   const rim=(u,v)=>V(s*(1.044-.082*v),.054+.022*v,-1.139+2.198*u);
   skin(shell,carbon,49,6,rim,2.198,.094);
   wire(shell,gun,u=>rim(u,0),.0044,54);
   wire(shell,edge,u=>rim(u,1),.0046,54);
   for(let j=0;j<10;j++){
     const p=rim((.55+j)/10,.451);
     rod(shell,gun,p,p.clone().add(V(0,.004,0)),.0047,.0047,8)
   }
   for(const z of [-.434,.217,.442]){
     skin(shell,carbon,12,6,(u,v)=>{
       const pt=side(z+.165*u,0);
       return pt.lerp(V(1.011*s,.055,z-.132+.198*u),v)
     },.2,.26)
   }
   for(const z of [-.423,.313]){
     wire(shell,ink,u=>side(z+.029*u,u),.0017,23);
     for(const u of [.17,.79]){
       const p=side(z+.029*u-.016,u);
       rod(shell,gun,p,p.clone().add(V(s*.004,0,0)),.006,.006,8)
     }
   }
   for(const y of [.205,.346])for(const dz of [-.278,.273]){
     const a=V(s*.108,y,-1.55+dz),b=V(s*.731,.332+(y-.27)*.82,-1.55);
     rod(shell,carbon,a,b,.016,.011,16);
     for(const t of [.24,.811,.885]){
       const p=a.clone().lerp(b,t),q=a.clone().lerp(b,t+.028);
       rod(shell,gun,p,q,.018,.017,14);
       rod(shell,chrome,p,a.clone().lerp(b,t+.006),.0186,.0186,14)
     }
     rod(shell,gun,a.clone().lerp(b,.64),a.clone().lerp(b,.74),.018);
     ball(shell,chrome,a.x,a.y,a.z,.024,.024,.024)
   }
   rod(shell,gun,V(.116*s,.407,-1.32),V(.736*s,.212,-1.56),.013);
   rod(shell,carbon,V(.133*s,.295,-1.306),V(.708*s,.285,-1.493),.014);
   for(let i=0;i<2;i++){
     skin(shell,carbon,4,18,(u,v)=>V(s*(.37+.127*i+.081*v),.06+.173*u*sin(pi*v),-2.21+.966*v),.2,1)
   }
 }
 // Pressure cell, laminated canopy, rear intake spine and cooling blades.
 const canopy=curve([[-1.37,.012,.517,.519],[-1.323,.16,.507,.576],[-1.16,.285,.468,.675],
   [-.826,.352,.462,.819],[-.58,.365,.469,.877],[-.33,.361,.481,.896],
   [-.109,.342,.51,.894],[.059,.321,.519,.87],[.211,.307,.552,.829],
   [.372,.257,.578,.787],[.882,.229,.54,.65],[1.364,.192,.471,.557],[1.835,.147,.411,.491],[1.994,.14,.395,.442]]);
 function dome(u,z){
   const [w,h,t]=canopy(z),a=u*pi*.5;
   return V(w*sin(a),h+(t-h)*cos(a),z)
 }
 const glazing=lacquer(0x243646,.086,.24,{transparent:true,opacity:.321,depthWrite:false,
   side:T.FrontSide,clearcoatRoughness:.053,envMapIntensity:1.24});
 const glass=skin(body,glazing,64,64,(u,v)=>dome(1-2*u,mix(-1.37,.154,v)));
 glass.name='Optical canopy';glass.renderOrder=3;
 // The double-sided hull is inset behind the transparent pressure cell.
 for(const s of sides){
   const join=(v,u)=>{
     const z=mix(-1.37,1.963,v);return dome(s,z).lerp(V(s*railRows(z)[0],railRows(z)[1],z),u)
   };
   skin(shell,carbon,7,78,(u,v)=>join(v,u),.07,3.17);
   wire(shell,ink,v=>join(v,0),.014,82);
   wire(shell,gun,v=>join(v,.16).add(V(0,.009,0)),.0034,75);
   wire(shell,red,v=>join(v,1),.011,78);
   wire(shell,gold,v=>join(v,1).add(V(0,.007,0)),.0021,69);
   skin(shell,carbon,25,68,(u,v)=>dome(s*u,mix(.151,1.994,v)),.53,1.87);
   skin(shell,red,13,61,(u,v)=>dome(s*(.34+.398*u),mix(.158,1.99,v)).add(V(.001*s,.002,0)),.19,1.86);
   wire(shell,gold,v=>dome(s*.738,mix(.159,1.944,v)),.0037,68);
   for(let i=0;i<7;i++){
     const z=.496+i*.101;
     skin(shell,ink,10,3,(u,v)=>dome(s*(.37+.341*u),z+.047*v+.052*u).add(V(.004*s,.003,0)));
     wire(shell,gun,u=>dome(s*(.37+.341*u),z+.042+.052*u).add(V(.004*s,.004,0)),.004,15)
   }
 }
 for(const [z,r,m] of [[.152,.016,ink],[.158,.008,gold],[.189,.033,red],[.239,.006,gun]]){
   wire(shell,m,u=>dome(2*u-1,z),r,68)
 }
 wire(shell,ink,u=>dome(u*2-1,-1.37),.013,24);
 for(const s of sides){
   const seam=(v,u)=>dome(s*(.996-.066*u),mix(-1.369,.131,v));
   skin(shell,ink,7,58,(u,v)=>seam(v,u).add(V(s*.0018,.001,0)),.052,1.5);
   wire(shell,gun,v=>seam(v,1).add(V(s*.002,0,0)),.0026,64);
   for(let j=0;j<15;j++){
     const p=seam((j+.65)/15,.5);
     rod(shell,chrome,p,p.clone().add(V(s*.004,0,0)),.0045,.0045,10)
   }
   wire(shell,edge,t=>dome(s*mix(.965,.735,t),mix(-1.148,.153,t)),.0021,58);
   wire(shell,gun,t=>dome(s*mix(.968,.749,t),mix(-1.146,.153,t)),.0011,58);
   // Smooth bridge between the nose, the footwell and the raised
   // arch fairing. The transverse cut is rolled around a 6 mm lip.
   function bridge(u,v){
     const z=mix(-1.559,-.862,v);
     const start=nose(s*.718,Math.min(z,-1.369));
     const arm=smooth(-1.438,-1.122,z);
     start.x=s*mix(abs(start.x),.357,arm);start.z=z;
     start.y=mix(start.y,.472,arm);
     const end=V(s*(.228+.409*smooth(-1.566,-1.125,z)),.417+.08*smooth(-1.443,-.983,z),z+.044*(1-v));
     return start.lerp(end,u).add(V(0,.031*sin(pi*u)*sin(pi*v),0))
   }
   skin(shell,carbon,34,36,bridge,.336,.723);
   wire(shell,gun,v=>bridge(1,v),.0056,49);
   skin(shell,carbon,28,9,(u,v)=>{
     const top=bridge(1,u);return top.add(V(-s*.012*v,-.062*v,.02*v))
   },.75,.064);
   skin(shell,ink,28,12,(u,v)=>{
     const top=bridge(1,u);
     return top.lerp(V(s*.287,.241,top.z),v).add(V(0,-.02,-.001))
   },.75,.394);
   const boot=(u,v)=>{
     const a=nose(s*u,-1.369);
     const b=V(.348*s*u,.51-.05*u**3,-1.147-.088*u);
     a.y=.518-.056*u*u;
     return a.lerp(b,v).add(V(0,.007*sin(pi*v),0))
   };
   skin(shell,carbon,22,22,boot,.36,.221);
   wire(shell,edge,u=>boot(u,0),.0055,36);
   wire(shell,gun,u=>boot(u,.057),.0015,36);
   skin(shell,ink,22,18,(u,v)=>{
     const z=mix(-1.37,-.946,v);return V(s*.34*u,.488+.044*(1-u*u)-.014*v,z)
   },.32,.3)
 }
 skin(shell,ink,26,10,(u,v)=>{
   const p=dome(2*u-1,.165);p.y=mix(.26,p.y,v);return p
 });
 box(shell,ink,0,.305,-.2,.573,.33,.16,.042);
 box(shell,ink,0,.292,-.945,.608,.402,.216,.063);
 box(shell,carbon,0,.184,-.58,.603,.211,1.14,.046);
 for(const s of sides)box(shell,ink,s*.3,.339,-.501,.078,.27,1.081,.026);
 const scoop=(u,v)=>{
   const a=(u-.5)*pi,z=-.053+.851*v;
   return V(.109*(1-.48*v)*sin(a),dome(.195*sin(a),z).y+.054*cos(a)*(1-v),z)
 };
 skin(shell,carbon,24,24,scoop,.37,.72);
 wire(shell,gold,u=>scoop(u,0),.005,28);
 skin(shell,ink,24,4,(u,v)=>scoop(u,0).add(V(0,-.079*v,.014)));
 // Tail fascia, paired turbines and underfloor expansion channels.
 const fans=[],flap=group(body,'Servo flap',0,.974,1.914);
 const hubs=[],actuatorTip=V();
 for(const s of sides){
   const x=.247*s,y=.359;
   box(shell,carbon,s*.263,.377,1.885,.535,.458,.16,.073);
   const fan=group(body,'Extractor '+s,x,y,1.991);fans.push(fan);
   rod(shell,ink,V(x,y,1.933),V(x,y,1.968),.222,.222,56);
   for(const [r,d,m,z] of [[.222,.016,carbon,1.989],[.213,.004,gold,2.002],[.201,.007,gun,1.996],[.181,.002,gun,2.018],[.09,.0017,gun,2.018]]){
     add(shell,m,new T.TorusGeometry(r,d,7,60),x,y,z)
   }
   for(let i=0;i<13;i++){
     const blade=(u,v)=>{
       const a=i*tau/13+.288*u+.404*v,r=.039+.166*v;
       return V(r*cos(a),r*sin(a),.026*(u-.5))
     };
     skin(fan,gun,4,7,blade,.036,.16);
     wire(fan,chrome,v=>blade(1,v),.0015,8,4)
   }
   for(let i=0;i<9;i++){
     const a=i*tau/9;rod(shell,edge,V(x,y,2.018),V(x+.208*cos(a),y+.208*sin(a),2.018),.0033)
   }
   rod(shell,gun,V(x,y,1.976),V(x,y,2.039),.05,.041,26);
   rod(shell,gold,V(x,y,2.039),V(x,y,2.047),.021,.017,12);
   bake(fan);
   const tailPath=u=>V(s*(.562+.424*u),.398+.022*sin(pi*u)+.041*u,2.023-.012*sin(pi*u));
   wire(shell,edge,tailPath,.036,24,10);
   wire(shell,tail,u=>tailPath(u).add(V(0,.003,.033)),.0096,36,9);
   for(let i=0;i<5;i++){
     const x=(.563+i*.099)*s;
     box(shell,edge,x,.263,2.019,.023,.119,.028,.009,.1,.09*s,.26*s);
     box(shell,tail,x,.277,2.034,.006,.073,.004,.001,.1,.09*s,.26*s)
   }
   for(const x of [.061,.315,.557,.716,.904]){
     skin(shell,carbon,18,3,(u,v)=>{
       const z=1.52+.523*u;return V(s*(x+.057*u*(x-.49)),.047+v*(.048+.119*u),z)
     },.56,.167);
   }
   // Stanchions and exposed telescoping actuator.
   const cx=.258*s;
   for(const dz of [0,.103]){
     const a=V(cx,.529,1.545+dz),b=V(cx,.953,1.795+dz);
     rod(shell,carbon,a,b,.028,.022,18);
     for(const k of [.04,.23,.89])rod(shell,gun,a.clone().lerp(b,k),a.clone().lerp(b,k+.052),.034,.035,16)
   }
   rod(shell,chrome,V(cx,.646,1.598),V(cx,.799,1.705),.022,.021,16);
   rod(shell,gun,V(cx,.758,1.667),V(cx,.906,1.763),.029,.028,16);
   box(shell,edge,cx,.593,1.669,.108,.1,.241,.03);
   const pivot=V(cx,.644,1.744),tip=V(cx,.014,.123);
   rod(shell,gun,pivot,V(cx,.857,1.93),.031,.028,16);
   const piston=rod(body,chrome,pivot,pivot.clone().add(V(0,.5,0)),.014,.014,16);
   // The mesh itself changes length and orientation. Keep its live matrix
   // and full cylinder silhouette even in the distant and reflection rigs.
   piston.userData.independentTransform=true;
   hubs.push({pivot,tip,piston});
   for(const z of [1.809,1.914]){
     rod(shell,gun,V(cx-.04,.961,z),V(cx+.04,.961,z),.031,.031,16);
     rod(shell,gold,V(cx-.045,.961,z),V(cx+.045,.961,z),.011,.011,6)
   }
   if(!remote){
     // Hydraulic line, band clamps, drilled pivots and guide pins.
     for(const dz of [0,.103]){
       const base=V(cx,.529,1.545+dz),top=V(cx,.953,1.795+dz);
       for(const t of [.261,.288,.501,.768,.796,.884]){
         rod(shell,t===.501?gold:gun,base.clone().lerp(top,t),base.clone().lerp(top,t+.013),.036,.036,20)
       }
       const line=new T.CatmullRomCurve3([
         V(cx+.049*s,.556,1.608+dz),V(cx+.053*s,.653,1.602+dz),
         V(cx+.032*s,.817,1.711+dz),V(cx+.039*s,.926,1.762+dz),V(cx+.026*s,.94,1.793+dz)
       ]);
       wire(shell,ink,u=>line.getPoint(u),.0064,38);
       for(const t of [.08,.37,.76,.918]){
         rod(shell,chrome,line.getPoint(t),line.getPoint(t+.022),.008,.008,12)
       }
     }
     for(const x of [cx-.056,cx+.056]){
       const flip=x>cx?1:-1;
       box(shell,gun,x,.957,1.84,.018,.048,.191,.008,-.139);
       for(const z of [1.781,1.907]){
         const y=.953+.135*(z-1.8);
         rod(shell,chrome,V(x,y,z),V(x+.014*flip,y,z),.014,.014,12);
         rod(shell,ink,V(x+.014*flip,y,z),V(x+.016*flip,y,z),.0086,.0086,6)
       }
     }
     for(const z of [1.587,1.718])for(const ds of sides){
       const x=cx+ds*.031;
       rod(shell,chrome,V(x,.638,z),V(x,.648,z),.01,.01,12);
       rod(shell,ink,V(x,.648,z),V(x,.649,z),.005,.005,6)
     }
     for(const x of [.465*s,.808*s]){
       box(shell,gun,x,.952,1.903,.018,.049,.072,.006,.237);
       rod(shell,chrome,V(x-.016,.972,1.916),V(x+.016,.972,1.916),.009,.009,12)
     }
   }
   // Chamfered end plates are built along the airfoil chord.
   const shape=new T.Shape();
   const outline=[[1.613,.838],[1.766,.781],[1.978,.713],[2.093,.732],[2.058,.791],[2.006,.873],[2.095,.923],[2.105,1.093],[2.073,1.103],[1.787,1.071],[1.613,1.019]];
   outline.forEach(([z,y],i)=>i?shape.lineTo(-z,y):shape.moveTo(-z,y));shape.closePath();
   add(shell,red,new T.ExtrudeGeometry(shape,{depth:.011,bevelEnabled:true,bevelSize:.005,bevelThickness:.003,bevelSegments:3}),s*1.037-.0055,0,0,0,pi/2);
   wire(shell,chrome,u=>V(s*1.043,1.023+.072*u+.014*sin(pi*u),1.63+.438*u),.0024,30);
   wire(shell,gold,u=>V(s*1.048,.932+.069*u,1.619+.466*u),.0041,26);
   skin(shell,carbon,9,4,(u,v)=>V(s*1.048,.861+.068*v+.071*u,1.626+.445*u),.438,.078);
   for(const z of [1.698,1.85,2.048])rod(shell,gun,V(s*1.043,.942,z),V(s*1.054,.942,z),.009,.009,8)
 }
 for(const moving of [false,true]){
   const host=moving?flap:shell,span=1.03,chord=moving?.178:.277;
   function aero(u,v,sgn){
     const t=u*2-1,upturn=.013*t*t+.021*smooth(.28,.65,abs(t));
     return V(span*t,(moving?.046*v-.01*sin(pi*v):-.019+.05*v*v+.919)+upturn+
      sgn*(.002+.02*sqrt(v)*(1-v)*2),chord*v+(moving?0:1.619)+.009*t*t)
   }
   for(const side of sides)skin(host,carbon,45,18,(u,v)=>aero(u,v,side),2*span,chord);
   for(const v of [0,1])wire(host,v&&moving?gold:edge,u=>aero(u,v,0),.0036,48);

 }
 bake(flap);
 // Vented bridge and weather light above an undercut diffuser.
 box(shell,carbon,0,.603,1.873,.493,.05,.19,.019);
 box(shell,edge,0,.626,1.89,.36,.057,.118,.018);
 for(const s of sides){
   for(let i=0;i<7;i++){
     const a=(i+.5)*tau/7;
     const x=s*.247+.226*cos(a),y=.359+.226*sin(a);
     rod(shell,gun,V(x,y,1.984),V(x,y,2.015),.008,.008,12);
     rod(shell,chrome,V(x,y,2.015),V(x,y,2.018),.005,.005,6)
   }
   skin(shell,carbon,14,25,(u,v)=>{
     const x=.48+.513*u;
     return V(s*x,.079+.026*sin(pi*u)+v*.102,2.051-.058*v)
   },.519,.139);
   skin(shell,carbon,29,12,(u,v)=>{
     const z=1.478+.519*v;
     return V(s*(.127+.472*u),.576-.043*u+.009*sin(pi*u)+.032*(1-v),z)
   },.476,.52);
   for(let i=0;i<6;i++){
     const z=1.652+i*.046;
     wire(shell,gun,u=>V(s*(.39+.18*u),.569-.013*u-.0027*i,z),.0037,10)
   }
 }
 box(shell,tail,0,.626,1.953,.325,.012,.01,.003);
 bake(shell);
 // Continuous radial slick with bead steps, a moulding seam and crowned
 // shoulders. The safety lock, centre nut and wheel leave the rotor behind.
 const wheels=[],rotor=std(0x433e3c,.57,.49,{emissive:0xff3609,emissiveIntensity:0});
 const rubberMap=tex(1024,384,(g,w,h)=>{
   const rnd=rng(2718),d=g.createImageData(w,h);
   for(let j=0;j<h;j++)for(let i=0;i<w;i++){
     const q=(i+j*w)*4,x=i/w,y=j/h,grain=rnd();
     const value=27+12*grain+4*sin(62*y+sin(8*pi*x))+.9*sin(516*y+3*sin(tau*x*6));
     d.data.set([value,value-.4,value,255],q)
   }
   g.putImageData(d,0,0);
   for(let i=0;i<8600;i++){
     const y=h*rnd(),x=w*rnd();g.fillStyle=rnd()<.43?'#16141474':'#41403d5c';
     g.fillRect(x,y,.45+15*rnd()**5,.45+.87*rnd())
   }
   for(const y of [81,302]){
     g.fillStyle='#17171a';g.fillRect(0,y,w,1);
     g.fillStyle='#3a3635';g.fillRect(0,y+1,w,1)
   }
 });
 rubberMap.wrapS=T.RepeatWrapping;rubberMap.anisotropy=8;
 const tyre=std(0xe2e0df,.61,.045,{map:rubberMap,bumpMap:rubberMap,bumpScale:.00063});
 const sideInk=std(0x201e1e,.54,.04),alloy=std(0x272429,.229,.77);
 for(const s of sides)for(const front of [true,false]){
   const tag=(front?'F':'R')+(s<0?'L':'R'),c=front?x01Contact.front:x01Contact;
   const upright=group(root,'Upright '+tag,s*c.x,c.r,c.z);
   const spin=group(upright,'Spin'+tag),disc=group(upright,'Rotor'+tag);
   const half=c.width/2,face=s*(half+.002),offset=s*(half-.093);
   const ring=(m,x,r,d,host=spin)=>add(host,m,new T.TorusGeometry(r,d,remote?5:8,remote?48:112),x,0,0,0,pi/2);
   const section=curve([[0,-.956,.234],[.032,-.976,.254],[.093,-1.006,.277],[.137,-.992,.302],
     [.168,-.96,.315],[.206,-.905,.327],[.243,-.806,.334],[.376,-.451,.335],[.5,0,.336]]);
   const tread=skin(spin,tyre,remote?56:112,remote?18:58,(u,v)=>{
     const [x,r]=section(Math.min(v,1-v));return V((v<.5?x:-x)*half,r*cos(u*tau),r*sin(u*tau))
   });
   const normals=tread.geometry.getAttribute('normal'),stride=(remote?Math.round(56*.54):112)+1;
   for(let j=0;j<normals.count;j+=stride){
     const k=j+stride-1,p=V().fromBufferAttribute(normals,j).add(V().fromBufferAttribute(normals,k)).normalize();
     for(const i of [j,k])normals.setXYZ(i,p.x,p.y,p.z)
   }
   for(const sign of sides){
     ring(gun,sign*(half-.002),.239,.007);
     ring(alloy,sign*(half-.001),.245,.004);
     ring(gold,sign*(half+.004),.247,.0038);
     if(sign===s&&!remote){
       for(const [dist,r,rad] of [[-.002,.259,.0016],[.002,.273,.00079],[.002,.277,.00063],
         [.001,.292,.0006],[-.001,.303,.0013],[-.005,.314,.00117]])ring(sideInk,sign*(half+dist),r,rad)
     }
   }
   skin(spin,alloy,88,5,(u,v)=>V(half*(2*v-1),.236*cos(tau*u),.236*sin(tau*u)),1.49,c.width);
   const radial=(x,r,a)=>V(s*x,r*cos(a),r*sin(a));
   for(let j=0;j<10;j++){
     const a=j*tau/10;
     for(const l of sides){
       const spoke=(u,v,b=0)=>{
         const angle=a+l*(.037+.114*v*v)+(.5-u)*mix(.244,.067,v);
         return radial(half-.048*(1-v)-.014*sin(pi*v)+b,.051+.185*v,angle)
       };
       skin(spin,alloy,4,9,(u,v)=>spoke(u,v,.004*sin(pi*u)),.021,.216);
       for(const k of [0,1])skin(spin,edge,2,8,(u,v)=>spoke(k,v,-.019*u),.019,.216);
       if(!remote)wire(spin,gun,v=>spoke(l===1?1:0,v,.0007),.00124,11,5)
     }
     const bolt=radial(half-.003,.225,a);
     rod(spin,gun,bolt,bolt.clone().add(V(s*.005,0,0)),.004,.004,6)
   }
   rod(spin,alloy,V(0,0,0),V(face*.872,0,0),.084,.069,32);
   ring(gun,face*.872,.056,.004);
   rod(spin,gun,V(face*.846,0,0),V(face*.904,0,0),.057,.048,32);
   rod(spin,gold,V(face*.89,0,0),V(face*.971,0,0),.041,.039,12);
   rod(spin,edge,V(face*.959,0,0),V(face*.978,0,0),.028,.028,24);
   ring(chrome,face*.979,.021,.0026);
   rod(spin,ink,V(face*.974,0,0),V(face*.983,0,0),.016,.016,8);
   if(!remote)for(let j=0;j<12;j++){
     const a=tau*j/12;
     rod(spin,ink,radial(abs(face)*.841,.055,a),radial(abs(face)*.879,.055,a),.0032,.0032,6)
   }
   rod(disc,rotor,V(offset,0,0),V(offset+s*.025,0,0),.198,.198,64);
   if(!remote){
     for(const r of [.142,.157,.18,.194])ring(gun,offset+s*.025,r,.00084,disc);
     for(let j=0;j<32;j++){
       const a=tau*j/32;
       const pt=radial(abs(offset)+.025,.167,a);
       rod(disc,ink,pt,pt.clone().add(V(s*.001,0,0)),.0036,.0036,6)
     }
   }
   box(upright,darkRed,offset,.006,.183,.076,.18,.074,.022);
   for(let i=-2;i<=2;i++)box(upright,gun,offset+.034*s,.006+.026*i,.183,.012,.007,.051,.002);
   bake(spin);bake(disc);bake(upright);
   const treadPart=spin.children.find(o=>o.material===tyre);
   treadPart.unloadedRubber=tyre;
   wheels.push({upright,spin,disc,front,s,c})
 }
 const contact=tex(384,768,(g,w,h)=>{
   function ellipse(x,z,a,b,strength){
     g.save();g.translate(w*(.5+x/3),h*(.5+z/6));g.scale(a*w/3,b*h/6);
     const p=g.createRadialGradient(0,0,0,0,0,1);p.addColorStop(0,'rgba(0,0,0,'+strength+')');
     p.addColorStop(.65,'rgba(0,0,0,'+strength*.84+')');p.addColorStop(1,'rgba(0,0,0,0)');
     g.fillStyle=p;g.fillRect(-1,-1,2,2);g.restore()
   }
   ellipse(0,-.23,1.235,2.93,.96);ellipse(0,-2.219,1.296,.54,.87);
   ellipse(0,1.612,1.207,.667,.85);
   for(const {s,c} of wheels){ellipse(c.x*s,c.z,.435,.697,.78);ellipse(c.x*s,c.z,.281,.242,1)}
 });
 const shade=add(root,new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,polygonOffset:true,
   polygonOffsetUnits:-3,polygonOffsetFactor:-2}),new T.PlaneGeometry(3,6),0,.012,0,-pi/2);
 shade.renderOrder=1;
 const pilot=makePilot();
 let brakeTemp=0;
 function update(dt,p,t){
   body.rotation.set(clamp(p.pitch,-.014,.012),0,clamp(p.roll,-.016,.016));
   body.position.y=clamp(p.heave,-.023,.029);
   flap.rotation.x=p.wing*.338;
   for(const {pivot,tip,piston} of hubs){
     const a=actuatorTip.copy(tip).applyQuaternion(flap.quaternion).add(flap.position);
     piston.position.lerpVectors(pivot,a,.5);
     const d=a.sub(pivot);piston.scale.y=d.length()/.5;
     piston.quaternion.setFromUnitVectors(up,d.normalize())
   }
   for(const [i,f] of fans.entries())f.rotation.z=(f.rotation.z+(i?1:-1)*dt*(4+112*p.fan))%tau;
   for(const {spin,disc,upright,s,front,c} of wheels){
     const k=Math.tan(p.steer),a=front?Math.atan(k/(1-s*c.x*k/3.04)):0;
     upright.rotation.y=-a;
     const v=(p.speed-p.yawRate*c.x*s)/cos(a);
     disc.rotation.x=spin.rotation.x=(spin.rotation.x-v*dt/c.r*(front?1:1-p.handbrake))%tau
   }
   brakeTemp=clamp(brakeTemp+dt*(abs(p.speed)*p.brake*.012-.51*brakeTemp),0,1);
   rotor.emissiveIntensity=2*Math.max(0,brakeTemp-.29)**2;
   tail.emissiveIntensity=1.27+p.brake*7;
   pilot.animate(dt,p,t)
 }
 const reflect=remote?null:reflections();
 if(!remote)visibility();
 return {root,body,update,reflect,reflectionDetail:remote?null:reflectionDetail,
   helmet:pilot.head,mirrors:pilot.mirrors,opponent:()=>makeX01(true)}
 // The base BRDF uses the circuit's irunoRadiance probes. A second, local
 // radiance field resolves individual branches, railings and sunlight in
 // the lacquer, glass and spun alloy without baking a view into the car.
 // Visibility is precomputed on the garage specimen in physical units.
 // Articulation and colours do not affect topology. Verify every batch
 // before applying a bake, so an edited body can always be inspected.
 function visibility(){
   const lookup=new Map();
   root.traverse(o=>{if(o.isMesh)lookup.set(o.parent.name+'|'+o.name,o)});
   for(const [g,name,n,s] of x01Bake){
     const obj=lookup.get(g+'|'+name);
     if(!obj||obj.geometry.attributes.position.count!==n||obj.material===tail||obj.material===lamp||obj.material===rotor)continue;
     const source=atob(s);
     const rgb=new Uint8Array(n*3);
     for(let i=0;i<n;i++){
       const k=source.charCodeAt(i);
       rgb[3*i]=rgb[3*i+1]=rgb[3*i+2]=Math.min(255,Math.round(255*pow(k/255,.83)))
     }
     obj.geometry.setAttribute('color',new T.BufferAttribute(rgb,3,true));
     const mat=obj.material.clone();mat.vertexColors=true;
     mat.customProgramCacheKey=obj.material.customProgramCacheKey;
     mat.onBeforeCompile=obj.material.onBeforeCompile;obj.material=mat;
     if(obj.unloadedRubber)obj.unloadedRubber=mat
   }
 }
 function reflections(){
   const env={value:null},matrix={value:new T.Matrix4()},exposure={value:1},amber={value:0};
   const spots={},last=V(1e4,1e4,1e4),centre=V();
   let current=null,index=0;
   function probe(n){
     const rt=new T.WebGLCubeRenderTarget(n,{type:hdr,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
     const lens=new T.CubeCamera(.09,2200,rt);
     return {rt,lens}
   }
   function finish(mat,kind){
     mat.customProgramCacheKey=()=>'UNO lacquer '+kind;
     mat.onBeforeCompile=shader=>{
       Object.assign(shader.uniforms,{unoLight:env,unoFrame:matrix,unoScale:exposure,unoAmber:amber});
       shader.fragmentShader='#define UNO_FINISH '+kind+'\nuniform samplerCube unoLight;uniform mat4 unoFrame;uniform float unoScale,unoAmber;\n'+
         shader.fragmentShader.replace('#include <opaque_fragment>',`
          vec3 viewN=normalize(vViewPosition);
          vec3 N=normal;
          #if UNO_FINISH == 1 || UNO_FINISH == 2
            N=normalize(mix(clearcoatNormal,normal,.061));
          #endif
          vec3 reflectionDir=inverseTransformDirection(reflect(-viewN,N),viewMatrix);
          vec3 localRay=mat3(unoFrame)*reflectionDir;
          vec3 xyz=(unoFrame*vec4(cameraPosition-vViewPosition*mat3(viewMatrix),1.)).xyz;
          float cosA=clamp(abs(dot(viewN,N)),0.,1.);
          float edgeFalloff=pow(1.-cosA,4.);
          float directSky=smoothstep(-.08,.36,reflectionDir.y);
          float lod=1.2;
          #if UNO_FINISH == 2
            lod=2.33;
          #elif UNO_FINISH == 3
            lod=.43;
          #endif
          vec3 unoRadiance=textureLod(unoLight,reflectionDir,lod).rgb;
          unoRadiance*=mix(vec3(.65,.57,.54),vec3(1.07,.99,.94),directSky);
          // Approximate reflected occlusion inside the two tunnels and
          // along the undercut upper surface of the sidepod.
          #ifdef USE_COLOR
            unoRadiance*=vColor.rgb;
          #endif
          float X=abs(xyz.x);
          float trough=(1.-smoothstep(.045,.25,abs(X-.43)))*(1.-smoothstep(.15,.39,xyz.y))*smoothstep(1.,1.76,-xyz.z);
          float apron=(1.-smoothstep(.09,.22,xyz.y))*(1.-smoothstep(1.65,2.52,abs(xyz.z)));
          float recess=1.-.61*max(trough,apron);
          #if UNO_FINISH == 3
            float vRim=pow(1.-cosA,2.36);
            // The visor and eyes are behind the optically coated central
            // portion. Taper the coating into the darker side laminates.
            float sight=(1.-smoothstep(.161,.333,abs(xyz.x)))*(1.-smoothstep(.758,.852,xyz.y))*
              (1.-smoothstep(-.641,-.262,xyz.z));
            float clearPath=1.-.82*sight;
            diffuseColor.a=(.193+.714*vRim)*clearPath;
            outgoingLight=outgoingLight*.47+unoRadiance*unoScale*(.132+.696*vRim);
          #elif UNO_FINISH == 2
            vec3 w=texture2D(map,vMapUv).rgb;
            float sheen=smoothstep(.006,.047,w.r);
            outgoingLight=(outgoingLight*.81+unoRadiance*unoScale*(.009+.026*sheen+.234*edgeFalloff))*recess;
          #elif UNO_FINISH == 1
            float metallicDust=texture2D(map,vMapUv).r;
            vec3 highlight=unoRadiance*(.028+.326*edgeFalloff)*unoScale;
            vec3 chips=vec3(.152,.012,.009)*pow(metallicDust,4.)*(.19+.8*directSky);
            outgoingLight=(outgoingLight*.91+highlight+chips)*recess;
          #elif UNO_FINISH == 4
            outgoingLight+=vec3(.53,.322,.127)*unoRadiance*unoScale;
          #else
            outgoingLight+=unoRadiance*unoScale*(.092+.34*edgeFalloff);
          #endif
          if(unoAmber>.5){
            // Low, warm backlight reflected by the individual coatings.
            vec3 d=normalize(localRay);
            vec3 lightDir=normalize(vec3(-.54,.255,.93));
            float g=max(0.,dot(d,lightDir));
            float cutout=smoothstep(.022,.58,xyz.y);
            float lobe=pow(g,278.)*2.05+pow(g,29.)*.16;
            float strip=exp(-pow(abs(.166-d.y)*22.,2.))*smoothstep(.1,.89,d.z);
            vec3 amber=vec3(1.,.531,.184)*(lobe+.157*strip)*cutout;
            #ifdef USE_COLOR
             amber*=vColor.rgb;
            #endif
            #if UNO_FINISH == 1
             outgoingLight+=amber*(.312+1.22*edgeFalloff);
            #elif UNO_FINISH == 2
             outgoingLight+=amber*(.17+sheen*.44);
            #elif UNO_FINISH == 3
             outgoingLight+=amber*(.587+edgeFalloff);
            #else
             outgoingLight+=amber*.57;
            #endif
          }
          #include <opaque_fragment>
         `)
     }
   }
   finish(red,1);finish(darkRed,1);finish(carbon,2);finish(glazing,3);finish(gold,4);finish(chrome,5);
   return (state,force,period=[6,4,3][quality],defer=false)=>{
     amber.value=Number(options.inspect&&options.studio);
     const parked=options.inspect||!state.started;
     const n=parked?512:128;
     const {rt,lens}=spots[n]??=probe(n);
     matrix.value.copy(body.matrixWorld).invert();
     centre.set(0,.924,-.37).applyMatrix4(body.matrixWorld);
     const reset=rt!==current||force||last.distanceToSquared(centre)>3025;
     if(!reset&&(parked||defer||frame%period))return;
     const prev=renderer.getRenderTarget(),shadows=renderer.shadowMap.needsUpdate;
     const face=renderer.getActiveCubeFace(),mip=renderer.getActiveMipmapLevel();
     // Pit spares share the alloy finish. Unbind the cube during its own capture.
     env.value=null;root.visible=false;renderer.shadowMap.needsUpdate=false;
     try{
       lens.position.copy(centre);exposure.value=parked?1.08:.76;
       if(reset){
         lens.update(renderer,scene);current=rt;env.value=rt.texture;index=0
       }else{
         const k=[0,5,1,4,2,0,5,1,4,3][index++%10];
         lens.updateMatrixWorld();renderer.setRenderTarget(rt,k);renderer.render(scene,lens.children[k])
       }
       last.copy(centre)
     }finally{
       env.value=rt.texture;root.visible=true;renderer.setRenderTarget(prev,face,mip);renderer.shadowMap.needsUpdate=shadows
     }
   }
 }
 function makePilot(){
   const fixed=group(body,'Seat / cowl'),head=group(body,'Helmet',0,.685,-.418);
   head.scale.set(.89,.903,.918);
   const seat=std(0x181719,.87,.02),cloth=std(0x28222a,.84,0),strap=std(0xcd1223,.68,.02);
   const visor=lacquer(0x171624,.164,.61,{envMapIntensity:1.16,clearcoat:.4,clearcoatRoughness:.137});
   const cap=curve([[-.149,.103,.119,-.013],[-.14,.125,.149,-.022],[-.124,.137,.155,-.022],
     [-.071,.143,.165,-.01],[-.026,.151,.163,0],[.022,.151,.16,.004],[.078,.14,.148,.006],
     [.11,.122,.127,.007],[.139,.087,.091,.011],[.155,.042,.041,.013],[.161,0,0,.012]]);
   function helmet(a,y,delta=0){
     const [w,r,c]=cap(y);return V((w+delta)*sin(a),y,c-(r+delta)*cos(a))
   }
   skin(head,darkRed,64,36,(u,v)=>helmet(tau*u,-.149+.31*v),.91,.36);
   const band=(a,y)=>helmet(a,y+.066*sin(a)**2-.009*cos(a),.0017);
   for(const [base,height,mat] of [[-.119,.018,ink],[-.102,.008,gold],[-.094,.038,carbon],[-.058,.005,gold],[.031,.008,gold],[.038,.034,carbon],[.073,.005,gold]]){
     skin(head,mat,76,4,(u,v)=>band(u*tau,base+height*v),.905,height)
   }
   for(const [inset,offset,mat] of [[.009,.006,ink],[.004,.009,gold],[.001,.011,visor]]){
     skin(head,mat,54,9,(u,v)=>{
       const q=2*u-1,b=pow(abs(q),6);
       return helmet(q*(1.35+3*inset),mix(-.041+.047*b-inset,.066-.028*b+inset,v),offset+.01*(1-b))
     })
   }
   for(const s of sides){
     for(const [r,m,t] of [[.022,ink,.154],[.018,chrome,.158],[.008,gun,.16]]){
       rod(head,m,V(s*(t-.012),.019,-.029),V(s*t,.019,-.029),r,r,16)
     }
     for(let i=0;i<3;i++){
       wire(head,ink,u=>helmet(s*(.254+.114*i),-.1+.04*u,.005),.004,6)
     }
     wire(head,gold,u=>helmet(s*(1.06-.61*u),.103+.053*u,.0027),.0023,20)
   }
   skin(head,uno,22,4,(u,v)=>helmet((.5-u)*.49,.071+.022*v,.006));
   box(head,edge,0,-.083,-.181,.068,.029,.009,.003,-.06);
   for(let j=0;j<3;j++)box(head,gun,0,-.091+.008*j,-.187,.05,.003,.003);
   wire(head,ink,u=>helmet(u*tau,-.145,.002),.005,52,6,true);bake(head);
   box(fixed,seat,0,.398,-.178,.462,.423,.16,.064,-.37);
   box(fixed,seat,0,.619,-.133,.345,.261,.093,.04,-.26);
   ball(fixed,cloth,0,.398,-.358,.216,.227,.134,-.414);
   ball(fixed,ink,0,.592,-.299,.124,.092,.104);
   for(const s of sides){
     ball(fixed,cloth,s*.161,.523,-.378,.081,.083,.123,-.23);
     const route=new T.CatmullRomCurve3([V(s*.139,.561,-.158),V(s*.121,.611,-.339),
       V(s*.131,.592,-.451),V(s*.115,.51,-.498),V(s*.055,.371,-.546)]);
     const belt=(u,v)=>route.getPoint(v).add(V((u-.5)*.056,0,0));
     skin(fixed,strap,5,22,belt);
     for(const u of [.063,.933])wire(fixed,darkRed,v=>belt(u,v),.0018,30);
     box(fixed,gun,s*.12,.52,-.501,.065,.037,.016,.004,.44,0,-s*.23);
     box(fixed,strap,s*.12,.52,-.508,.049,.023,.012,.003,.44,0,-s*.23);
     box(fixed,seat,s*.219,.454,-.309,.056,.309,.352,.027,-.31)
   }
   // Carbon dash and a recessed cowl connecting the two digital mirrors.
   skin(fixed,carbon,44,22,(u,v)=>{
     const q=u*2-1;return V(.328*q,.519+.038*(1-q*q)+.014*v,-.912-.456*v+.064*q*q)
   },.67,.31);
   box(fixed,carbon,0,.47,-.959,.605,.132,.133,.044);
   wire(fixed,gun,u=>V(.324*(2*u-1),.519+.038*(1-(2*u-1)**2),-.911+.064*(2*u-1)**2),.009,48);
   const pivot=group(body,'Column',0,.562,-.857),rim=group(pivot,'UNOwheel');
   pivot.rotation.x=-.29;
   rod(fixed,gun,V(0,.506,-1.029),V(0,.562,-.857),.036,.027,20);
   rod(fixed,gold,V(0,.55,-.891),V(0,.553,-.879),.038,.038,24);
   const wear=remote?null:driverClothing(cabinTools(),'x01'),arms=[];
   box(rim,carbon,0,.005,0,.218,.147,.031,.019);
   box(rim,ink,0,.018,.014,.169,.096,.014,.008);
   box(rim,gun,0,.018,.021,.162,.09,.004,.004);
   const lcd=tex(768,416,()=>{}),ctx=lcd.image.getContext('2d');
   const oled=new T.MeshBasicMaterial({map:lcd,toneMapped:false});
   add(rim,oled,new T.PlaneGeometry(.158,.086),0,.018,.024);
   let last='',refresh=-1;
   function dash(p,t){
     if(remote||t>=refresh&&t-refresh<.033)return;refresh=t;
     const speed=Math.round(3.6*abs(p.speed)),rpm=10*Math.round(p.rpm/10);
     const key=[rpm,p.gear,speed,p.mode,Math.round(p.energy*100),Math.round(p.heat),p.thermalCut].join();
     if(last===key)return;last=key;
     const c=ctx,amber='#ffbe54',pale='#f1f3f8',cyan='#5bffd6';
     c.fillStyle='#06080d';c.fillRect(0,0,768,416);
     function txt(str,x,y,size,color,align='center'){
       c.textAlign=align;c.fillStyle=color;c.font='bold '+size+'px Arial';c.fillText(str,x,y)
     }
     const bars=clamp((rpm-10500)/5650,0,1);
     for(let i=0;i<20;i++){
       c.fillStyle=i<bars*20?i<9?cyan:i<15?amber:'#ff3834':'#252932';
       c.fillRect(16+37*i,16,31,27)
     }
     txt('UNO   X-01',22,96,32,amber,'left');txt(['CIRCUIT','VELOCITY','OVERDRIVE'][p.mode],743,96,32,pale,'right');
     txt(p.gear<0?'R':p.gear,382,303,236,pale);
     txt(speed,143,245,106,pale);txt('KM/H',143,295,37,amber);
     txt(rpm,614,235,70,pale);txt('RPM',614,295,37,amber);
     txt(Math.round(p.energy*100/6)+'%',22,374,46,cyan,'left');
     c.fillStyle='#253236';c.fillRect(168,343,274,25);c.fillStyle=cyan;c.fillRect(168,343,274*p.energy/6,25);
     txt(Math.round(p.heat)+'°C',744,374,40,p.thermalCut?'#ff3737':amber,'right');
     txt((p.harvest>0?'+':'')+Math.round(p.harvest||p.boost)+' kW',550,372,33,p.harvest?cyan:pale);
     lcd.needsUpdate=true
   }
   for(const s of sides){
     const blade=group(rim,'Paddle '+s,s*.061,.002,-.0385);
     box(blade,chrome,s*.02346,.0216,-.00845,.0685,.0206,.00748,.00288,0,.127*s);
     rod(blade,gun,V(s*.011,.003,-.005),V(s*.014,.019,-.007),.0038,.004,10);
     rod(rim,chrome,V(s*.061,.002,-.04),V(s*.061,.002,-.012),.004,.004,10);
     const loop=[V(s*.073,.065,0),V(s*.118,.076,0),V(s*.13,.055,0),V(s*.127,0,0),V(s*.126,-.049,0),V(s*.108,-.073,0),V(s*.065,-.061,0)];
     wire(rim,ink,loop,.015,38,10);
     wire(rim,darkRed,loop.slice(0,3),.0162,16,10);
     for(const [x,y,r,m] of [[.095,.048,.009,strap],[.095,.016,.008,gold],[.094,-.016,.009,white],[.067,-.044,.012,red],[.037,-.044,.012,gold]]){
       rod(rim,edge,V(s*x,y,.013),V(s*x,y,.023),r+.002,r+.002,16);
       rod(rim,m,V(s*x,y,.023),V(s*x,y,.027),r,r,16);
       if(y<-.03)box(rim,ink,s*x,y+.004,.0277,.002,.014,.0014,0,0,0,.47*s)
     }
     if(wear){
       const palm=wear.grip(rim,s);palm.position.set(s*.127,.0018,0);palm.scale.setScalar(.94);
       arms.push({s,palm,blade,upper:wear.limb(body,false,s),fore:wear.limb(body,true,s),
         shoulder:V(s*.154,.536,-.392),elbow:V(),grip:V(s*.133,-.022,.061),hand:V()})
     }else ball(rim,strap,s*.128,0,.025,.044,.054,.043)
   }
   skin(rim,uno,10,2,(u,v)=>V(.039*(u-.5),-.051+.013*v,.0166));
   bake(fixed);bake(rim);
   const line=V(),bend=V(),dir=V();
   function armPart(limb,a,b){
     dir.subVectors(b,a);limb.position.copy(a);limb.scale.y=dir.length()/limb.userData.length;
     limb.quaternion.setFromUnitVectors(up,dir.normalize())
   }
   let age=1,gear=1,lever=0;
   function animate(dt,p,t){
     const lock=1.32*Math.tanh(p.steer*5.8);rim.rotation.z=-lock;
     head.rotation.set(-.043*p.brake+.002*sin(49*t),-.16*lock+.009*sin(t*2.1),-.067*lock,'YXZ');
     head.position.x=.009*lock;
     if(gear!==p.gear&&p.started){lever=p.gear>gear?1:-1;age=0}
     age+=dt;gear=p.gear;
     for(const {s,palm,blade,upper,fore,shoulder,elbow,grip,hand} of arms){
       const pull=lever===s?smooth(0,.031,age)*(1-smooth(.055,.141,age)):0;
       palm.pose(pull,4*pull*(1-pull));blade.rotation.y=-.174*s*pull;
       hand.copy(grip).applyQuaternion(rim.quaternion).applyQuaternion(pivot.quaternion).add(pivot.position);
       line.subVectors(hand,shoulder);const d2=line.lengthSq();line.normalize();
       bend.set(s*.217,-1,0);bend.addScaledVector(line,-bend.dot(line)).normalize();
       elbow.lerpVectors(shoulder,hand,.5).addScaledVector(bend,sqrt(Math.max(.0001,.228**2-.25*d2)));
       elbow.x=s*Math.min(elbow.x*s,.217);
       armPart(upper,shoulder,elbow);armPart(fore,elbow,hand)
     }
     dash(p,t)
   }
   return {head,animate,mirrors:remote?null:videoMirrors()}
 }
 // The two door-mounted displays look along the flanks from just outside
 // the wheel pods. Hide the screens themselves while rendering the feeds.
 function videoMirrors(){
   const cam=new T.PerspectiveCamera(35,2.5,.068,1450),target=V(),axis=V();
   let next=0;
   const list=sides.map(s=>{
     const rt=new T.WebGLRenderTarget(320,128,{type:hdr});
     rt.texture.repeat.x=-1;rt.texture.offset.x=1;
     const mount=group(body,'Digital rear view '+s,.264*s,.549,-.947);
     mount.rotation.set(-.239,-.421*s,0,'YXZ');
     box(mount,edge,0,0,0,.142,.064,.021,.008);
     const panel=add(mount,ink,new T.PlaneGeometry(.132,.0528),0,0,.011);
     const active=new T.MeshBasicMaterial({map:rt.texture,toneMapped:false});return {s,rt,panel,active}
   });
   return (live,force,period,defer)=>{
     for(const a of list)a.panel.material=live?a.active:ink;
     if(!live||defer||(!force&&frame%[4,2,1][quality]))return;
     const saved=renderer.shadowMap.needsUpdate,prev=renderer.getRenderTarget();
     renderer.shadowMap.needsUpdate=false;for(const a of list)a.panel.visible=false;
     try{
       const mx=body.matrixWorld;
       for(const {s,rt} of force?list:[list[next++%2]]){
         cam.position.set(s*1.025,.748,-.75).applyMatrix4(mx);
         target.set(s*2.64,.408,6.66).applyMatrix4(mx);
         cam.up.copy(axis.set(0,1,0).transformDirection(mx));cam.lookAt(target);
         renderer.setRenderTarget(rt);renderer.render(scene,cam)
       }
     }finally{
       renderer.setRenderTarget(prev);renderer.shadowMap.needsUpdate=saved;
       for(const a of list)a.panel.visible=true
     }
   }
 }
}
