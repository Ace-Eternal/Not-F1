function makePaddock(){
 const T=THREE, random=rng(7103), pick=a=>a[(random()*a.length)|0], pi=Math.PI, clock={value:0};
 const group=new T.Group(), crowd=new T.Group(), fine=new T.Group(), sections=[];
 group.name='Autódromo • Paddock e arquibancadas';
 group.add(crowd,fine); scene.add(group);
 const std=o=>new T.MeshStandardMaterial(o), color=c=>new T.Color(c);
 const chalk=0xe0d8c5, cream=0xfff2d6, alum=0xa7afab, slate=0x4b5655, shadow=0x232c2d, iron=0x343c3c, cherry=0x972c21, amber=0xf5ab37, petrol=0x133735;
 // Streaks beneath the drip edges of the cast-concrete panels.
 const patina=tex(512,512,(ct,w,h)=>{
   const r=rng(654);const grad=ct.createLinearGradient(0,0,0,h);
   grad.addColorStop(0,'#bbb9b4');grad.addColorStop(.067,'#f1f0ec');
   grad.addColorStop(.34,'#f9f9f5');grad.addColorStop(.86,'#eeedea');grad.addColorStop(1,'#c8c4bc');
   ct.fillStyle=grad;ct.fillRect(0,0,w,h);
   ct.fillStyle='rgba(57,47,39,.042)';
   for(let j=0;j<240;j++)ct.fillRect(r()*w,r()*10,r()*6,7+r()**3*103);
   for(let j=0;j<18900;j++){
     ct.fillStyle=r()>.5?'#483d3016':'#ffffff12';
     ct.fillRect(r()*w,r()*h,.36+r()*2,.6+r()*2.2);
   }
 });
 const steel=std({metalness:.56,roughness:.49}), plaster=std({roughness:.87,map:patina});
 const glass=std({metalness:.46,roughness:.18,envMapIntensity:1.35});
 const whiteLight=std({emissive:0xffe1a8,emissiveIntensity:1.65});
 const lens=tex(128,128,ct=>{
   const g=ct.createRadialGradient(60,58,2,64,64,64);
   g.addColorStop(0,'#ffffff');g.addColorStop(.79,'#e1e1e1');g.addColorStop(1,'#484848');
   ct.fillStyle=g;ct.fillRect(0,0,128,128);
   ct.lineWidth=1.8;ct.strokeStyle='rgba(18,19,20,.26)';
   for(let y=0;y<16;y++){ct.beginPath();ct.arc(64,64,4+y*4,0,2*pi);ct.stroke()}
   ct.fillStyle='rgba(255,255,255,.58)';ct.beginPath();ct.ellipse(39,95,23,8,.49,0,2*pi);ct.fill();
 });
 const litRed=std({map:lens,emissiveMap:lens,emissive:0xff1003,emissiveIntensity:2.4});
 const redLenses=Array.from({length:5},()=>litRed.clone());
 const litGreen=std({map:lens,emissiveMap:lens,emissive:0x04fd8c,emissiveIntensity:0});
 const cube=new T.BoxGeometry(1,1,1), pipe=new T.CylinderGeometry(.5,.5,1,8), disc=new T.CylinderGeometry(.5,.5,1,20),panel=new T.PlaneGeometry(1,1);
 const pools=new Map(), dummy=new T.Object3D(), pos=new T.Vector3(), up=new T.Vector3(0,1,0);
 function place(g,m,c,x,y,z,w,h,d,rx=0,ry=0,rz=0,cast=true,parent=group){
   const key=[g.id,m.id,+cast,parent.id].join('/');
   if(!pools.has(key)) pools.set(key,{g,m,cast,parent,items:[]});
   dummy.position.set(x,y,z); dummy.scale.set(w,h,d);
   if(rx?.isQuaternion) dummy.quaternion.copy(rx);
   else dummy.rotation.set(rx,ry,rz,'XYZ');
   dummy.updateMatrix();
   pools.get(key).items.push([dummy.matrix.clone(),color(c)]);
 }
 const box=(x,y,z,w,h,d,c,m=plaster,rz=0)=>place(cube,m,c,x,y,z,w,h,d,0,0,rz);
 const trim=(x,y,z,w,h,d,c,m=steel,rz=0)=>place(cube,m,c,x,y,z,w,h,d,0,0,rz,false,fine);
 const cylinder=(x,y,z,r,h,c,m=steel,rx=0,rz=0)=>place(disc,m,c,x,y,z,r*2,h,r*2,rx,0,rz,false,fine);
 const orient=new T.Quaternion();
 function beam(x,y,z,a,b,d,w=.065,c=alum){
    pos.set(a-x,b-y,d-z); const len=pos.length();
    orient.setFromUnitVectors(up,pos.normalize());
    place(pipe,steel,c,(x+a)/2,(y+b)/2,(z+d)/2,w,len,w,orient,0,0,false,fine);
 }
 const art=(w,h,draw)=>{
   const t=tex(w,h,draw);t.anisotropy=8;
   return std({map:t,roughness:.68,metalness:.08,side:T.DoubleSide});
 };
 function sign(x,y,z,w,h,ry,mat,c=0xffffff){
   place(panel,mat,c,x,y,z,w,h,1,0,ry,0,false);
 }
 const text=(ct,str,x,y,w,h,c,slant=-.13,weight=900)=>{
   ct.save();ct.font=weight+' 100px "Arial Black","Helvetica Neue",Arial,sans-serif';ct.textAlign='center';
   ct.fillStyle=c;ct.translate(x,y);
   ct.transform(1,0,slant,1,0,0);ct.scale(w/ct.measureText(str).width,h/72);ct.fillText(str,0,36);ct.restore();
 };
 const rect=(ct,x,y,w,h,c)=>{ct.fillStyle=c;ct.fillRect(x,y,w,h)};
 function checkers(ct,x,y,size,nx,ny){
   for(let i=0;i<nx;i++)for(let j=0;j<ny;j++)rect(ct,x+i*size,y+j*size,size+.3,size+.3,(i+j)%2?'#f7efdc':'#152326');
 }
 const hero=art(2048,256,(ct,w,h)=>{
   const grad=ct.createLinearGradient(0,0,0,h);
   grad.addColorStop(0,'#264944');grad.addColorStop(.68,'#112c2c');grad.addColorStop(1,'#0e2223');rect(ct,0,0,w,h,grad);
   ct.save();ct.transform(1,0,-.24,1,0,0);
   for(let i=0;i<w+80;i+=19)rect(ct,i,0,2,h,'#98ffe60a');
   checkers(ct,54,24,42,6,5); checkers(ct,1804,24,42,6,5);
   for(const x of [315,1741]){
     rect(ct,x,24,13,210,'#f6b23c');rect(ct,x+18,24,27,210,'#aa3229');
   }
   ct.restore();
   text(ct,'VALE DOURADO',1028,131,1315,145,'#071516');
   text(ct,'VALE DOURADO',1024,125,1315,145,'#fff6dd');
   rect(ct,0,246,w,6,'#d69b41');rect(ct,0,0,w,5,'#91a099');
   for(let i=0;i<43000;i++){
     const x=random()*w,y=random()*h;
     rect(ct,x,y,.3+random()*2,.8+random()*3,random()<.5?'#161d200d':'#fff4e30b');
   }
   for(let i=0;i<w;i+=128)for(const y of [13,238]){
     rect(ct,i+12,y,5,5,'#0b1719');rect(ct,i+12,y,4,3,'#888e82');
   }
 });
 // The lattice bridge carries a service walkway behind the enamel fascia.
 for(const k of [-1,1]){
   const x=k>0?7.5:-7.65;
   box(x,.924,0,.458,2.152,1.65,0xb0aca0);
   box(x,1.84,0,.483,.22,1.74,petrol);
   for(const a of [-1,1])for(const b of [-1,1])box(x+a*.176,4.13,b*.487,.112,4.6,.13,slate,steel);
   for(let i=0;i<6;i++){
     const y=2+i*.73;
     for(const s of [-1,1]){
       beam(x+.176*s,y,-.487,x-.176*s,y+.73,-.487,.075,alum);
       beam(x+.176*s,y,.487,x-.176*s,y+.73,.487,.075,alum);
       beam(x+.176*s,y,-.487*s,x+.176*s,y+.73,.487*s,.065,alum);
     }
     trim(x,y,0,.461,.08,1.101,slate);
   }
   for(const a of [-1,1])beam(x,3.9,a*.45,x-k*1.48,5.13,a*.45,.22,slate);
   for(let j=0;j<5;j++)trim(x,.71+j*.207,.837,.429,.092,.02,j%2?chalk:cherry);
 }
 box(0,5.97,0,15.58,1.97,1.17,0x142828,steel);
 sign(0,5.97,.6,15.55,1.946,0,hero);
 sign(0,5.97,-.6,15.55,1.946,pi,hero);
 for(const k of [-1,1]){
   for(const y of [4.95,6.98])box(0,y,k*.57,15.86,.115,.19,slate,steel);
   for(const y of [7.09,7.49,7.86])beam(-7.68,y,k*.48,7.68,y,k*.48,.045,slate);
   for(let x=-7.6;x<7.7;x+=1.52)beam(x,6.98,k*.48,x,7.86,k*.48,.045,slate);
   for(let i=0;i<15;i++){
     const x=i-7.5;
     beam(x,4.69,k*.48,x+1,4.98,k*.48,.047,alum);
     beam(x,4.98,k*.48,x+1,4.69,k*.48,.047,alum);
     beam(x,4.8,-.47,x,4.8,.47,.045,slate);
   }
   beam(-7.62,4.69,k*.48,7.62,4.69,k*.48,.085,slate);
 }
 for(let i=-3;i<=3;i++){
   const x=2.28*i;
   beam(x,7.07,.56,x,7.25,1.25,.055,slate);
   box(x,7.25,1.24,.54,.12,.31,iron,steel);
   trim(x,7.182,1.24,.44,.018,.23,cream,whiteLight);
 }
 // Slim starting signal hoods keep the lenses legible against the sky.
 box(0,4.33,.51,3.36,.74,.23,0x111516,steel);
 for(let i=-2;i<=2;i++){
   const x=i*.656;
   box(x,4.34,.696,.55,.815,.16,0x222525,steel);
   for(const s of [-1,1]){
     const y=4.34+s*.188;
     cylinder(x,y,.824,.18,.15,0x121414,steel,pi/2);
     cylinder(x,y,.91,.139,.03,s===1?0x9a1609:0x083728,s===1?redLenses[i+2]:litGreen,pi/2);
     trim(x,y+.16,.91,.29,.02,.21,0x0c1214);
   }
 }
 const sponsors=[
  ['SERRA','M O T O R   O I L','#8d291e','#fff3cc','#ffad2e'],
  ['AURORA','P N E U S','#e1ab43','#152528','#992a26'],
  ['VENTO','C O M B U S T Í V E I S','#183d48','#fffbdf','#e26131'],
  ['VALE DOURADO','A U T Ó D R O M O','#f6eed8','#143834','#b73526'],
  ['RÁDIO 97','F M   •   E S P O R T E','#374f6d','#f8f4e3','#fdc036']
 ];
 const brands=sponsors.map(([name,sub,bg,fg,stripe])=>art(1024,144,(ct,w,h)=>{
   rect(ct,0,0,w,h,bg);ct.save();ct.transform(1,0,-.35,1,0,0);
   for(let x=0;x<4;x++)rect(ct,45+x*30,0,21,144,stripe);
   for(let x=0;x<4;x++)rect(ct,904+x*30,0,21,144,stripe);
   ct.restore();text(ct,name,512,58,620,81,fg);text(ct,sub,512,119,332,19,fg);
 }));
 const flagMat=new T.MeshLambertMaterial({side:T.DoubleSide,map:tex(512,352,(ct,w,h)=>{
   rect(ct,0,0,w,h,'#087845');ct.fillStyle='#f3c545';ct.beginPath();ct.moveTo(33,176);ct.lineTo(256,27);ct.lineTo(479,176);ct.lineTo(256,325);ct.fill();
   ct.fillStyle='#1d376c';ct.beginPath();ct.arc(256,176,89,0,2*pi);ct.fill();ct.clip();
   ct.strokeStyle='#f3f0e6';ct.lineWidth=12;ct.beginPath();ct.arc(188,416,272,pi,2*pi);ct.stroke();
   for(let i=0;i<26;i++){rect(ct,181+random()*155,177+random()*65,4,4,'#f4f5ed')}
 })});
 flagMat.onBeforeCompile=s=>{
   s.uniforms.stadiumTime=clock;
   s.vertexShader='uniform float stadiumTime;\n'+s.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   float wave=stadiumTime*4.6-uv.x*8.5+instanceMatrix[3].z*1.28;
   transformed.z+=uv.x*(.22*sin(wave)+.07*sin(1.85*wave+uv.y*4.0));
   transformed.y+=uv.x*(.13*cos(.91*wave)-.1);
   `);
 };
 const flagPlane=new T.PlaneGeometry(1,1,16,5).translate(.5,0,0);
 function flag(x,y,z,h,width){
   beam(x,y,z,x,y+h,z,.06,alum);
   place(flagPlane,flagMat,0xffffff,x,y+h-.36*width,z,width,.68*width,1,0,.63,0,false);
 }
 // Covered tribunes. Offset aisles are wide enough for the stair flights.
 const seated=[], standing=[], cheering=[];
 for(let block=0;block<6;block++){
   const z=32-block*20.6;
   for(let i=0;i<10;i++){
     const x=-10.9-i*.954, y=1.53+i*.51;
     box(x,(y-.1)/2,z,.965,y+.2,20.54,i%2?0x867f71:0x8e887e);
     trim(x+.38,y+.07,z,.2,.1,20.48,0xbaa993);
     trim(x+.067,y+.41,z,.47,.12,18.7,block%2?0x683533:0x244144);
     trim(x-.185,y+.59,z,.075,.44,18.7,block%2?0x823b35:0x295057);
     trim(x+.255,y*.998+.211,z,.068,.41,18.61,slate);
     for(const s of [-1,1])trim(x+.64,y-.162,z+s*9.86,.35,.161,.75,0xb8ada0);
     for(let j=0;j<26;j++){
       if(random()>.93) continue;
       const r=random();
       (r<.16?cheering:r<.44?standing:seated).push([x+random()*.13,y+.05,z-9+j*.714+random()*.115]);
     }
   }
   box(-20.61,3.69,z,.24,7.66,20.58,0x6d7671);
   box(-15.22,10.04,z,12.95,.23,20.55,0xaaa699,steel,.135);
   box(-8.82,10.83,z,.15,.52,20.56,0xa53728,steel);
   box(-8.735,10.63,z,.035,.085,20.55,chalk,steel);
   for(let n=0;n<9;n++){
     const x=-9.14-n*1.535;
     trim(x,9.84+(x+15.22)*.136,z,.11,.17,20.55,iron);
   }
   for(let n=0;n<3;n++){
     const zz=z-10.3+n*6.866;
     box(-20.56,7.99,zz,.23,3.37,.28,slate,steel);
     box(-14.51,5.24,zz,.166,9.64,.201,slate,steel);
     trim(-15.22,9.41,zz,12.97,.12,.165,0x53605d,steel,.179);
     beam(-20.56,7.2,zz,-17.42,9.54,zz,.125,slate);
     beam(-14.5,7.5,zz,-10.82,10.45,zz,.125,slate);
     beam(-14.5,7.5,zz,-17.66,9.36,zz,.125,slate);
     for(let i=0;i<13;i++){
       const x=-21.57+i;
       beam(x,9.39+(x+15.22)*.18,zz,x+.5,9.894+(x+.5+15.22)*.136,zz,.067,slate);
       beam(x+.5,9.894+(x+.5+15.22)*.136,zz,x+.999,9.39+(x+.999+15.22)*.18,zz,.067,slate);
     }
     trim(-10,10.02,zz,.22,.21,2.35,shadow);
     trim(-10,9.908,zz,.162,.024,2.22,cream,whiteLight);
   }
   box(-9.92,.845,z,.92,2.288,20.57,0xa59d90);
   for(const s of [-1,1])sign(-9.44,1.243,z+s*5.13,10.18,1.44,pi/2,brands[(block*2+(s===1?1:0))%brands.length]);
   for(let i=0;i<=10;i++)beam(-9.57,1.978,z-10.18+i*2.04,-9.57,2.76,z-10.18+i*2.04,.055);
   for(let y=2;y<2.8;y+=.245)beam(-9.57,y,z-10.25,-9.57,y,z+10.25,.039);
   if(block%2===0)flag(-9.89,10.86,z-7.3,3.7,2.6);
   if(block>0)flag(-9.53,1.99,z-8.57,block===1?2.86:4.82,1.96);
 }
 // Marshals and crew watching from the gallery and the open doors.
 for(let b=0;b<20;b++){
   const z=43-6.23*(b+.5);
   if(b%5===2||b%5===3)standing.push(inGarage(-z)?[15.8,4.316,z+2.22]:[15.75,.012,z+1.53]);
   if(b%4!==0){
     const count=1+Math.floor(random()*4);
     for(let j=0;j<count;j++)(random()<.22?cheering:standing).push([14.97+random()*.34,4.316,z+.845*j-1.85]);
   }
 }
 // Hand-built low-cost articulated crowd meshes. Vertex masks identify cotton,
 // skin and trousers while instanced data carries each spectator's palette.
 // Neutral shading on curved surfaces, multiplied by each spectator's own
 // skin and shirt colours. The middle of the upper row maps to the nose.
 const spectatorPrint=tex(1536,1024,(g,w,h)=>{
   g.fillStyle='#fff';g.fillRect(0,0,w,h);
   const R=rng(204312);
   for(let i=0;i<3;i++){
     g.save();g.translate(i*512,0);
     function shade(x,y,rx,ry,paint,ang=0){
       g.save();g.translate(x,y);g.rotate(ang);g.scale(rx,ry);
       const brush=g.createRadialGradient(0,0,.03,0,0,1);
       brush.addColorStop(0,paint);brush.addColorStop(.36,paint);brush.addColorStop(1,'#fff0');
       g.fillStyle=brush;g.fillRect(-1,-1,2,2);g.restore()
     }
     shade(256,437,78,38,'#68352864');
     shade(256,352,15,11,'#190d08b4');
     if(i!==1)shade(256,152,127,75,'#55301f70');
     if(i===0){
       shade(256,410,97,65,'#41353453');
       for(let j=0;j<1150;j++){
         g.fillStyle='#412b1851';g.fillRect(195+R()*122,370+R()*91,1,1)
       }
     }
     for(const s of [-1,1]){
       const x=256+s*31,smile=i===2;
       shade(x,248,34,34,'#84604b91');
       shade(x,262,24,16,'#4b2b2293');
       shade(x,285,31,14,'#b4887368');
       shade(x+s*12,323,31,53,'#e5958542');
       shade(256+s*14,303,11,44,'#79503969');
       shade(256+s*8,346,5,7,'#4f211cbe');
       g.fillStyle='#e6e0d5';g.beginPath();g.ellipse(x,261,12,5.5,.04*s,0,2*pi);g.fill();
       g.fillStyle='#32231b';g.beginPath();g.ellipse(x,261,5.6,6,0,0,2*pi);g.fill();
       g.fillStyle='#fff';g.fillRect(x-2,258,2.5,2.5);
       g.lineWidth=3;g.lineCap='round';g.strokeStyle='#572c1f';
       g.beginPath();g.moveTo(x-12,262);g.quadraticCurveTo(x,249,x+12,262);g.stroke();
       g.lineWidth=7;g.strokeStyle='#433126';
       g.beginPath();g.moveTo(x-s*17,236);g.quadraticCurveTo(x,221,x+s*19,232);g.stroke();
       g.lineWidth=smile?7:4;g.strokeStyle='#711f19bf';
       g.beginPath();g.moveTo(256,392);g.lineTo(256+s*9,389);g.lineTo(256+s*21,smile?377:390);g.stroke();
     }
     shade(256,400,24,8,'#cf715caf');
     // Seams, folds and a local race-day print on each jersey.
     for(const s of [-1,1]){
       shade(256+s*79,653,48,74,'#483c3355',.46*s);
       for(let j=0;j<5;j++)shade(256+s*(64+12*R()),764+R()*178,74,10,'#24180a2d',s*(R()-.4));
       g.strokeStyle='#27191468';g.lineWidth=3;
       g.beginPath();g.moveTo(256+s*40,519);g.lineTo(256+s*94,612);g.lineTo(256+s*135,821);g.stroke()
     }
     g.fillStyle='#150f0da8';g.textAlign='center';
     if(i===0){
       g.font='italic 1000 22px Arial';g.fillText('SERRA',256,706,123);
       g.fillRect(196,712,118,3);g.fillRect(193,719,118,1)
     }else if(i===1){
       g.font='bold 57px Arial';g.fillText('97',256,735,89)
     }else{
       g.font='italic 900 21px Arial';g.fillText('VALE',256,683);
       g.font='italic 1000 18px Arial';g.fillText('DOURADO',256,702);
     }
     g.restore()
   }
 });
 spectatorPrint.anisotropy=4;
 const focus={value:new T.Vector3()},spectatorShapes=[];
 function person(pose,low,variant=0){
   // All stands use the same three near shapes and one distant shape
   // for each pose. Only the per-instance attributes belong to a stand.
   const key=pose*4+(low?3:variant);
   const base=spectatorShapes[key]??=buildPerson(pose,low,variant);
   const g=new T.BufferGeometry();
   g.attributes={...base.attributes};g.setIndex(base.index);
   g.boundingSphere=base.boundingSphere;
   return g
 }
 function buildPerson(pose,low,variant){
   const p=[], tris=[], masks=[], mov=[],tiles=[];
   const V=(x,y,z)=>new T.Vector3(x,y,z);
   function limb(a,b,r,s,mask,arm=0,sy=1,n=5){
     const i=p.length/3, start=V(...a), end=V(...b);
     const tangent=end.clone().sub(start).normalize(),u=V(0,0,1);
     if(Math.abs(tangent.z)>.94)u.set(1,0,0);
     u.cross(tangent).normalize();const v=tangent.clone().cross(u);
     for(let k=0;k<2;k++)for(let j=0;j<n;j++){
       const theta=2*pi*j/n, radius=k?s:r;
       const q=(k?end:start).clone().addScaledVector(u,Math.cos(theta)*radius).addScaledVector(v,Math.sin(theta)*radius*sy);
       p.push(q.x,q.y,q.z); masks.push(...mask);mov.push(arm);tiles.push(.013,.985);
       if(k===0){
         const a=i+j,b=i+(j+1)%n;
         tris.push(a,b,b+n,a,b+n,a+n);
       }
     }
     for(let j=1;j<n-1;j++)tris.push(i,i+j+1,i+j,i+n,i+n+j,i+n+j+1);
   }
   const h=pose===0?.51:.91, cotton=[1,0,0], skin=[0,1,0], pants=[0,0,1], hair=[0,0,.15];
   if(low){
     limb([0,.23,0],[0,h,0],.129,.168,pants,0,1.23,3);
     limb([0,h-.03,0],[.051,h+.55,0],.183,.175,cotton,0,1.46,4);
     limb([.071,h+.54,0],[.066,h+.83,0],.114,.128,skin,0,1,4);
     limb([.04,h+.769,0],[.047,h+.888,0],.14,.114,pose===1?hair:[.73,.05,.03],0,1,4);
     if(pose===2)for(const s of [-1,1])limb([.06,h+.43,s*.196],[.118,h+1.04,s*.347],.081,.046,skin,s,1,3);
   }else{
   // The head, chest and hems use varying elliptical sections. Vertex
   // masks keep one instanced material for shirt, skin, hair and denim.
   const short=variant===0,long=variant===1,cap=variant!==1;
   const dark=[.004,.006,.077],hairDye=long?[.042,.103,.067]:[.01,.041,.129];
   const rib=short?[.38,.037,.088]:[.078,.026,.667],stripe=long?[.38,.083,.152]:[.707,.277,.038];
   const headJoint=2,bodyWidth=long?.908:short?1.:1.057;
   function profile(rings,n=8,arm=0,print=0){
     const start=p.length/3,step=n+(print?1:0);
     for(let k=0;k<rings.length;k++){
       const [x,y,width,depth,tag]=rings[k],base=start+k*step;
       for(let j=0;j<step;j++){
         const a=(j/n*2-1)*pi;
         let contour=x+depth*Math.cos(a);
         if(print){
           const row=print===1?(.852-y)/.278:1+(.558-y)/.629;
           tiles.push((variant+.025+.95*j/n)/3,1-.5*row);
           if(print===1){
             const relief=(f,w,h,l)=>Math.exp(-Math.pow((Math.abs(a)-f)/w,2)-Math.pow((y-h)/l,2));
             contour+=.017*relief(0,.195,.674,.026)+.007*relief(0,.18,.702,.038)
                 -.007*relief(.392,.22,.711,.013)+.004*relief(.644,.24,.678,.021)
           }
         }else tiles.push(.013,.985);
         p.push(contour,h+y,-width*Math.sin(a));masks.push(...tag);mov.push(arm);
         if(k>0&&j<n){
           const a=base+j,b=base+(j+1)%step;
           tris.push(a-step,b-step,b,a-step,b,a)
         }
       }
     }
     const last=start+(rings.length-1)*step;
     for(let j=1;j<n-1;j++)tris.push(start,start+j+1,start+j,last,last+j,last+j+1);
   }
   profile([[.0,-.061,.185,.134,rib],[.008,.01,.19,.151,cotton],[.018,.145,.168,.132,[.724,0,0]],
       [.037,.29,.186,.147,cotton],[.044,.429,.225,.148,cotton],
       [.043,.49,.218,.118,stripe],[.043,.542,.115,.094,cotton],[.043,.551,.09,.083,rib]]
      .map(([x,y,w,d,c])=>[x,y,w*bodyWidth,d,c]),11,0,2);
   limb([.043,h+.524,0],[.061,h+.636,0],.067,.064,[0,.647,0],0,.95,6);
   const brow=[0,.841,.016];
   profile([[.104,.585,.044,.048,brow],[.085,.609,.069,.082,skin],[.077,.637,.081,.096,skin],
       [.075,.665,.087,.107,skin],[.072,.686,.091,.108,skin],[.069,.711,.092,.105,brow],
       [.067,.738,.091,.11,brow],[.064,.784,.089,.099,skin],[.053,.827,.059,.064,hairDye]],16,headJoint,1);
   profile([[.018,.653,.079,.069,hairDye],[.025,.728,.098,.093,hairDye],
       [.047,.783,.101,.113,hairDye],[.063,.841,.083,.087,hairDye],[.043,.862,.037,.051,hairDye]],8,headJoint);
   if(cap){
     const tone=short?cotton:[.027,.024,.41];
     profile([[.059,.752,.104,.118,rib],[.058,.779,.106,.125,tone],
         [.052,.84,.095,.105,tone],[.045,.879,.043,.049,tone]],8,headJoint);
     limb([.127,h+.765,0],[.236,h+.748,0],.008,.0046,tone,headJoint,10,6)
   }else{
     limb([-.018,h+.731,0],[-.067,h+.517,0],.087,.082,hairDye,headJoint,1.24,6);
     limb([-.065,h+.538,0],[-.038,h+.427,0],.073,.042,hairDye,headJoint,1.49,5)
   }
   for(const s of [-1,1]){
     const ear=[.067,h+.677,s*.091];
     limb(ear,[ear[0],ear[1]+.043,ear[2]],.015,.02,[0,.733,0],headJoint,.721,4);
     if(variant===2){
       limb([.179,h+.711,s*.002],[.149,h+.708,s*.073],.019,.016,dark,headJoint,.514,8);
       limb([.145,h+.713,s*.071],[.071,h+.713,s*.095],.0047,.004,dark,headJoint,1,4)
     }
     const knee=pose===0?[.357,.457,s*.124]:[.055+(s*.045),.484,s*.109];
     const heel=pose===0?[.348,.088,s*.126]:[.011+s*.091,.087,s*.143];
     limb([0,h,s*.093],knee,.101,.08,pants,0,.947,5);
     limb(knee,heel,.075,.049,[0,0,.79],0,.964,5);
     limb([heel[0]-.062,.073,heel[2]],[heel[0]+.158,.049,heel[2]],.061,.049,[.014,.024,.248],0,.913,5);
     let elbow,hand;
     if(pose===0){
       elbow=[.115,h+.157,s*.244];
       hand=long&&s>0?[.24,h+.361,.114]:[.375,h+.047,s*.122]
     }else if(pose===1){
       elbow=[.128,h+.165,s*.237];
       hand=short?[.31,h+.375,s*.054]:[.27,h+.219,-s*.082]
     }else{
       elbow=[.155,h+.693,s*.312];hand=[.183,h+(long&&s<0?.829:.983),s*(short?.292:.352)]
     }
     const shoulder=[.044,h+.44,s*.181*bodyWidth],slv=elbow.map((v,i)=>v*.604+shoulder[i]*.396);
     const a=pose===2?s:0,wrist=hand.map((v,i)=>v*.823+elbow[i]*.177);
     limb(shoulder,slv,.087,.072,cotton,a,1,5);
     limb(slv,elbow,.052,.05,skin,a,1,5);
     limb(slv,slv.map((v,i)=>v*.851+elbow[i]*.149),.072,.069,rib,a,1,5);
     limb(elbow,wrist,.053,.031,skin,a,1,5);
     limb(wrist,hand,.034,.039,skin,a,.806,5);
     const tip=hand.map((v,i)=>v*1.14-wrist[i]*.14);
     limb(hand,tip,.041,.033,skin,a,.776,5);
   }
   }
   const geom=new T.BufferGeometry();
   geom.setAttribute('position',new T.Float32BufferAttribute(p,3));
   geom.setAttribute('color',new T.Float32BufferAttribute(masks,3));
   geom.setAttribute('uv',new T.Float32BufferAttribute(tiles,2));
   geom.setAttribute('wave',new T.Float32BufferAttribute(mov,1));
   geom.setIndex(tris);geom.computeVertexNormals();geom.computeBoundingSphere();
   return geom;
 }
 function people(points,pose,center,terrace){
   if(!points.length)return;
   const batches=[[],[],[]];
   for(const point of points){
     const i=Math.floor(hash2(Math.round(point[2]*530),Math.round(point[0]*388))*3);
     batches[i].push(point)
   }
   batches.forEach((rows,v)=>{if(rows.length)pool(rows,pose,center,terrace,v)})
 }
 function pool(points,pose,center,terrace,variant){
   const geom=person(pose,false,variant),far=person(pose,true);
   const shirts=[], faces=[], legs=[];
   const skinPalette=[0xe2a36f,0x8c4c34,0xbb7646,0xe2c194,0xb47b4f,0xe3aa7a,0xf1cb9b];
   const shirtPalette=[0xeee1cd,0xd6dada,0x37649c,0xc94429,0xa83520,0x1c2a39,0xf1c749,0x286448,0x41775e,0x46a1ad,0x303849,0xf4efe3,0x978255,0x89423b];
   const m=new T.MeshLambertMaterial({vertexColors:true,map:spectatorPrint});
   m.onBeforeCompile=s=>{
     s.uniforms.stadiumTime=clock;
     s.uniforms.followCar=focus;
     s.uniforms.hipHeight={value:pose===0?.51:.91};
     s.vertexShader='uniform vec3 followCar; uniform float hipHeight;uniform float stadiumTime; attribute vec3 jersey;attribute vec3 faceTone;attribute vec3 denim;attribute float wave;\n'+s.vertexShader
       .replace('#include <color_vertex>',`#include <color_vertex>
         vColor.rgb=(jersey*color.r+faceTone*color.g+denim*color.b)*(.48+.52*smoothstep(0.,1.28,position.y));
       `)
       .replace('#include <begin_vertex>',`#include <begin_vertex>
         float t0=instanceMatrix[3].z*3.43+instanceMatrix[3].x*11.63;
         float swing=sin(stadiumTime*(2.16+fract(t0))+t0);
         float lift=max(0.,position.y-hipHeight);
         if(wave>1.5){
           vec3 away=followCar-(modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.)).xyz;
           vec3 axis=(modelMatrix*instanceMatrix*vec4(0.,0.,1.,0.)).xyz;
           float gaze=clamp(dot(away,axis)/max(length(away),1.),-1.,1.);
           float beta=gaze*(.56+.15*fract(t0*9.7))*(1.-smoothstep(31.,99.,length(away)))+.092*swing;
           float sn=sin(beta),cs=cos(beta);
           transformed.xz=mat2(cs,sn,-sn,cs)*(position.xz-vec2(.052,0.))+vec2(.052,0.);
         }else if(abs(wave)>.5){
           float arc=wave*(.185+.213*sin(t0+stadiumTime*6.48));
           vec2 pivot=vec2(hipHeight+.439,wave*.179);
           float sn=sin(arc),cs=cos(arc);
           transformed.yz=mat2(cs,sn,-sn,cs)*(position.yz-pivot)+pivot;
         }
         transformed.z+=swing*.057*lift;
         transformed.x+=sin(stadiumTime*1.593+t0*2.2)*.041*lift;
         transformed.y+=.048*swing*step(.62,fract(t0))*lift;
       `);
   };
   const mesh=new T.InstancedMesh(geom,m,points.length);
   points.forEach(([x,y,z],i)=>{
     const height=.88+random()*.18,w=.79+random()*.42;
     dummy.position.set(x,y,z);dummy.rotation.set(0,(terrace?-pi/2:(x>0?pi:0)+Math.atan2(z,20)*.36)+(random()-.5)*.94,(random()-.5)*.082);
     dummy.scale.set(w,height,w);dummy.updateMatrix();mesh.setMatrixAt(i,dummy.matrix);
     shirts.push(...color(pick(!terrace&&x>0?[0xdd5827,0xefeadd,0xb7beb2,0x243e52]:shirtPalette)).multiplyScalar(.75+random()*.28).toArray());
     faces.push(...color(pick(skinPalette)).toArray());
     legs.push(...color(pick([0x445363,0x57544a,0x3a383a,0x334352,0x7a6544])).toArray());
   });
   for(const [k,data] of [['jersey',shirts],['faceTone',faces],['denim',legs]]){
     const attr=new T.InstancedBufferAttribute(new Float32Array(data),3);geom.setAttribute(k,attr);far.setAttribute(k,attr);
   }
   mesh.name=['Spectators / seated','Spectators / standing','Spectators / cheering'][pose];
   mesh.receiveShadow=true;mesh.computeBoundingSphere();
   if(terrace){
     terrace.add(mesh);const origin=terrace.localToWorld(new T.Vector3());
     visitors.push({mesh,geom,far,origin});
   }else{crowd.add(mesh);sections.push({mesh,geom,far,center})}
 }
 for(let i=0;i<3;i++){
   const center=21.7-41.2*i;
   [seated,standing,cheering].forEach((points,pose)=>people(points.filter(p=>Math.abs(p[2]-center)<20.61),pose,center));
 }
 // Box garages, rolling doors and race-control block.
 const shutters=art(512,512,(ct,w,h)=>{
   for(let y=0;y<h;y+=16){
     const v=130+random()*17;
     const grad=ct.createLinearGradient(0,y,0,y+16);
     grad.addColorStop(0,'#646663');grad.addColorStop(.24,'#cbc9be');
     grad.addColorStop(.5,'rgb('+v+','+v+','+(v-7)+')');grad.addColorStop(.88,'#98978c');grad.addColorStop(1,'#434748');
     rect(ct,0,y,w,16,grad);
   }
   const dirt=ct.createLinearGradient(0,0,w,0);dirt.addColorStop(0,'#141b1abb');dirt.addColorStop(.07,'#141b1a11');dirt.addColorStop(.87,'#141b1a00');dirt.addColorStop(1,'#141b1aaa');
   rect(ct,0,0,w,h,dirt);
   for(let i=0;i<520;i++)rect(ct,random()*w,random()*h,random()*3,.1+random()*28,'#242b2c0d');
   rect(ct,0,h-15,w,15,'#243237');
 });
 const numbers=art(512,1536,(ct,w,h)=>{
   for(let i=0;i<24;i++){
     const x=i%4*128,y=Math.floor(i/4)*256;
     rect(ct,x,y,128,256,'#152e2c');rect(ct,x,y+210,128,32,'#de9e38');
     text(ct,('0'+(i+1)).slice(-2),x+64,y+114,100,95,'#fff4d8');
   }
 });
 const numGeo=new T.BufferGeometry(),numPos=[],numUV=[],numIdx=[];
 const garageStart=43,garageWidth=6.23;
 function placard(z,i){
   const beamSign=inGarage(-z);
   const x=beamSign?15.638:15.531,y=beamSign?.226:.528,a=beamSign?3.074:2.567,b=beamSign?.226:.46;
   numPos.push(x,a-y,z-b,x,a-y,z+b,x,a+y,z+b,x,a+y,z-b);
   const number=beamSign?11:i;
   const u=number%4/4+.002,v=1-Math.floor(number/4)/6-.002;
   numUV.push(u,v-.163,u+.246,v-.163,u+.246,v,u,v);
   numIdx.push(i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3);
 }
 const panes=[0x4d6970,0x465c61,0x465c64,0x526a76,0x374b54,0x33484b];
 for(let i=0;i<24;i++){
   const z=garageStart-garageWidth*(i+.5),g=garageWidth;
   const walls=pick([0xc1bbaa,0xbbb3a0,0xc6c0b0]);
   const service=inGarage(-z);
   if(!service)box(21.01,1.67,z,9.55,3.68,g-.012,0x282b29);
   if(!service||i===9){
     box(16.02,1.682,z+g*.5,.954,3.762,1.062,walls);
     box(16.01,.254,z+g*.5,.996,.56,1.097,0x62645e);
   }
   placard(z+g*.5,i);
   const open=i%5===2||i%5===3||i%5===0;
   const drop=open?.72+random()*1.09:3.21;
   if(!service)sign(15.975,3.26-.5*drop,z,5.15,drop,-pi/2,shutters);
   if(open&&!service){
     trim(16.128,.411,z+.27,.148,.78,1.44,pick([cherry,0x406887]));
     for(let n=0;n<4;n++)trim(16.046,.24+.13*n,z+.27,.038,.02,1.34,iron);
     for(let n=0;n<4;n++)cylinder(15.972,.124+n*.239,z-1.58,.336,.228,0x242726,plaster);
     cylinder(15.797,.423,z+2.32,.146,.77,cherry);cylinder(15.797,.826,z+2.32,.072,.146,iron);
     trim(16,2.129,z,.23,.058,3.07,cream,whiteLight);
   }else if(open)random();
   box(20.54,3.741,z,10.78,.84,g-.013,walls);
   box(20.09,4.207,z,11.65,.215,g-.01,0xded6c1);
   box(15.12,3.705,z,.1,.64,g-.01,i%4<2?cherry:petrol,steel);
   trim(15.02,3.975,z,.073,.066,g-.02,cream);
   for(let j=0;j<6;j++)beam(14.614,4.218,z-3.1+j*g/6,14.614,5.36,z-3.1+j*g/6,.052,alum);
   for(let j=0;j<4;j++)beam(14.614,4.49+j*.285,z-3.116,14.614,4.49+j*.285,z+3.116,.045,alum);
   box(21.839,5.81,z,8.21,2.99,g-.013,iron);
   box(17.36,4.754,z,.75,.88,g-.022,0xe0d9c9);
   for(let n=0;n<4;n++){
     const zz=z-2.336+n*g/4;
     box(17.318,6.17,zz,.777,1.966,g/4-.045,pick(panes),glass,-.087);
     trim(16.917,6.17,zz+g/8-.02,.114,2.062,.063,slate,steel,-.087);
     trim(16.883,5.681,zz,.073,.044,g/4-.059,alum);
   }
   box(20.424,7.416,z,11.21,.458,g-.023,walls);
   box(14.78,7.399,z,.208,.571,g-.038,cherry,steel);
   trim(14.672,7.233,z,.063,.058,g-.047,0xe2bf7c);
   box(20.65,7.739,z,11.04,.15,g-.012,0x9c9c94,steel);
   beam(16.938,5.017,z+g*.45,14.881,7.188,z+g*.45,.124,slate);
   if(i%2===0){
      box(15.241,8.63,z-g/2,.24,1.58,12.31,shadow,steel);
      sign(15.101,8.63,z-g/2,12.21,1.5,-pi/2,brands[(i/2+1)%brands.length]);
      for(const dz of [-5,5])beam(15.38,9.262,z-g/2+dz,16.41,7.731,z-g/2+dz,.075,slate);
   }
   if(i%4===0)flag(15.711,7.724,z+2.812,4.68,2.452);
 }
 numGeo.setAttribute('position',new T.Float32BufferAttribute(numPos,3));numGeo.setAttribute('uv',new T.Float32BufferAttribute(numUV,2));
 numGeo.setIndex(numIdx);numGeo.computeVertexNormals();fine.add(new T.Mesh(numGeo,numbers));
 box(16.02,1.676,garageStart-24*garageWidth,.954,3.748,1.065,chalk);
 // Octagonal glazed race-control cabins, radio mast and timing antenna.
 const tx=20.364,tz=-34.8;
 box(tx,11.831,tz,6.81,8.42,6.83,0xd4cfbe);
 for(let i=0;i<2;i++){
   const h=9.514+i*3.364;
   place(new T.CylinderGeometry(6.64,6.36,.49,8),plaster,chalk,tx,h,tz,1,1,1,0,pi/8,0);
   place(new T.CylinderGeometry(6.262,5.533,2.926,8),glass,0x425b60,tx,h+1.57,tz,1,1,1,0,pi/8,0);
   place(new T.CylinderGeometry(6.679,6.359,.478,8),plaster,chalk,tx,h+3.221,tz,1,1,1,0,pi/8,0);
   for(let j=0;j<8;j++){
     const sn=Math.sin(pi*j/4),cs=Math.cos(pi*j/4);
     for(const r of [-.382,0,.382]){
       beam(tx+sn*5.14+cs*r*5.53,h+.201,tz+cs*5.14-sn*r*5.53,tx+sn*5.841+cs*r*6.26,h+3.092,tz+cs*5.841-sn*r*6.26,.136,alum);
     }
     const a=pi/8+j*pi/4,b=pi/8+(j+1)*pi/4;
     beam(tx+Math.sin(a)*5.985,h+1.728,tz+Math.cos(a)*5.985,tx+Math.sin(b)*5.985,h+1.728,tz+Math.cos(b)*5.985,.081,alum);
   }
 }
 cylinder(tx,16.35,tz,5.68,.52,cherry);
 for(const a of [-1,1])for(const b of [-1,1]){
   beam(tx+a*.877,16.54,tz+b*.877,tx+a*.317,26.28,tz+b*.317,.105,cherry);
   for(let j=0;j<7;j++){
     const y=16.54+j*1.4,r=.877-j*.08,s=r-.08;
     beam(tx+a*r,y,tz+b*r,tx-a*s,y+1.4,tz+b*s,.072,j%2?cherry:chalk);
     beam(tx+a*r,y,tz+b*r,tx+a*s,y+1.4,tz-b*s,.072,j%2?cherry:chalk);
   }
 }
 beam(tx,24,tz,tx,29,tz,.112,chalk);
 cylinder(tx,29.144,tz,.114,.258,0xf13313);
 for(let j=0;j<3;j++){
   const x=tx-2.4,z=tz-.4+1.65*j;
   beam(x,16.21,z,x,18.27,z,.064,iron);
   cylinder(x,18.23,z,.734,.18,chalk,plaster,0,.73);
 }
 // Floodlights above both sides of the main straight.
 for(const side of [-1,1])for(let j=0;j<4;j++){
   const x=side===1?25.62:-20.16,z=23-j*40.55,h=16.2+random()*1.5;
   cylinder(x,h*.5,z,.167,h,alum);box(x,h,z,.24,1.864,3.961,iron,steel);
   for(let n=0;n<4;n++)for(let k=0;k<2;k++){
     const zz=z+(n-1.5)*.956,yy=h+(k-.5)*.888;
     trim(x-.37*side,yy,zz,.42,.776,.843,slate,steel,.29*side);
     trim(x-.605*side,yy-.066,zz,.063,.635,.715,0xe2e0cf,plaster,.29*side);
   }
   beam(x,h-2.63,z,x,h-.81,z-1.86,.096,slate);
   beam(x,h-2.63,z,x,h-.81,z+1.86,.096,slate);
 }
 const workshop=makeWorkshop({group,fine,box,trim,cylinder,beam,art,sign,place,steel,plaster,whiteLight,glass,shutters});
 for(const {g,m,cast,parent,items} of pools.values()){
   const mesh=new T.InstancedMesh(g,m,items.length);
   items.forEach(([matrix,c],i)=>{mesh.setMatrixAt(i,matrix);mesh.setColorAt(i,c)});
   mesh.castShadow=cast;mesh.receiveShadow=true;mesh.computeBoundingSphere();
   parent.add(mesh);
 }
 pools.clear();
 const visitors=[],nearCrowd=[];
 let go=null;
 function animate(time,started,camera){
   nearCrowd.length=0;
   if(camera){
     const {x,z}=camera.position, distance=Math.hypot(x,Math.max(0,Math.abs(z+32)-80));
     // Rear-view mirrors, the lake and the wet road never resolve individual
     // faces. Keep all instances, colours and gestures in those passes.
     const separate=started&&!options.inspect&&camera.isPerspectiveCamera;
     function crowdDetail(s,close){
       if(close&&separate)nearCrowd.push(s);
       s.mesh.geometry=close&&!separate?s.geom:s.far
     }
     for(const s of visitors){
       const d2=s.origin.distanceToSquared(camera.position);
       s.mesh.visible=d2<310*310;
       crowdDetail(s,d2<53*53);
     }
     group.visible=distance<625;fine.visible=distance<275;crowd.visible=distance<182;
     if(crowd.visible)for(const s of sections){
       const d2=(x+15)*(x+15)+(s.center-z)*(s.center-z);
       s.mesh.visible=d2<40000;
       crowdDetail(s,d2<1340);
     }
   }
   focus.value.set(state.x,state.y+.62,state.z);
   clock.value=time;
   workshop(state,time,camera);
   if(started && go===null)go=time;
   if(!started)go=null;
   const count=grandPrix?grandPrix.lights:started?0:5;
   redLenses.forEach((lens,i)=>{
     lens.emissiveIntensity=i<count?(grandPrix?4:2.2):0;
     lens.color.setScalar(i<count||!grandPrix?1:.09)
   });
   litGreen.emissiveIntensity=grandPrix?(grandPrix.phase==='formation'&&grandPrix.age<4?2.7:0):started&&time-go<6?2.7:0;
 }
 animate.primary=()=>{for(const s of nearCrowd)s.mesh.geometry=s.geom};
 animate.layout=()=>[...sections,...visitors];
 animate.terrace=(parent,a)=>a.forEach((points,pose)=>people(points,pose,0,parent));
 animate.flag=flagMat;animate.flagGeometry=flagPlane;animate.group=group;
 return animate;
}
