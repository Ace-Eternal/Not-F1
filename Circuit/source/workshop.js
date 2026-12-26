// The open workshop occupies the ground floor of bays 10–15. All supports,
// ducts, rails, light fittings and signal heads clear the playable corridor.
function makeWorkshop(k){
 const {group,fine,box,trim,cylinder,beam,art,sign,place,steel,plaster,whiteLight,glass,shutters}=k;
 const T=THREE,pi=Math.PI,rad=pi/2,R=rng(2382);
 const pale=0xe8e8dc,white=0xfaf6ee,alloy=0x94a09f,grey=0x59656b,ink=0x141a22,navy=0x122537;
 const red=0xc23224,amber=0xf1aa22,green=0x005b54,coal=0x222427;
 const x0=PIT.stall,sz=-PIT.stop;
 const wall=new T.MeshStandardMaterial({map:scans.cement,normalMap:scans.cementN,normalScale:new T.Vector2(.28,.28),roughness:.87});
 const led=new T.MeshStandardMaterial({emissive:0xe5f8ff,emissiveIntensity:2.45,roughness:.42});
 const exitGreen=new T.MeshStandardMaterial({emissive:0x00ff6f,emissiveIntensity:2.9});
 const matte=new T.MeshStandardMaterial({roughness:.88});
 const stripes=art(128,512,(g,w,h)=>{
   g.fillStyle='#141e22';g.fillRect(0,0,w,h);g.fillStyle='#ffb825';
   for(let i=-1;i<7;i++){g.beginPath();g.moveTo(0,i*102);g.lineTo(w,i*102-86);g.lineTo(w,i*102-39);g.lineTo(0,i*102+47);g.fill()}
   for(let i=0;i<430;i++){g.fillStyle=i%2?'#05090f22':'#fff9d935';g.fillRect(R()*w,R()*h,2+4*R(),2*R())}
 });
 const label=(g,word,x,y,size,colour,width=10000,face='italic 900')=>{
   g.fillStyle=colour;g.font=face+' '+size+'px Arial, sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(word,x,y,width)
 };
 const board=(a,b,c='#122336',d='#fcb539')=>art(1536,224,(g,w,h)=>{
   g.fillStyle=c;g.fillRect(0,0,w,h);
   g.save();g.transform(1,0,-.24,1,0,0);
   g.fillStyle=d;g.fillRect(-10,0,441,h);
   for(let j=0;j<4;j++){g.fillStyle=['#fff6df','#e04625','#e58020',d][j];g.fillRect(453+27*j,0,14,h)}
   g.restore();label(g,a,191,123,133,'#0c1c26',339);label(g,b,1023,121,145,'#fffaf0',945);
   g.fillStyle='#ffffff36';g.fillRect(0,4,w,5);g.fillStyle='#0000003a';g.fillRect(0,h-12,w,12);
 });
 const brand=board('BOX 12','VALE DOURADO'),badge=board('12','PIT SERVICE','#0c3837','#78e4bf');
 const garage=board('BOX','EQUIPAMENTOS','#0f243b','#eaa628');
 const face=art(512,256,(g,w,h)=>{
   g.fillStyle='#06151d';g.fillRect(0,0,w,h);
   g.fillStyle='#224859';g.fillRect(0,0,w,49);
   label(g,'VD   /   12      •      PIT  CONTROL',w/2,27,29,'#effaf9',458);
   for(let i=0;i<8;i++){
     g.fillStyle='#53839b55';g.fillRect(0,54+i*24,w,2);
     for(let j=0;j<4;j++)label(g,(30*R()+i*7).toFixed(2),49+67*j,66+i*24,16,j===0?'#fecc6b':'#8cffe4',69,'bold')
   }
   for(let j=0;j<3;j++){
     g.strokeStyle=['#ff8262','#51ffd5','#ffffd3'][j];g.lineWidth=3;g.beginPath();
     for(let i=0;i<80;i++)g.lineTo(282+2.85*i,89+j*66-16*Math.sin(i*.14+j*.57)+R()*11);
     g.stroke()
   }
 });
 face.emissive.setHex(0xffffff);face.emissiveMap=face.map;face.emissiveIntensity=.64;
 const warning=art(256,256,(g,w,h)=>{
   g.fillStyle='#151d21';g.fillRect(0,0,w,h);g.fillStyle='#faf6ed';g.fillRect(6,6,w-12,h-12);
   g.fillStyle='#ca321d';g.beginPath();g.arc(128,128,117,0,2*pi);g.fill();
   g.fillStyle='white';g.beginPath();g.arc(128,128,91,0,2*pi);g.fill();
   label(g,'60',128,139,119,'#15232c',160,'900')
 });
 const inBoard=board('60','PIT   IN   ↗','#0f322f','#ffbf2c');
 const outBoard=board('60','PIT   OUT   ↖','#10362f','#a6efbb');
 // Closed wall and rubber strip join the outer rail and the first garage.
 for(const [a,b] of [[-80,-43],[106.52,110]]){
   const z=-(a+b)*.5;
   box(15.69,.398,z,.36,.87,b-a,0x9c9a8a,wall);
   trim(15.49,.68,z,.048,.13,b-a,green);
   for(let t=a+.68;t<b;t+=2.15)trim(15.467,.69,-t,.081,.116,.323,amber)
 }
 for(const [t,mat] of [[-80,inBoard],[110,outBoard]]){
   const z=-t;
   box(15.72,1.96,z,.275,4.14,.324,grey,steel);
   trim(15.548,1.13,z,.061,2.25,.374,amber);
   beam(15.71,2.61,z,14.08,3.61,z,.117,alloy);
   box(13.43,3.99,z,4.89,1.09,.175,ink,steel);
   sign(13.43,4,z+.091,4.83,1.001,0,mat);
   sign(13.43,4,z-.091,4.83,1.001,pi,brand);
   for(let x of [11.39,13.37,15.49])trim(x,4.58,z+.015,.222,.112,.25,pale,whiteLight);
   if(t<0){
     box(7.503,1.71,z+.145,.137,1.405,.19,grey,steel);
     box(7.503,1.825,z+.251,.975,.974,.086,ink,steel);
     sign(7.503,1.825,z+.3,.96,.96,0,warning);
     sign(7.503,.598,z+.068,.46,1.11,0,stripes);
   }else{
     box(7.498,1.824,z-.05,.15,1.618,.176,grey,steel);
     box(7.498,2.46,z+.025,.437,.892,.287,ink,steel);
     for(let j=0;j<2;j++)cylinder(7.498,2.273+j*.399,z+.18,.151,.07,j?0x672a22:0x20c785,j?glass:exitGreen,rad)
   }
 }
 // A second set of approach boards is outside the crash barrier.
 for(let t of [-163,-123]){
   const p=sample(t),d=limit(t,1)+1.44,x=p.x+d*p.rx,z=p.z+d*p.rz;
   for(let m of [-.996,.996])box(x+m,p.y+1.528,z,.071,3.61,.081,grey,steel);
   box(x,p.y+2.554,z,2.867,.937,.131,navy);
   sign(x,p.y+2.554,z+.075,2.82,.89,0,inBoard)
 }
 box(24.16,1.54,sz,3.23,3.597,PIT.end-PIT.start+.02,0x888e89,wall);
 box(22.648,1.54,sz,.332,3.265,37.39,0xc8d1ce,steel);
 box(22.46,1.922,sz,.052,.735,37.38,navy,steel);
 trim(22.412,1.47,sz,.066,.07,37.39,amber);
 box(22.412,.184,sz,.14,.362,37.4,ink,steel);
 box(19.34,3.362,sz,7.91,.14,37.38,0xb9c2bd,plaster);
 // Steel transfer beam, utility trunking, expansion joints and luminaires.
 for(const x of [15.79,21.765]){
   box(x,3.1,sz,.187,.451,37.367,navy,steel);
   for(let y of [2.879,3.29])trim(x,y,sz,.242,.052,37.355,grey);
 }
 for(let j=0;j<3;j++)trim(20.79+j*.19,3.105,sz,.123,.126,37.36,[alloy,red,amber][j]);
 for(let i=0;i<=6;i++){
   let z=-PIT.start-6.23*i;
   box(19.05,3.141,z,6.45,.26,.2,grey,steel);
   box(22.39,1.592,z,.264,3.348,.356,pale);
   if(i===0||i===6){
     let dir=i===0?-1:1;
     box(19.493,1.68,z,6.42,3.37,1.075,pale);
     box(19.493,.258,z,6.4,.55,1.1,grey);
     box(19.493,1.59,z+dir*.534,6.38,.728,.045,navy);
     sign(19.53,1.594,z+dir*.563,4.94,.666,dir>0?0:pi,badge);
     sign(15.484,1.106,z+.395,.21,2.035,-rad,stripes);
     sign(15.99,1.601,z+dir*.567,.781,2.75,dir>0?0:pi,stripes);
     continue
   }
   beam(22.22,2.03,z,21.19,3.05,z,.149,alloy);
   trim(22.222,1.84,z,.138,1.51,.188,green);
   trim(22.135,1.847,z,.041,1.399,.061,pale,led);
 }
 for(let i=0;i<6;i++){
   const z=-PIT.start-(i+.5)*6.23;
   const tint=i===2||i===3?red:i%2?green:navy;
   for(let j=0;j<3;j++)for(const x of [16.82,19.984]){
      let zz=z+(j-1)*1.973;
      trim(x,3.16,zz,.434,.118,1.765,grey);
      trim(x,3.094,zz,.326,.028,1.681,white,led);
      for(let dx of [-.16,.16])trim(x+dx,3.076,zz,.014,.026,1.691,ink);
   }
   box(15.006,3.693,z,.096,.635,6.227,navy,steel);
   sign(14.94,3.693,z,5.86,.557,-rad,i>=1&&i<=4?brand:badge);
   trim(15.436,3.276,z,.073,.038,6.178,white,led);
   // Painted roller tool chests on castors, steel handles, electronics.
   for(let j=0;j<3;j++){
     const zz=z+(j-1)*1.88;
     if((i===0||i===5)&&j===0){
       sign(22.391,1.401,zz,1.72,2.685,-rad,shutters);continue
     }
     for(let side of [-1,1])cylinder(22.072,.103,zz+side*.657,.099,.062,ink,matte,0,rad);
     trim(22.153,.638,zz,.655,1.038,1.674,tint);
     trim(22.134,1.192,zz,.759,.082,1.747,alloy);
     for(let n=0;n<5;n++){
       trim(21.817,.233+.198*n,zz,.04,.183,1.606,0x27323a);
       trim(21.786,.302+.198*n,zz,.056,.032,1.296,alloy);
     }
     if(j===0||j===2){
       trim(22.19,1.58,zz,.132,.7,.096,ink);
       trim(22.027,1.87,zz,.161,.71,1.25,ink);
       sign(21.94,1.87,zz,1.168,.642,-rad,face);
       trim(21.922,1.25,zz,.246,.05,.594,ink);
     }else{
       sign(22.367,1.886,zz,1.78,.407,-rad,garage);
       for(let n=0;n<5;n++){
         const h=.19+.2*R();
         cylinder(22.045,1.224+h/2,zz-.59+n*.275,.094,h,n%2?amber:ink,steel);
         cylinder(22.045,1.238+h,zz-.59+n*.275,.061,.062,pale,steel);
       }
     }
   }
 }
 for(let side of [-1,1]){
   let x=x0+(side>0?2.06:-2.31);
   trim(x,3.073,sz,.123,.093,7.324,grey);
   for(const dz of [-1.69,1.49]){
     trim(x,2.99,sz+dz,.263,.238,.406,ink);
     cylinder(x,2.953,sz+dz,.156,.214,amber,steel,0,rad);
     cylinder(x,2.953,sz+dz,.066,.242,grey,steel,0,rad)
   }
 }
 const signal=workshopSignals(k),team=makePitTeam(group);
 makePitPaint(group);
 return (v,time,camera)=>{signal(v,time);team(v,time,camera)}
}

function workshopSignals({box,trim,cylinder,beam,sign,art,steel,whiteLight}){
 const pi=Math.PI,x=PIT.stall-1.63,z=-PIT.stop-12.74,ink=0x162028,metal=0x6a797e;
 // Hung above the service lane. Two lamps flank the message so at least
 // one is visible past the halo spine from every single-seater eye point.
 for(const dir of [-1,1]){
   beam(x+1.274*dir,3.17,z,x+1.274*dir,2.655,z,.071,metal);
   trim(x+1.277*dir,2.598,z,.122,.288,.17,0xcda635);
 }
 box(x,2.369,z,3.25,.621,.2,ink,steel);
 trim(x,2.044,z,3.245,.035,.178,metal);
 trim(x,2.69,z,3.354,.046,.44,metal);
 const signboard=art(640,126,()=>{}),map=signboard.map;
 signboard.emissive.setHex(0xffffff);signboard.emissiveMap=map;signboard.emissiveIntensity=1.1;
 sign(x,2.36,z+.115,2.01,.517,0,signboard);
 const light=new THREE.MeshStandardMaterial({emissiveIntensity:3.5,roughness:.28});
 for(const d of [-1,1]){
   cylinder(x+1.301*d,2.359,z+.114,.262,.108,ink,steel,pi/2);
   cylinder(x+1.301*d,2.359,z+.177,.212,.036,0x454239,light,pi/2);
   trim(x+1.301*d,2.588,z+.216,.465,.052,.312,ink);
 }
 let last='';
 return function serviceStatus(v,time){
   const a=v.pit,hold=a.service>0&&!a.done,near=a.lane&&v.d>14&&relative(v.s)>21;
   const message=a.done?'GO  ›  GO':hold?'HOLD  '+(PIT.seconds-a.service).toFixed(1):near?'STOP':'BOX 12';
   if(last===message)return;
   last=message;
   const c=map.image.getContext('2d'),col=a.done?'#26ff9d':hold||near?'#ff321a':'#ffc431';
   c.fillStyle='#071418';c.fillRect(0,0,640,126);
   c.fillStyle=col;c.font='italic 900 102px Arial';c.textAlign='center';c.textBaseline='middle';c.fillText(message,320,69,595);
   c.fillStyle='#0006097a';
   for(let j=0;j<128;j+=5)c.fillRect(0,j,640,1);
   light.emissive.set(col);map.needsUpdate=true
 }
}

function makePitPaint(group){
 const T=THREE,r=rng(6762),pi=Math.PI,x=PIT.stall,s=PIT.stop;
 const yel='#efb31a',chalk='#f8f3da',ink='#17202a',mint='#017263';
 // Contact dirt, expansion cuts and fluorescent reflections in the epoxy.
 const epoxy=tex(1024,4096,(g,w,h)=>{
   g.fillStyle='#7c8384';g.fillRect(0,0,w,h);
   for(let j=0;j<12;j++){
     let y=h/12*j;g.fillStyle=j%2?'#ffffff0b':'#00000004';g.fillRect(0,y,w,h/12);
     g.fillStyle='#283137aa';g.fillRect(0,y,w,2);g.fillStyle='#fbfcee6c';g.fillRect(0,y+2,w,2)
   }
   for(const a of [0,.34,.74,.83]){
     g.fillStyle='#161e2680';g.fillRect(w*a,0,2,h);g.fillStyle='#e8f2ff42';g.fillRect(w*a+2,0,2,h)
   }
   for(let j=0;j<92000;j++){g.fillStyle=j%2?'#121a2325':'#ffffee22';g.fillRect(r()*w,r()*h,r()*3,r()*4)}
   for(let j=0;j<870;j++){g.fillStyle='#1a202512';g.fillRect(r()*w,r()*h,2+5*r(),1+r()*71)}
   const shade=g.createLinearGradient(0,0,w,0);
   for(const [u,c] of [[0,'#16282e00'],[.18,'#0e18241a'],[.7,'#0e19211c'],[.83,'#0b1216db'],[1,'#080c10f7']])shade.addColorStop(u,c);
   g.fillStyle=shade;g.fillRect(0,0,w,h);
   for(const dir of [-1,1]){
     let y=dir>0?h:0;const contact=g.createLinearGradient(0,y,0,y-dir*160);
     contact.addColorStop(0,'#000507f0');contact.addColorStop(1,'#0f1d2100');
     g.fillStyle=contact;g.fillRect(0,y,w,-dir*160)
   }
 });
 const floor=new T.MeshStandardMaterial({map:epoxy,roughness:.405,metalness:.06});
 floor.name='Box 12 / sealed concrete';
 ribbon(PIT.start,PIT.end,2,t=>[[15.49,.002,0,(t-PIT.start)/37.38],[23.25,.002,1,(t-PIT.start)/37.38]],floor,group);
 // One atlas for the entire pit road. The four strips follow the crossfall
 // of the actual track, including the rising section beyond the merge.
 const start=-180,span=92,full=24;
 const paint=tex(2048,4096,(g,w,h)=>{
  for(let i=0;i<4;i++){
   const origin=start+i*span;
   g.save();g.beginPath();g.rect(i*512,0,512,h);g.clip();
   g.translate(i*512,h);g.scale(512/full,h/span);g.translate(0,origin);
   function line(c,width,points,dash=[]){
     g.strokeStyle=c;g.lineWidth=width;g.setLineDash(dash);g.beginPath();
     points.forEach(([u,v],j)=>j?g.lineTo(u,-v):g.moveTo(u,-v));g.stroke();g.setLineDash([])
   }
   function rect(c,u,v,width,length){
     g.fillStyle=c;g.fillRect(u,-v-length,width,length)
   }
   function route(t0,t1,dx=0,box=true){
     const pts=[];
     for(let t=t0;t<=t1;t+=.25)pts.push([pitPath(t,box)+dx,t]);
     return pts
   }
   function letters(c,word,u,t,size,width){
     g.fillStyle=c;g.save();g.translate(u,-t);g.scale(.01,.017);g.textBaseline='middle';g.textAlign='center';
     g.font='900 '+size*100+'px Arial';g.fillText(word,0,0,width*100);g.restore()
   }
   function arrow(t,c,side,l=1){
     let dx=pitPath(t+.2,side)-pitPath(t-.2,side),u=pitPath(t,side);
     g.save();g.translate(u,-t);g.rotate(Math.atan2(dx,.4));g.scale(l,l);
     g.fillStyle=c;g.beginPath();g.moveTo(0,-1.87);g.lineTo(.656,.2);g.lineTo(.136,-.22);g.lineTo(.136,1.775);
     g.lineTo(-.136,1.775);g.lineTo(-.136,-.22);g.lineTo(-.656,.2);g.closePath();g.fill();g.restore()
   }
   // Paired arcs track the tyres actually rolling in and out of the bay.
   for(let lane of [-1,1]){
     line('#10151a30',.43,route(-132,164,.8*lane,false));
     line('#10151a66',.38,route(3,58,.8*lane));
     for(let j=0;j<38;j++){
       const dx=lane*.8+.22*(r()-.5);
       const v=8+r()*31;
       line('#060a0f15',.021+.055*r(),route(v,v+r()*14,dx));
     }
   }
   // Speed timing loops. The centre of the live lane remains clear.
   for(const t of [PIT.entry,PIT.exit]){
     rect(chalk,7.78,t-.103,7.21,.206);
     rect('#181e21',7.79,t-.274,7.28,.094);
     rect('#21262d',7.79,t+.212,7.21,.073)
   }
   for(const t of [-95,-46,78])letters(chalk,'60',11.22,t,1.38,1.99);
   letters(chalk,'PIT',7.9,-123,1.39,2.2);
   line(chalk,.127,route(-146,-80,-1.82,false));
   line(chalk,.127,route(110,167,-1.82,false));
   for(let j=-79;j<108;j+=3.56){
     rect(chalk,12.902,j,.119,1.869);
     if(j<1||j>61)rect('#00716a',13.024,j,.228,3.596)
   }
   for(let t=-79;t<107;t+=6.23){
     if(t<3||t>57)line('#e9e5ca94',.08,[[13.36,t],[15.52,t+1.28]]);
   }
   for(let j=-100;j<132;j+=2.54){
     if(j<=-82||j>=112){
       const nx=pitPath(j,false)-1.88;
       if(nx>6.59)line(chalk,.132,[[6.477,j-.81],[nx,j+.5]])
     }
   }
   for(let t=-76;t<109;t+=.5)if(t<6||t>54){
     rect('#1a2629',15.05,t,.268,.5);rect('#414c50',15.087,t,.163,.47);
     for(let j=0;j<5;j++)rect('#9da6a4',15.067,t+.09*j,.23,.033)
   }
   // Pit box, wheel targets and walkways. Leave a clear through lane.
   rect('#0f292d78',16.42,s-4.36,4.065,8.71);
   for(const d of [-1,1]){
     rect(yel,x+d*1.695-.06,s-3.83,.12,7.78);
     rect(chalk,x+d*1.911-.038,s-3.83,.076,7.78);
     for(let a of [-1,1]){
       rect(yel,x+(d>0?.693:-1.72),s+(a>0?2.32:-1.995),1.034,.168);
       rect('#f1f4eb83',x+d*1.115,s+(a>0?1.55:-2.01),.093,.848)
     }
   }
   rect(mint,20.86,PIT.start+.63,.714,36);
   rect(chalk,20.789,PIT.start+.63,.084,36);
   for(let t=14;t<49;t+=1.03)line('#edd690a8',.088,[[20.86,t],[21.57,t+.52]]);
   rect('#b1281f',x-1.721,s+3.61,3.442,.439);
   rect(chalk,x-1.721,s+3.56,3.442,.091);
   letters(chalk,'BOX  12',x,s-5.26,.86,2.884);
   letters(chalk,'STOP',x,s+5.02,.64,2.302);
   for(const [a,b] of [[-155,-99],[-91,-87],[-72,-53],[-39,24],[39,72],[87,104],[114,171]]){
     line('#18191345',.206,route(a,b));
     line(yel,.129,route(a,b))
   }
   for(let t of [-140,-112,-66,-29,-7,10,18.3,45.81,57,97,127,149])arrow(t,yel,true,t>0&&t<60?.77:1);
   for(let t of [6,40])arrow(t,chalk,false,.74);
   g.restore()
  }
  g.globalCompositeOperation='destination-out';
  for(let j=0;j<72000;j++){
    g.fillStyle=j%2?'#1114':'#1116';g.fillRect(r()*w,r()*h,.45+1.5*r(),1+r()*2.4)
  }
 });
 paint.anisotropy=8;
 const markings=new T.MeshStandardMaterial({map:paint,roughness:.688,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 markings.name='Pits / worn speed lines and service route';
 for(let i=0;i<4;i++){
   let a=start+span*i;
   const decal=ribbon(a,a+span,184,t=>[[0,.005,i*.25,(t-a)/span],[full,.005,(i+1)*.25,(t-a)/span]],markings,group);
   decal.renderOrder=1
 }
}
