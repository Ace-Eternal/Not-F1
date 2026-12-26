// Local modelling tools for cabin assemblies. Visible trim is batched at each
// moving pivot to preserve steering, fingertip and gauge transforms.
function cabinTools(){
 const T=THREE,pi=Math.PI,tau=2*pi;
 const group=(parent,name,x=0,y=0,z=0)=>{
   const o=new T.Group();o.name=name;o.position.set(x,y,z);parent.add(o);return o
 };
 const mat=(name,color,roughness=.64,metalness=.0,extra={})=>new T.MeshStandardMaterial({
   name,color,roughness,metalness,side:T.DoubleSide,...extra
 });
 function mesh(parent,m,g,x=0,y=0,z=0,rx=0,ry=0,rz=0){
   const part=new T.Mesh(g,m);
   part.name=m.name;part.position.set(x,y,z);part.rotation.set(rx,ry,rz,'YXZ');
   part.castShadow=!m.transparent&&!m.isMeshBasicMaterial;part.receiveShadow=true;
   parent.add(part);return part
 }
 const box=(p,m,x,y,z,w,h,d,r=0,rx=0,ry=0,rz=0)=>mesh(p,m,r?new RoundedBoxGeometry(w,h,d,r>.008?3:2,r):new T.BoxGeometry(w,h,d),x,y,z,rx,ry,rz);
 const oval=(p,m,x,y,z,w,h,d,rx=0,ry=0,rz=0)=>mesh(p,m,new T.SphereGeometry(1,24,15).scale(w,h,d),x,y,z,rx,ry,rz);
 const disc=(p,m,x,y,z,r,h,n=32,rx=pi/2,ry=0,rz=0)=>mesh(p,m,new T.CylinderGeometry(r,r,h,n),x,y,z,rx,ry,rz);
 const ring=(p,m,x,y,z,r,t,n=56,rx=0,ry=0,rz=0)=>mesh(p,m,new T.TorusGeometry(r,t,10,n),x,y,z,rx,ry,rz);
 const tube=(p,m,r,pts,n=22,round=8,loop=false)=>mesh(p,m,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(a=>a.isVector3?a:vec(...a)),loop),n,r,round,loop));
 function loft(p,m,n,k,point,flip=false){
   let pos=[],ix=[],uv=[];
   for(let j=0;j<=k;j++)for(let i=0;i<=n;i++){
     const u=i/n,v=j/k;
     pos.push(...point(u,v));uv.push(u,v);
     if(!i||!j)continue;
     const h=pos.length/3-1;
     if(flip)ix.push(h-n-2,h-1,h,h-n-2,h,h-n-1);
     else ix.push(h-n-2,h-n-1,h,h-n-2,h,h-1)
   }
   return mesh(p,m,meshData(pos,ix,uv))
 }
 function bake(p){
   const buckets=new Map();
   for(let o of [...p.children]){
     if(!o.isMesh)continue;
     const g=o.geometry.index?o.geometry.toNonIndexed():o.geometry;
     o.updateMatrix();g.applyMatrix4(o.matrix);
     if(!buckets.has(o.material))buckets.set(o.material,[]);
     buckets.get(o.material).push(g);p.remove(o)
   }
   for(const [m,gs] of buckets)mesh(p,m,mergeGeometries(gs,false))
 }
 const black=mat('Neoprene',0x0f1216,.69),gun=mat('Black anodised alloy',0x282b2e,.32,.66);
 const alu=mat('Brushed aluminium',0xb7b8b2,.283,.807),stitch=mat('Natural stitch',0xd2cab5,.76);
 const micro=tex(256,256,(g,w,h)=>{
   const R=rng(752);
   for(let j=0;j<h;j+=2)for(let i=0;i<w;i+=2){
     const l=87+R()*95+(Math.floor(i/2+j/2)%2)*48;
     g.fillStyle='rgb('+l+','+l+','+l+')';g.fillRect(i,j,2,2);
   }
 });
 micro.colorSpace=T.NoColorSpace;micro.wrapS=micro.wrapT=T.RepeatWrapping;micro.repeat.set(4,3);micro.anisotropy=4;
 // Fine alternating twill plus slubs in the warp; keep the fibre pattern
 // in linear light so pale panels retain the same contrast as dark sleeves.
 const twill=tex(512,512,(g,w,h)=>{
   const R=rng(1010),pixels=g.createImageData(w,h);
   for(let i=0;i<w*h;i++){
      const u=i%w,v=i>>9,t=2*pi*(u+v)*.09375;
      const yarn=12*Math.sin(t)*Math.cos(pi*v*.5)+9*Math.cos(pi*(u-v)*.5)+5*Math.sin(v*pi/8);
      const k=225+(R()-.5)*33+yarn;
      const b=pixels.data;b[4*i]=k+1;b[4*i+1]=k;b[4*i+2]=k-2;b[4*i+3]=255;
   }
   g.putImageData(pixels,0,0)
 });
 twill.colorSpace=T.NoColorSpace;twill.wrapS=twill.wrapT=T.RepeatWrapping;twill.anisotropy=6;
 const fabric=(name,c,k=.0006)=>mat(name,c,.804,0,{map:twill,bumpMap:micro,bumpScale:k*1.6});
 return {T,pi,tau,group,mesh,box,mat,oval,disc,ring,tube,loft,bake,black,gun,alu,stitch,fabric,micro}
}
function driverClothing(tools,series){
 const {T,pi,tau,group,mesh,mat,oval,tube,loft,bake,black,stitch,fabric}=tools;
 const gt=series==='gt',uno=series==='x01',formula=uno||series==='f97';
 const white=fabric('Fireproof twill',0xe9e6d9);
 const sleeve=fabric('Quilted sleeve',uno?0x232028:formula?0x123682:gt?0x1d2026:0x3e5961);
 const glove=fabric('Suede palm',uno?0x210f16:formula?0x121a3f:gt?0x8d1914:0x18343b,.0011);
 const wrist=fabric('Gauntlet piping',formula?0xd49d2e:gt?0xbd231b:0xb45426);
 const panel=fabric('Glove facing',uno?0x911327:formula?0xe2e1d3:gt?0xcc2b23:0xd1c6ab);
 const clothLabel=tex(512,208,(g,w,h)=>{
   g.fillStyle=gt?'#1e2023':formula?'#131e48':'#17343b';g.fillRect(0,0,w,h);
   g.strokeStyle='#eee1c6';g.lineWidth=5;g.strokeRect(10,10,w-20,h-20);
   g.fillStyle='#f8efe4';g.font='italic 1000 84px Arial';g.textAlign='center';
   g.fillText(uno?'UNO':gt?'VELOCE':'AURORA',w/2,103,406);
   g.fillStyle=gt?'#ff4940':formula?'#febe28':'#ef996e';
   g.font='bold 41px Arial';g.fillText(uno?'X  –  0 1':gt?'C O R S A':formula?'F 9 7':'S E R R A',w/2,161);
   for(let i=0;i<24;i++){g.fillStyle='#e8e1c487';g.fillRect(23+i*19,18,9,3);g.fillRect(23+i*19,h-21,9,3)}
 });
 const badge=mat('Embroidered patch',0xffffff,.726,0,{map:clothLabel});
 const cloth=scans['Gauntlet'+(formula?'F97':gt?'GT':'Serra')];
 const cover=mat('Racing glove / '+series,0xffffff,1,0,{
   map:uno?null:cloth,normalMap:silverArrows.images.Glove44_N,normalScale:new T.Vector2(.64,.64),
   roughnessMap:silverArrows.images.Glove44_R
 });
 if(uno)cover.color.setHex(0x302730);
 const model=JSON.parse(document.getElementById('vd-gloves').textContent)[formula?'single':'road'];
 const binary=Uint8Array.from(atob(model),c=>c.charCodeAt(0)).buffer;
 function grip(parent,s){
   const hand=group(parent,s>0?'Right glove':'Left glove');
   const [n,k]=new Uint32Array(binary,0,2),buf=new Int16Array(binary,8,n*8);
   const ix=new Uint16Array(binary,8+n*16,k).slice();
   if(s<0)for(let i=0;i<ix.length;i+=3){const a=ix[i];ix[i]=ix[i+1];ix[i+1]=a}
   const pos=new Float32Array(n*3),normal=new Float32Array(n*3),uv=new Float32Array(n*2);
   const open=new Float32Array(3*n),contact=new Float32Array(3*n),curve=new Float32Array(3*n);
   for(let j=0;j<n;j++){
     const b=j*8,i=j*3;
     const x=buf[b]/256,y=buf[b+1]/256,z=buf[b+2]/256;
     pos[i]=s*x*.001;pos[i+1]=y*.001;pos[i+2]=z*.001;
     normal[i]=s*buf[b+3]/32767;normal[i+1]=buf[b+4]/32767;normal[i+2]=buf[b+5]/32767;
     const u=(buf[b+6]&65535)/65535;
     uv[2*j]=s<0&&u>.5&&(buf[b+7]&65535)>32768?1-u:u;
     uv[2*j+1]=1-(buf[b+7]&65535)/65535;
     if(formula){
       // The index stays on the aluminium paddle. Its tip is carried
       // around the paddle hinge, with a separate half-stroke correction.
       const w=smooth(18.75,20.15,y)*smooth(18,47.7,-z);
       const dx=x+65,dz=z+41;
       const a=.174,c=Math.cos(a),q=Math.sin(a);
       open[i]=s*((c-1)*dx-q*dz)*w*.001;
       open[i+2]=(q*dx+(c-1)*dz)*w*.001;
       contact[i]=s*((Math.cos(a/2)-1)*dx-Math.sin(a/2)*dz)*w*.001-open[i]*.5;
       contact[i+2]=(Math.sin(a/2)*dx+(Math.cos(a/2)-1)*dz)*w*.001-open[i+2]*.5
     }else{
       // The hand unfolds before clearing the rim. Around the H-pattern
       // lever, the palm spreads over the sphere of the shift knob.
       // Roll each finger off the rim at constant centreline length. The
       // radius over the outer skin increases while the arc angle decreases.
       const cx=-(y*y)/328,offset=x-cx,r=Math.hypot(offset,z);
       // The air channel at -11 separates the opposing thumb pad.
       const thumb=z> -11?smooth(4,23,-x)*smooth(-21,17,y)*(1-smooth(40,57,z)):0;
       const theta=Math.atan2(offset,z)+(offset<0&&z< -11?2*pi:0);
       const base=.955,angle=Math.max(0,theta-base);
       const rx=Math.sin(base),rz=Math.cos(base);
       function straighten(amount,dst){
         const t=(1-amount)*angle+base;
         const dr=29.5*amount/(1-amount),nr=r+dr;
         const dx=angle>0?nr*Math.sin(t)-dr*rx-offset:0;
         const dz=angle>0?nr*Math.cos(t)-dr*rz-z:0;
         const lift=amount/.586*thumb,sy=.326*lift,sx=.207*lift;
         const a=x+20,b=y-5,c=z-40,h=c*Math.cos(sy)-a*Math.sin(sy);
         dst[i]=s*(dx+a*(Math.cos(sy)-1)+c*Math.sin(sy))*.001;
         dst[i+1]=(b*(Math.cos(sx)-1)-h*Math.sin(sx))*.001;
         dst[i+2]=(dz+b*Math.sin(sx)+h*Math.cos(sx)-c)*.001
       }
       straighten(.586,open);straighten(.293,curve);
       for(let q=0;q<3;q++)curve[i+q]-=.5*open[i+q];
       const d=Math.hypot(x,y,z),scale=(1-smooth(16.8,55,d))*9.15/Math.max(d,1);
       contact[i]=s*scale*x*.001;contact[i+1]=scale*y*.001;contact[i+2]=scale*z*.001
     }
   }
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(normal,3));
   g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(new T.BufferAttribute(ix,1));
   if(formula||s>0){
     const poses=formula?[open,contact]:[open,contact,curve];
     g.morphTargetsRelative=true;
     g.morphAttributes.position=poses.map(data=>new T.BufferAttribute(data,3));
     // Form normals on the welded cloth rather than the UV islands. The
     // correction at half travel is relative to both end poses.
     const dst=new T.BufferGeometry(),vertices=new Float32Array(pos.length);
     const pool=new Map(),ids=new Uint16Array(n);
     for(let j=0;j<n;j++){
       const index=3*j,token=pos[index]+','+pos[index+1]+','+pos[index+2];
       if(!pool.has(token))pool.set(token,pool.size);
       ids[j]=pool.get(token)
     }
     dst.setIndex(new T.BufferAttribute(ix.map(i=>ids[i]),1));
     dst.setAttribute('position',new T.BufferAttribute(vertices,3));
     function changed(d,c=0){
       for(let j=0;j<n;j++)for(let a=0;a<3;a++){
          const i=j*3+a;
          vertices[ids[j]*3+a]=pos[i]+d[i]+open[i]*c
       }
       dst.computeVertexNormals();
       const data=dst.attributes.normal.array,out=new Float32Array(pos.length);
       for(let j=0;j<n;j++)for(let a=0;a<3;a++)out[j*3+a]=data[ids[j]*3+a]-normal[j*3+a];
       return out
     }
     const full=changed(open),half=changed(formula?contact:curve,.5);
     for(let i=0;i<half.length;i++)half[i]-=.5*full[i];
     const frames=formula?[full,half]:[full,changed(contact),half];
     g.morphAttributes.normal=frames.map(data=>new T.BufferAttribute(data,3));
     dst.dispose()
   }
   const skin=mesh(hand,cover,g);
   if(formula||s>0)hand.pose=(u,v)=>{skin.morphTargetInfluences[0]=u;skin.morphTargetInfluences[1]=v;if(!formula)skin.morphTargetInfluences[2]=4*u*(1-u)};
   return hand
 }
 function limb(parent,fore,side){
   const p=group(parent,fore?'Forearm':'Upper arm'),k=fore?.266:.292;
   const surface=(u,t,extra=0)=>{
      const a=u*tau,joint=.46+1.16*Math.exp(-Math.pow((t-(fore?.13:.87))*6.,2));
      const pleat=(Math.sin(t*61+Math.sin(a)*2.47)+.53*Math.sin(t*107+2.74*Math.sin(a*2)))*.0023*joint+
                   .00176*Math.cos(a*6+side*t*3.5)*Math.sin(pi*t);
      const radius=(fore?.049+.0098*Math.sin(t*pi)-t*.0105:.0692-t*.0155)+pleat*(fore?1:.945)+extra;
      return [radius*Math.sin(a),t*k,.929*radius*Math.cos(a)]
   };
   loft(p,sleeve,48,68,surface);
   // Cover the shoulder even at the limit of a head turn. The raised
   // elbow darts and seams follow the same cross-sections as the twill.
   oval(p,sleeve,0,.013,0,fore?.052:.071,fore?.056:.101,fore?.05:.068);
   for(const u of [.21,.61,.91]){
      loft(p,fore?stitch:glove,2,68,(a,t)=>surface(u+.0052*(a-.5),t,.00109));
      if(fore)loft(p,wrist,2,68,(a,t)=>surface(u+.009+.0046*(a-.5),t,.00105))
   }
   for(const u of [.05,.52,.83])loft(p,glove,2,27,(a,t)=>
     surface(u+.0029*(a-.5)+side*.047*Math.sin(t*pi),.036+.436*t,.00101));
   for(let i=0;i<4;i++)loft(p,fore?sleeve:glove,37,3,(u,v)=>
     surface(u,.027+i*.032+.012*Math.sin(u*tau+.044*i)+v*.008,.00131));
   if(fore){
     const cuff=(a,t,ex=0)=>surface(a,.55+.447*t,.004+.002*Math.sin(3*t)+ex);
     loft(p,glove,48,37,cuff);
     for(const [start,width,m] of [[0,.064,wrist],[.115,.072,panel],[.708,.223,black],[.741,.039,stitch],[.901,.026,wrist]]){
       loft(p,m,56,9,(u,v)=>cuff(u,start+width*v,start>.72?.00298:.00161))
     }
     for(let i=0;i<2;i++){
        const base=i*.5;
        for(const delta of [-.116,.116]){
          loft(p,wrist,3,19,(u,t)=>cuff(base+delta*(1-.39*t)+.008*u,.101+.621*t,.00165));
          loft(p,stitch,2,19,(u,t)=>cuff(base+delta*1.12*(1-.39*t)+.003*u,.101+.621*t,.00169))
        }
        loft(p,badge,16,12,(u,v)=>cuff(base+.135*(u-.5),.332+.198*v,.00219))
     }
     // Roll the gauntlet over the wrist, with the hem proud of its facing.
     loft(p,black,56,4,(u,v)=>cuff(u,.965+v*.034,.00183+.00087*Math.sin(v*pi)));
     oval(p,glove,0,k-.009,0,.04,.0174,.037);
   }else{
     for(const [y,m] of [[.21,wrist],[.235,white]])loft(p,m,36,5,(u,v)=>surface(u,y+.024*v,.00156))
   }
   bake(p);p.userData.length=k;return p
 }
 return {grip,limb,sleeve,panel,wrist,white,glove,badge}
}
