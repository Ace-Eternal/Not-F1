// Construction coordinates are metres. Each site has its own pivot and local
// space. Small parts are welded into material batches before they reach the GPU.
function circuitWorkshop(paddock){
 const T=THREE,pi=Math.PI,tau=pi*2,sites=[],flags=[],R=rng(121935);
 const pick=a=>a[Math.floor(R()*a.length)],range=(lo,hi)=>mix(lo,hi,R());
 const whole=new T.Group();whole.name='Vale Dourado / roadside';scene.add(whole);
 const iron=0x3e4848,al=0x98a19b,linen=0xe5e1d1,black=0x151b20,sand=0xbab3a0,red=0xba382c,green=0x0f4947,ochre=0xe8a334,blue=0x375075;
 const unit=new T.BoxGeometry(),tube=new T.CylinderGeometry(.5,.5,1,7),drum=new T.CylinderGeometry(.5,.5,1,20);
 const ball=new T.SphereGeometry(.5,9,6),plane=new T.PlaneGeometry(1,1),up=vec(0,1,0);
 const mat=(name,opts)=>{let m=new T.MeshStandardMaterial({vertexColors:true,...opts});m.name=name;return m};
 const metal=mat('Galvanised steel',{metalness:.48,roughness:.544});
 const enamel=mat('Baked enamel',{metalness:.088,roughness:.483});
 const cement=mat('Board formed concrete',{map:scans.cement,normalMap:scans.cementN,normalScale:new T.Vector2(.64,.64),roughness:.9});
 const pane=mat('Tinted glass',{metalness:.56,roughness:.152,envMapIntensity:1.56});
 const lamp=new T.MeshBasicMaterial({vertexColors:true});lamp.name='Lamps';
 const damper=mat('Tyre rubber and fabrics',{roughness:.92});
 const poster=circuitArt();
 const branding=mat('Screen printed lettering',{map:poster.map,roughness:.622,side:T.DoubleSide});
 const ctemp=new T.Color(),dummy=new T.Object3D(),pt=vec(),norm=vec(),nm=new T.Matrix3(),delta=vec(),rot=new T.Quaternion();
 function site(name,x,y,z,ry=0,distance=350,tile=0) {
   const parent=new T.Group(),sets=new Map();
   parent.name=name;parent.position.set(x,y,z);parent.rotation.y=ry;whole.add(parent);
   const item={parent,distance,details:[]};sites.push(item);
   function place(geo,m,c,x,y,z,w,h,d,turn=0,rx=0,rz=0,uvRect=null,shade=1){
     if(!m?.isMaterial)throw new Error('Missing construction material at '+name);
     // Long rows along the reservoir exceed the width of the camera by
     // hundreds of metres. Give only those sites separate spatial batches.
     const key=tile?m.id+'/'+Math.floor(x/tile)+'/'+Math.floor(z/tile):m;
     if(!sets.has(key))sets.set(key,{material:m,p:[],n:[],t:[],c:[],i:[],spans:[]});
     const dst=sets.get(key),first=dst.p.length/3,attr=geo.attributes;
     // The second largest dimension measures the visible width of a rail,
     // or the short side of a panel. Textured signage always stays intact.
     const a=Math.abs(w),b=Math.abs(h),e=Math.abs(d);
     const width=Math.max(Math.min(a,b),Math.min(Math.max(a,b),e));
     dst.spans.push({start:dst.i.length,width:m===branding?Infinity:width});
     dummy.position.set(x,y,z);dummy.scale.set(w,h,d);
     if(turn?.isQuaternion)dummy.quaternion.copy(turn);else dummy.rotation.set(rx,turn,rz,'YXZ');
     dummy.updateMatrix();nm.getNormalMatrix(dummy.matrix);
     const tint=ctemp.set(c);
     for(let i=0;i<attr.position.count;i++){
       pt.fromBufferAttribute(attr.position,i);
       let ao=m===cement?2.71:m===lamp?1.9:1.;
       ao*=shade*(m===branding||m===lamp?1:.912+.146*pt.y);
       pt.applyMatrix4(dummy.matrix);norm.fromBufferAttribute(attr.normal,i).applyNormalMatrix(nm);
       dst.p.push(pt.x,pt.y,pt.z);dst.n.push(norm.x,norm.y,norm.z);
       dst.c.push(tint.r*ao,tint.g*ao,tint.b*ao);
       if(m.map){
         const u=attr.uv.getX(i),v=attr.uv.getY(i);
         if(uvRect)dst.t.push(uvRect[0]+u*uvRect[2],uvRect[1]+v*uvRect[3]);
         else{
           const nx=Math.abs(attr.normal.getX(i)),ny=Math.abs(attr.normal.getY(i));
           dst.t.push((u*(nx>.5?d:w)+x*.125+z*.34)/3.26,(v*(ny>.5?d:h)+y*.11)/3.26)
         }
       }
     }
     if(geo.index)for(let i of geo.index.array)dst.i.push(first+i);
     else for(let j=0;j<attr.position.count;j++)dst.i.push(first+j)
   }
   const box=(x,y,z,w,h,d,c,m=enamel,ry=0,rx=0,rz=0)=>place(unit,m,c,x,y,z,w,h,d,ry,rx,rz);
   const hoop=(x,y,z,w,h,c,m=metal,ax=0,hi=false)=>place(hi?drum:tube,m,c,x,y,z,w,h,w,0,ax===2?pi*.5:0,ax===1?pi*.5:0);
   const oval=(x,y,z,w,h,d,c,m=damper,ry=0,rx=0,rz=0)=>place(ball,m,c,x,y,z,w,h,d,ry,rx,rz);
   function beam(a,b,w,c=al,m=metal,square=false){
     delta.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]);
     const h=delta.length();if(h<.0002)return;
     rot.setFromUnitVectors(up,delta.multiplyScalar(1/h));
     place(square?unit:tube,m,c,(a[0]+b[0])*.5,(a[1]+b[1])*.5,(a[2]+b[2])*.5,w,h,w,rot);
   }
   function wire(a,b,w,c,sag=.33,n=8){
     let v=a;
     for(let i=1;i<=n;i++){
       const t=i/n,p=[mix(a[0],b[0],t),mix(a[1],b[1],t)-4*t*(1-t)*sag,mix(a[2],b[2],t)];
       beam(v,p,w,c,damper);v=p;
     }
   }
   function sign(label,x,y,z,w,h,ry=0,rx=0){
     place(plane,branding,0xffffff,x,y,z,w,h,1,ry,rx,0,poster.rects[label])
   }
   function flag(x,y,z,h,w,turn=.45){
     hoop(x,y+h*.5,z,.072,h,al);
     oval(x,y+h+.03,z,.13,.133,.13,ochre,metal);
     dummy.position.set(x,y+h-w*.343,z);dummy.rotation.set(0,turn,0);dummy.scale.set(w,w*.68,1);dummy.updateMatrix();
     parent.updateWorldMatrix(true,false);flags.push(new T.Matrix4().multiplyMatrices(parent.matrixWorld,dummy.matrix));
   }
   function finish(){
     for(const a of sets.values()){
       const {material}=a;
       const g=new T.BufferGeometry();
       for(const [attr,data,n] of [['position',a.p,3],['normal',a.n,3],['color',a.c,3],['uv',a.t,2]])
         if(data.length)g.setAttribute(attr,new T.Float32BufferAttribute(data,n));
       // One immutable index buffer per material. A lens can issue a
       // prefix without rebuilding meshes or re-uploading any vertices.
       const sizes=[Infinity,1.6,.8,.4,.2,.1,.05,.025,0],ends=[];
       if(a.spans.length>8&&a.i.length>960){
         const order=[];
         for(const size of sizes){
           for(let j=0;j<a.spans.length;j++){
             const part=a.spans[j];
             if(part.width<size||part.width<0)continue;
             const end=a.spans[j+1]?.start??a.i.length;
             for(let k=part.start;k<end;k++)order.push(a.i[k]);
             part.width=-1
           }
           ends.push(order.length)
         }
         g.setIndex(order)
       }else g.setIndex(a.i);
       g.computeBoundingSphere();
       const obj=new T.Mesh(g,material);obj.name=name+' / '+material.name;
       // Vertices are already in site space. A material batch has no
       // local transform and follows the site's live matrix, even on a
       // moving boat or truck. Avoid multiplying by identity each frame.
       obj.matrixAutoUpdate=obj.matrixWorldAutoUpdate=false;
       obj.matrixWorld=parent.matrixWorld;
       if(ends.length){
         g.computeBoundingBox();
         const eye=vec();
         obj.onBeforeRender=(renderer,scene,lens)=>{
           if(!state.started||options.inspect||!lens.isPerspectiveCamera)return;
           // Site transforms are rigid. Test the closest point of the local
           // box, including moving service vehicles and television zooms.
           const m=obj.matrixWorld.elements,p=lens.position;
           const dx=p.x-m[12],dy=p.y-m[13],dz=p.z-m[14];
           eye.set(m[0]*dx+m[1]*dy+m[2]*dz,m[4]*dx+m[5]*dy+m[6]*dz,m[8]*dx+m[9]*dy+m[10]*dz);
           const height=lens===camera?canvas.height:renderer.getRenderTarget()?.height||canvas.height;
           const cutoff=g.boundingBox.distanceToPoint(eye)*(lens===camera?1.22:1.95)/
             (height*Math.abs(lens.projectionMatrix.elements[5]));
           let j=ends.length-1;
           while(j>0&&sizes[j-1]<cutoff)j--;
           g.setDrawRange(0,ends[j])
         };
         obj.onAfterRender=()=>g.setDrawRange(0,Infinity)
       }
       obj.castShadow=material!==lamp&&material!==branding&&distance<640;obj.receiveShadow=material!==lamp;
       const {center,radius}=g.boundingSphere;
       // Never remove a whole skyline. Only small batches whose entire
       // bounding sphere is remote can be omitted from secondary lenses.
       if(radius<38)item.details.push({obj,bound:center.length()+radius,reach:Math.max(92,radius*19)});
       parent.add(obj);
     }
     sets.clear();return parent
   }
   function altitude(lx,lz){
     const p=parent.localToWorld(vec(lx,0,lz));return ground(p.x,p.z)-y
   }
   return {parent,box,hoop,oval,beam,wire,sign,flag,place,altitude,finish}
 }
 function track(name,s,d=0,ry=0,h=0,far=365,anchored=false){
   const p=sample(s),x=p.x+p.rx*d,z=p.z+p.rz*d;
   return site(name,x,(anchored?roadY(s,d):ground(x,z))+h,z,Math.atan2(-p.rz,p.rx)+ry,far)
 }
 function seal(){
   const b=new T.InstancedMesh(paddock.flagGeometry,paddock.flag,flags.length);
   flags.forEach((m,i)=>b.setMatrixAt(i,m));b.name='Bandeiras';whole.add(b);
   camera.layers.enable(7);
   return function draw(position,level,load){
     const driving=state.started&&!options.inspect&&!woodlandTrip;
     for(const {parent,distance,details} of sites){
       const far=distance>600?distance:distance*(.831+.095*level);
       const d2=parent.position.distanceToSquared(position);
       parent.visible=d2<far*far;
       if(!parent.visible)continue;
       const d=driving?Math.sqrt(d2):0;
       for(const item of details){
         const hidden=d>item.bound+item.reach*(load>=2?.81:1.2);
         item.obj.layers.set(hidden?7:0)
       }
     }
   }
 }
 return {site,track,seal,whole,sites,pi,tau,pick,range,R,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper,paddock}
}
// One local atlas for enamel advertising, sector boards, service vans and screens.
function circuitArt(){
 const rects={},r=rng(488);
 const map=tex(2048,2048,(g,w,h)=>{
  const designs=[
   ['aurora','AURORA','PNEUS  •  COMPETIÇÃO','#ffc548','#10242b','#ce3621'],
   ['vento','VENTO','COMBUSTÍVEIS   DO   BRASIL','#123c46','#f8f6e8','#fd7142'],
   ['serra','SERRA','MOTOR    OIL','#ae2821','#ffedcf','#fbb13f'],
   ['vale','VALE DOURADO','AUTÓDROMO    •    1997','#f6edda','#15383a','#ce3222'],
   ['summit','ALTO DA SERRA','SETOR   01     /     34 M','#1a3644','#f4e9d1','#80b89f'],
   ['tunnel','PEDRA BRANCA','ESTRADA   MUNICIPAL','#e7decd','#244637','#b53925'],
   ['lago','CURVA DO LAGO','SETOR   03     /     REPRESA','#123d3d','#f4f0d8','#62baa7'],
   ['pessoal','BOXES','ACESSO    RESTRITO','#303b42','#f1ebdf','#ffba4d'],
   ['resgate','RESGATE','UNIDADE   MÉDICA   •   192','#f2f0e3','#bb2019','#c62718'],
   ['track','DOURADO','TELEVISÃO    ESPORTIVA','#15429a','#fcf3df','#e4b84b'],
   ['bilhete','BILHETERIA','ARQUIBANCADA   •   GERAL','#287769','#fdedd3','#f8b24c'],
   ['cafe','CAFÉ DO VALE','TORRADO    NA    SERRA','#68382c','#fff2d0','#c6974c'],
   ['camper','EXPRESSO 97','SÃO  PAULO    /    INTERIOR','#e8dbc6','#205575','#c65d39'],
   ['visita','SERRA','ASSISTÊNCIA    TÉCNICA','#354662','#fcf2de','#eb672f'],
   ['radio','RÁDIO  97','FM    •    ESPORTE    AO    VIVO','#1c3f67','#f7ecdf','#f8ba42'],
   ['timing','','','#10171d','#78cfb2','#feb754']
  ];
  designs.forEach(([tag,title,small,bg,fg,accent],i)=>{
    let x=i%2*1024,y=(i>>1)*256;
    rects[tag]=[(x+5)/w,1-(y+251)/h,1014/w,246/h];
    g.save();g.translate(x,y);g.beginPath();g.rect(0,0,1024,256);g.clip();
    g.fillStyle=bg;g.fillRect(0,0,1024,256);
    if(tag==='timing'){
      g.font='bold 35px Menlo,monospace';
      ['POS    PIL   VOLTA      DIF  PNEU','01     44    1:04.631    –     M','02     17    1:04.957  +.326   M','03     23    1:05.266  +.635   H','04     61    1:05.301  +.670   S'].forEach((l,j)=>{
        g.fillStyle=j===0?accent:j%2?fg:'#d1d6cd';g.fillText(l,32,43+j*45)
      });
      g.strokeStyle='#10191d67';for(let k=0;k<256;k+=3)g.strokeRect(0,k,1024,1)
    }else{
      g.fillStyle=accent;
      if(tag==='resgate'){g.fillRect(80,44,58,168);g.fillRect(25,98,168,58)}
      else{
        g.save();g.transform(1,0,-.28,1,67,0);
        for(let j=0;j<3;j++)g.fillRect(17+j*39,1,25,254);
        g.restore();
      }
      g.fillRect(914,191,117,10);g.fillRect(912,208,117,6);
      g.fillStyle=fg;g.font='italic 1000 143px Arial Black,Arial,Helvetica,sans-serif';g.textAlign='left';
      g.save();g.translate(207,154);g.scale(735/g.measureText(title).width,1);
      g.fillText(title,0,0);g.lineWidth=3;g.strokeStyle=fg;g.strokeText(title,0,0);g.restore();
      g.font='bold 36px Arial, sans-serif';g.letterSpacing='7px';g.fillText(small,216,217,669);g.letterSpacing='0px';
      for(let j=0;j<5700;j++){g.fillStyle=r()<.5?'#7f592c22':'#fff9ce32';g.fillRect(r()*1024,r()*256,r()*2+.5,r()*3+.6)}
      for(const u of [13,1008])for(const v of [14,242]){
        g.fillStyle='#282d2a';g.beginPath();g.arc(u,v,4,0,6.3);g.fill();g.fillStyle='#efede3';g.fillRect(u-3,v-3,5,2)
      }
    }
    g.restore();
  });
 });
 map.anisotropy=8;map.name='Fictional Brazilian event signage';return {rects,map}
}
