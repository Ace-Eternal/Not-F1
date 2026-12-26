function makeF97Pilot(body){
 const T=THREE, V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),pi=Math.PI,tau=2*pi;
 const std=(color,r=.56,m=0,o={})=>new T.MeshStandardMaterial({color,roughness:r,metalness:m,side:T.DoubleSide,...o});
 const enamel=(color,o={})=>new T.MeshPhysicalMaterial({color,metalness:.13,roughness:.247,clearcoat:1,clearcoatRoughness:.105,side:T.DoubleSide,...o});
 const material={
   ink:std(0x101318,.66),edge:std(0x090a10,.34),steel:std(0xbac0c1,.252,.85),gunmetal:std(0x455464,.38,.66),
   suit:std(0x162e58,.81),arm:std(0x224880,.83),piping:std(0xf6ead3,.66),gold:std(0xffba18,.54),
   seat:std(0x1e1f24,.9),cloth:std(0x091837,.86),strap:std(0xb91b17,.74),stitch:std(0xff6b3a,.73),
   yellow:enamel(0xffbd16),ivory:enamel(0xf8f1dc),red:enamel(0xea3218),blue:enamel(0x182d52),
   glass:std(0xe1edf4,.069,.96,{envMapIntensity:1.37})
 };
 const {ink,edge,steel,gunmetal,suit,arm,piping,gold,seat,cloth,strap,stitch,yellow,ivory,red,blue,glass}=material;
 const carbonMap=tex(96,96,(c,w,h)=>{
   c.fillStyle='#10151b';c.fillRect(0,0,w,h);
   for(let i=0;i<8;i++)for(let j=0;j<8;j++){
     c.save();c.translate(12*i+6,12*j+6);if((i+j)%2)c.rotate(pi/2);
     for(let k=-5;k<6;k+=2){c.fillStyle='#2d343c';c.fillRect(k,-6,1,12)}
     c.restore();
   }
 });
 carbonMap.wrapS=carbonMap.wrapT=T.RepeatWrapping;carbonMap.repeat.set(4,4);carbonMap.anisotropy=4;
 const carbon=std(0xd3d6d7,.398,.18,{map:carbonMap});
 function grp(parent,name,x=0,y=0,z=0){
   const g=new T.Group();g.position.set(x,y,z);g.name=name;parent.add(g);return g
 }
 const hard=grp(body,'F97cockpit'),head=grp(body,'F97helmet',0,.765,-.015);
 const axle=grp(body,'F97column',0,.605,-.495),rim=grp(axle,'F97wheel');
 axle.rotation.x=-.222;
 const up=V(0,1,0);
 function part(host,g,m,x=0,y=0,z=0,rx=0,ry=0,rz=0){
   const p=new T.Mesh(g,m);p.position.set(x,y,z);p.rotation.set(rx,ry,rz);host.add(p);return p
 }
 function block(h,m,x,y,z,w,a,d,r=0,rx=0,ry=0,rz=0){
   return part(h,r?new RoundedBoxGeometry(w,a,d,1,r):new T.BoxGeometry(w,a,d),m,x,y,z,rx,ry,rz)
 }
 function oval(h,m,x,y,z,w,a,d,rx=0,ry=0,rz=0){
   const p=part(h,new T.SphereGeometry(1,18,12),m,x,y,z,rx,ry,rz);p.scale.set(w,a,d);return p
 }
 function rod(h,m,a,b,r,t=r,n=12){
   const dir=b.clone().sub(a),p=part(h,new T.CylinderGeometry(t,r,dir.length(),n),m,(a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2);
   p.quaternion.setFromUnitVectors(up,dir.normalize());return p
 }
 function cord(h,m,pts,r,closed=false,n=6){
   const curve=new T.CatmullRomCurve3(pts.map(q=>V(...q)),closed);
   return part(h,new T.TubeGeometry(curve,Math.max(6,pts.length*3),r,n,closed),m)
 }
 function patch(h,m,n,k,fn){
   const pos=[],uv=[],ix=[],g=new T.BufferGeometry();
   for(let j=0;j<=k;j++)for(let i=0;i<=n;i++){
     const p=fn(i/n,j/k);
     pos.push(p.x,p.y,p.z);uv.push(i/n,j/k);
     if(i&&j){const a=j*(n+1)+i;ix.push(a-n-2,a-n-1,a,a-n-2,a,a-1)}
   }
   for(const [key,a,s] of [['position',pos,3],['uv',uv,2]])g.setAttribute(key,new T.Float32BufferAttribute(a,s));
   g.setIndex(ix);g.computeVertexNormals();return part(h,g,m)
 }
 // Consolidate the rigid parts in each moving local frame independently.
 function bake(host){
   const bins=new Map();
   for(const p of [...host.children]){
     if(!p.isMesh)continue;
     p.updateMatrix();
     const g=p.geometry.index?p.geometry.toNonIndexed():p.geometry;
     g.applyMatrix4(p.matrix);
     if(!bins.has(p.material))bins.set(p.material,[]);
     bins.get(p.material).push(g);host.remove(p)
   }
   for(const [m,gs] of bins){
     const g=gs.length===1?gs[0]:mergeGeometries(gs,false);
     const p=part(host,g,m);p.receiveShadow=!m.isMeshBasicMaterial;p.castShadow=!m.isMeshBasicMaterial
   }
 }
 // The rear of the shell carries the race number. Sweep stripes continue
 // around the temples, meeting at the centreline under the visor.
 const shellMap=tex(1536,768,(c,w,h)=>{
   const fill=(col,x,y,w,h)=>{c.fillStyle=col;c.fillRect(x,y,w,h)};
   const midnight='#092044',sun='#ffbf13',white='#fbf4db',fire='#ed3713';
   fill(sun,0,0,w,h);
   const sweep=(offset,colour)=>{
     c.fillStyle=colour;c.beginPath();c.moveTo(0,463+offset);
     c.bezierCurveTo(151,417+offset,272,140+offset,444,143+offset);
     c.bezierCurveTo(600,145+offset,623,378+offset,768,379+offset);
     c.bezierCurveTo(913,378+offset,936,145+offset,1092,143+offset);
     c.bezierCurveTo(1264,140+offset,1385,417+offset,w,463+offset);
     c.lineTo(w,h);c.lineTo(0,h);c.closePath();c.fill();
   };
   for(const [y,col] of [[-54,fire],[-37,white],[-15,midnight],[42,white],[80,fire],[98,midnight],[171,sun],[231,midnight],[242,white],[278,midnight]])sweep(y,col);
   for(const s of [-1,1]){
     c.save();c.translate(768,0);c.scale(s,1);
     c.fillStyle=midnight;c.beginPath();c.moveTo(26,221);c.bezierCurveTo(58,160,86,50,154,0);c.lineTo(242,0);c.bezierCurveTo(102,30,102,166,26,221);c.fill();c.restore();
   }
   fill(midnight,0,703,w,65);fill(fire,0,711,w,12);
   c.textAlign='center';c.textBaseline='middle';
   const lettering=(str,x,y,size,col,style='italic 900')=>{
     c.fillStyle=col;c.font=style+' '+size+'px "Arial Black",Arial,sans-serif';c.fillText(str,x,y)
   };
   lettering('27',773,284,157,midnight);lettering('27',768,273,157,white);lettering('27',768,270,138,midnight);
   lettering('VENTO',768,504,47,white);lettering('A U R O R A',768,581,24,midnight,'900');
   for(const x of [353,1183]){
     fill(white,x-92,494,184,53);lettering('SERRA',x,523,43,midnight);
     lettering('AURORA',x,254,36,white);
   }
   for(let i=0;i<10;i++)for(let j=0;j<2;j++){
     for(const x of [592,844])fill((i+j)%2?midnight:white,x+10*i,575+j*10,10,10);
   }
 });
 shellMap.anisotropy=8;
 const shell=enamel(0xffffff,{map:shellMap});
 // x radius, height, longitude radius and fore-aft position.
 const profile=[
  [.103,-.147,.126,-.013],[.123,-.141,.148,-.018],[.134,-.12,.157,-.021],
  [.144,-.082,.16,-.016],[.15,-.041,.161,-.007],[.151,.004,.161,-.001],
  [.15,.046,.16,.003],[.143,.078,.151,.006],[.129,.101,.136,.008],
  [.111,.122,.115,.009],[.086,.137,.09,.01],[.056,.148,.06,.01],
  [.028,.153,.03,.01],[.001,.155,.001,.01]
 ];
 function skull(phi,y,q=0){
   let k=0;while(k<profile.length-2&&profile[k+1][1]<y)k++;
   const a=profile[k],b=profile[k+1],v=clamp((y-a[1])/(b[1]-a[1]),0,1);
   const x=a[0]+v*(b[0]-a[0])+q,z=a[2]+v*(b[2]-a[2])+q;
   return V(-x*Math.sin(phi),y,-z*Math.cos(phi)+a[3]+v*(b[3]-a[3]))
 }
 patch(head,shell,72,41,(u,v)=>skull(u*tau,-.147+.302*v));
 for(const y of [-.141,-.133])cord(head,y<-.135?edge:ink,Array.from({length:44},(_,i)=>skull(i*tau/44,y,.001).toArray()),.004,true);
 const visorMap=tex(512,144,(c,w,h)=>{
   const g=c.createLinearGradient(0,0,0,h);
   for(const [y,col] of [[0,'#060d21'],[.28,'#203d68'],[.44,'#45617a'],[.59,'#1e2432'],[.87,'#080f1d'],[1,'#1e283e']])g.addColorStop(y,col);
   c.fillStyle=g;c.fillRect(0,0,w,h);
 });
 const visor=enamel(0xffffff,{map:visorMap,roughness:.074,metalness:.69,envMapIntensity:1.58});
 const visorPoint=(u,v,margin,q)=>{
   const a=2*u-1,t=Math.pow(Math.abs(a),5),phi=a*(1.33+margin*4);
   const y0=-.027+.041*t-margin,y1=.081-.034*t+margin;
   return skull(phi,y0+(y1-y0)*v,q+.008*(1-t))
 };
 patch(head,edge,52,8,(u,v)=>visorPoint(u,v,.008,.004));
 patch(head,visor,52,9,(u,v)=>visorPoint(u,v,0,.007));
 const brow=tex(512,64,(c,w,h)=>{
   c.fillStyle='#faf1dc';c.fillRect(0,0,w,h);c.font='italic 900 52px Arial';c.textAlign='center';c.fillStyle='#12234a';c.fillText('A U R O R A',w*.5,50);
   for(let x=11;x<70;x+=19)for(const k of [0,431]){c.fillStyle=x>40?'#f8b619':'#e94915';c.fillRect(x+k,4,12,56)}
 });
 patch(head,enamel(0xffffff,{map:brow}),34,2,(u,v)=>visorPoint(.132+.736*u,.806+v*.19,0,.0085));
 for(const s of [-1,1]){
   const a=V(s*.14,.031,-.035);
   rod(head,ink,a,V(.157*s,.031,-.035),.021,.021,18);
   rod(head,steel,V(.157*s,.031,-.035),V(.159*s,.031,-.035),.015,.015,16);
   rod(head,gunmetal,V(.159*s,.031,-.035),V(.16*s,.031,-.035),.009,.009,6);
   for(let i=0;i<3;i++){
     const p=skull(s*(.205+.088*i),-.078,.002);
     block(head,ink,p.x,p.y,p.z,.006,.037,.006,.002,-.22,s*.25,.188*s);
   }
   const vent=skull(s*(pi-.633),.091,.001);
   oval(head,edge,vent.x,vent.y,vent.z,.024,.006,.017,-.76,-.53*s,0);
   oval(head,yellow,vent.x,vent.y+.005,vent.z-.007,.026,.007,.016,-.76,-.53*s,0);
   for(let j=0;j<3;j++){
     const p=skull(pi+s*.561,-.041-.009*j,.0015);
     block(head,ink,p.x,p.y,p.z,.041,.004,.003,.001,0,.561*s,0)
   }
 }
 block(head,ink,0,-.078,-.178,.055,.029,.008,.004,-.16);
 for(const y of [-.086,-.078,-.07])block(head,gunmetal,0,y,-.183,.046,.002,.002);
 oval(head,cloth,0,-.145,.021,.116,.042,.109);
 bake(head);
 // Bucket shell with narrow bolsters and webbing worn over the overalls.
 block(hard,carbon,0,.318,-.003,.424,.394,.097,.03,-.394);
 block(hard,seat,0,.314,-.048,.387,.403,.077,.031,-.39);
 block(hard,seat,0,.197,-.329,.413,.128,.512,.058,.16);
 oval(hard,suit,0,.407,-.073,.196,.208,.108,-.417);
 oval(hard,cloth,0,.551,-.017,.138,.055,.089);
 for(const s of [-1,1]){
   block(hard,carbon,.199*s,.351,-.205,.047,.265,.46,.02);
   block(hard,seat,.177*s,.348,-.201,.034,.248,.408,.016);
   oval(hard,arm,.14*s,.537,-.083,.088,.089,.123,-.22);
   rod(hard,suit,V(s*.094,.272,-.204),V(s*.104,.367,-.666),.087,.089);
   cord(hard,gold,[[s*.102,.338,-.237],[s*.104,.39,-.422],[s*.106,.45,-.631]],.003);
   const guide=new T.CatmullRomCurve3([V(.148*s,.563,.149),V(.143*s,.615,-.057),V(.132*s,.578,-.129),V(.115*s,.515,-.174),V(.097*s,.426,-.19),V(.038*s,.332,-.272)]);
   const belt=(u,v,off=0)=>{
     const p=guide.getPoint(v);p.x+=(u-.5)*.051;
     p.y+=off;p.z-=off;return p
   };
   patch(hard,strap,3,19,belt);
   for(let j of [.099,.901])cord(hard,stitch,Array.from({length:11},(_,i)=>belt(j,i/10,.001).toArray()),.0012);
   const lug=guide.getPoint(.604);
   block(hard,steel,lug.x,lug.y,lug.z-.003,.058,.036,.013,.004,.42,0,-s*.134);
   block(hard,strap,lug.x,lug.y,lug.z-.011,.047,.019,.009,.002,.42,0,-s*.134);
 }
 rod(hard,gunmetal,V(0,.329,-.25),V(0,.33,-.275),.041,.041,22);
 rod(hard,red,V(0,.329,-.275),V(0,.33,-.281),.025,.025,20);
 rod(hard,carbon,V(0,.51,-.69),V(0,.605,-.495),.031,.026,20);
 rod(hard,steel,V(0,.598,-.527),V(0,.605,-.495),.038,.038,22);
 const paddles={};
 // Machined paddle shifters and the small suede steering wheel.
 const loop=[[-.126,0,0],[-.112,.076,0],[-.078,.108,0],[0,.117,0],[.078,.108,0],[.112,.076,0],[.126,0,0],[.11,-.083,0],[.077,-.109,0],[0,-.112,0],[-.077,-.109,0],[-.11,-.083,0]];
 cord(rim,ink,loop,.014,true,12);
 cord(rim,gold,[[-.009,.116,0],[0,.117,0],[.009,.116,0]],.0145,false,12);
 block(rim,carbon,0,.012,0,.186,.124,.031,.014);
 block(rim,carbon,0,-.064,-.003,.049,.083,.023,.011);
 block(rim,edge,0,.031,.018,.159,.078,.012,.006);
 for(const s of [-1,1]){
   block(rim,carbon,.095*s,-.006,0,.061,.061,.026,.012);
   const blade=paddles[s]=grp(rim,'F97 / lever '+s,s*.06096,.0018,-.0385);
   block(blade,steel,s*.02346,.0216,-.00845,.0685,.0206,.00748,.00288,0,.127*s);
   rod(blade,gunmetal,V(s*.011,.003,-.005),V(s*.014,.019,-.007),.0038,.004,10);
   rod(rim,steel,V(s*.061,.002,-.04),V(s*.061,.002,-.012),.004,.005,10);
   bake(blade);
   for(let y of [-.034,.057]){
     rod(rim,steel,V(s*.084,y,.014),V(s*.084,y,.018),.004,.004,9);
     rod(rim,ink,V(s*.084,y,.018),V(s*.084,y,.019),.002,.002,5)
   }
   for(let j=0;j<2;j++){
     const x=s*(.065-.027*j),y=-.021;
     rod(rim,gunmetal,V(x,y,.013),V(x,y,.023),.012,.012,16);
     rod(rim,j===0?(s===1?red:yellow):(s===1?blue:ivory),V(x,y,.02),V(x,y,.026),.0089,.0089,14)
   }
 }
 rod(rim,steel,V(0,-.027,.015),V(0,-.027,.02),.02,.02,16);
 rod(rim,edge,V(0,-.027,.02),V(0,-.027,.026),.017,.017,18);
 block(rim,yellow,.003,-.022,.027,.004,.012,.003,0,0,0,-.47);
 // Amber LCD, shift bar and seven-segment readouts use one dynamic texture.
 const lcd=tex(512,224,(c,w,h)=>{c.fillStyle='#12191a';c.fillRect(0,0,w,h)});
 lcd.generateMipmaps=false;lcd.minFilter=T.LinearFilter;lcd.magFilter=T.LinearFilter;
 const lc=lcd.image.getContext('2d');
 const digits=[63,6,91,79,102,109,125,7,127,111];
 const bars=[[.14,.01,.72,.092],[.81,.07,.153,.405],[.81,.535,.153,.398],[.13,.892,.731,.092],[.041,.525,.15,.412],[.041,.066,.15,.41],[.116,.452,.772,.094]];
 function digitsAt(value,x,y,w,h,count){
   for(let i=count-1;i>=0;i--){
     const code=digits[value%10];value=Math.floor(value/10);
     for(let j=0;j<7;j++){
       const b=bars[j];lc.fillStyle=(code&(1<<j))?'#281f11':'#b9a56b';
       lc.fillRect(x+(i+b[0])*w,y+b[1]*h,b[2]*w,b[3]*h);
     }
   }
 }
 let last=-1;
 function display(rpm,speed,gear){
   const n=Math.round(rpm/100),k=Math.min(999,Math.round(Math.abs(speed)*3.6)),code=(n*1000+k)*12+gear;
   if(last===code)return;last=code;
   lc.fillStyle='#101218';lc.fillRect(0,0,512,224);
   lc.fillStyle='#e4c783';lc.fillRect(8,62,496,153);
   lc.fillStyle='#171814';lc.fillRect(156,66,5,145);lc.fillRect(343,70,4,136);
   for(let i=0;i<12;i++){
     const x=24+i*42,lit=n>=95+i*6;
     lc.fillStyle=lit?(i<5?'#85ff6d':i<9?'#ffba0f':'#ff2014'):'#312d26';
     lc.beginPath();lc.arc(x,29,15,0,tau);lc.fill();
     if(lit){lc.fillStyle='#fffcc7';lc.beginPath();lc.arc(x,26,6,0,tau);lc.fill()}
   }
   lc.fillStyle='#211d15';lc.textAlign='center';lc.textBaseline='alphabetic';
   lc.font='bold 28px Arial';lc.fillText('RPM ×100',248,98);lc.fillText('KM/H',426,98);
   digitsAt(n,172,109,53,91,3);digitsAt(k,359,109,45,91,3);
   if(gear>0)digitsAt(gear,34,72,92,132,1);
   else{lc.font='900 137px Arial';lc.fillStyle='#211d15';lc.fillText(gear<0?'R':'N',81,190)}
   lcd.needsUpdate=true
 }
 display(3800,0,1);
 const readout=new T.MeshBasicMaterial({map:lcd,toneMapped:false,color:0xffffff});
 readout.color.multiplyScalar(1.35);
 part(rim,new T.PlaneGeometry(.146,.0639),readout,0,.032,.0246);
 // A pair of small aerodynamic pods with convex aluminised mirror faces.
 for(const s of [-1,1]){
   const x=.48*s;
   const base=V(.307*s,.54,-.495),pivot=V(.412*s,.636,-.55);
   rod(hard,carbon,base,pivot,.011,.007,10);
   rod(hard,blue,V(.305*s,.514,-.535),pivot,.008,.005,10);
   oval(hard,blue,.31*s,.543,-.504,.021,.016,.035,0,.3*s);
   block(hard,yellow,x,.661,-.55,.168,.078,.078,.03,-.047,-s*.178);
   block(hard,ink,x-.005*s,.662,-.517,.151,.065,.019,.009,-.041,-s*.178);
   const mirror=patch(body,glass,18,9,(u,v)=>{
     const q=2*v-1,a=2*u-1;
     const d=.069*a*(1-.062*Math.pow(q,6)),h=.0266*q*(1-.113*Math.pow(a,8));
     return V(x-.007*s+d,.662+h,-.504+.18*d*s-.004*a*a-.001*q*q-.012*h)
   });
   mirror.name="F97mirror"+s;
   block(hard,blue,x,.647,-.588,.108,.009,.003,.001,-.06,-.18*s);
 }
 bake(rim);bake(hard);
 const limbs=[],gearWear=driverClothing(cabinTools(),'f97');
 for(const side of [-1,1]){
   const x=.127*side;
   const palm=gearWear.grip(rim,side);palm.position.set(x,.0018,0);
   palm.scale.setScalar(.939);
   const shoulder=V(.151*side,.544,-.094);
   const upper=gearWear.limb(body,false,side),fore=gearWear.limb(body,true,side);
   limbs.push({side,upper,fore,shoulder,palm,hand:V(),elbow:V(),grip:V(x+side*.006,-.022,.061)})
 }
 let wasGear=1,lever=0,age=1;
 const line=V(),bend=V(),dir=V();
 function align(mesh,p,q,L){
   const v=dir.subVectors(q,p);
   mesh.position.copy(p);mesh.scale.y=v.length()/L;
   mesh.quaternion.setFromUnitVectors(up,v.normalize())
 }
 function animate(dt,state,time){
   const {rpm,steer,speed,brake}=state;
   const lock=1.29*Math.tanh(steer*5.67);
   rim.rotation.z=-lock;
   if(wasGear!==state.gear&&state.started){lever=state.gear>wasGear?1:-1;age=0}
   if(!state.started)age=1;
   wasGear=state.gear;
   age+=dt;
   for(const arm of limbs){
     const pull=lever===arm.side?smooth(0,.036,age)*(1-smooth(.059,.163,age)):0;
     arm.palm.pose(pull,4*pull*(1-pull));
     paddles[arm.side].rotation.y=-.174*arm.side*pull
   }
   const shake=.0012+.0022*clamp(Math.abs(speed)/85,0,1);
   head.rotation.set(-.051*brake+shake*Math.sin(time*46),-.156*lock+.012*Math.sin(time*2.4),-.072*lock+shake*Math.sin(time*19),'YXZ');
   head.position.x=.008*lock;
   for(const l of limbs){
     const {side,upper,fore,shoulder,hand,elbow,grip}=l;
     hand.copy(grip).applyQuaternion(rim.quaternion).applyQuaternion(axle.quaternion).add(axle.position);
     line.subVectors(hand,shoulder);
     const d2=line.lengthSq();line.normalize();
     bend.set(side*.155,-1,0);bend.addScaledVector(line,-bend.dot(line)).normalize();
     elbow.lerpVectors(shoulder,hand,.5).addScaledVector(bend,Math.sqrt(Math.max(.000025,.223*.223-.25*d2)));
     elbow.x=side*Math.min(elbow.x*side,.18);
     align(upper,shoulder,elbow,upper.userData.length);align(fore,elbow,hand,fore.userData.length)
   }
   display(rpm,speed,state.gear);
 }
 animate(0,{rpm:3800,steer:0,speed:0,brake:0,gear:1},0);
 return animate
}
