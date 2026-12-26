function roadDriver(body,gt,glass){
 const kit=cabinTools(),{T,pi,tau,group,mesh,box,mat,oval,disc,ring,tube,loft,bake,black,gun,alu,stitch,fabric,micro}=kit;
 const outfit=driverClothing(kit,gt?'gt':'serra');
 const x=gt?-.364:-.361,y=gt?.761:.928,z=gt?-.36:-.394;
 const eye=vec(x,gt?1.04:1.159,gt?.089:.073);
 const outside=glass.opacity,interior=group(body,gt?'Veloce GT / interior':'Serra / interior');
 const shaft=group(interior,'Steering column',x,y,z),rim=group(shaft,'Wheel');
 shaft.rotation.x=gt?-.338:-.404;
 const R=gt?.16:.17,angle=gt?.284:.242;
 const leather=mat('Wheel leather',gt?0x16171a:0x33322e,.652,.045,{bumpMap:micro,bumpScale:.00078});
 const accent=mat('Enamel trim',gt?0xa91b13:0x934b20,.324,.23);
 const resin=mat('Laminated trim',gt?0x2e3033:0x55432f,.339,.284);
 const shadow=mat('Instrument shadow',0x080b0c,.88);
 const lettering=tex(512,512,(g,w,h)=>{
    g.translate(w/2,h/2);
    const shade=g.createRadialGradient(-116,-128,4,0,0,264);
    shade.addColorStop(0,gt?'#e64621':'#44766e');shade.addColorStop(1,gt?'#76120c':'#112124');
    g.fillStyle=shade;g.fillRect(-256,-256,512,512);
    for(const rad of [230,214]){g.strokeStyle='#d3c7a3';g.lineWidth=6;g.beginPath();g.arc(0,0,rad,0,tau);g.stroke()}
    g.fillStyle='#fff3d6';g.textAlign='center';g.font='italic 1000 156px Arial';
    g.fillText(gt?'GT':'A',0,36,337);g.font='italic 900 52px Arial';g.fillText(gt?'VELOCE':'AURORA',0,112,278);
 });
 const crest=mat('Horn badge',0xffffff,.293,.237,{map:lettering});
 disc(shaft,gun,0,0,-.085,.045,.171,39);
 disc(shaft,black,0,0,-.044,.057,.051,46);
 ring(rim,leather,0,0,0,R,gt?.017:.0159,96);
 const thread=(a,t,dr=.0)=>[(R+dr-.014*Math.cos(t))*Math.cos(a),(R+dr-.014*Math.cos(t))*Math.sin(a),.01+.0022*Math.sin(t)];
 for(let n=0;n<195;n++){
   const a=n*tau/195;
   const side=n%2?1:-1;
   tube(rim,gt?accent:stitch,.00068,[thread(a,.72,-.0024),thread(a+.012,.48,.0031),thread(a+.024,.71,.0001)],3,4)
 }
 if(gt){
   const arc=Array.from({length:7},(_,i)=>[R*Math.sin((i-3)*.026),R*Math.cos((i-3)*.026),0]);
   tube(rim,accent,.01764,arc,15,13);
   const drilled=mat('Drilled alloy',0x343839,.414,.573);
   for(let k of [.088,pi-.088,-pi/2]){
     const p=group(rim,'Spoke');
     p.rotation.z=k;
     box(p,drilled,.099,0,-.005,.117,.037,.012,.005);
     box(p,leather,.143,0,-.001,.035,.047,.028,.009);
     for(let xx of [.064,.087,.111]){
       ring(p,alu,xx,0,.0026,.0061,.00069,18);
       disc(p,shadow,xx,0,.002,.0058,.0023,17)
     }
     bake(p)
   }
   disc(rim,gun,0,0,.006,.056,.032,64);
   ring(rim,alu,0,0,.023,.051,.0021,56);
   for(let i=0;i<6;i++){
     const a=tau*i/6;
     disc(rim,alu,.041*Math.sin(a),.041*Math.cos(a),.024,.0049,.0067,14);
     disc(rim,black,.041*Math.sin(a),.041*Math.cos(a),.02752,.0026,.0007,6)
   }
 }else{
   box(rim,resin,0,-.024,0,.308,.053,.033,.014);
   box(rim,leather,0,-.02,.009,.179,.099,.049,.026);
   for(const s of [-1,1]){
     box(rim,black,s*.112,-.024,.018,.039,.024,.012,.005);
     for(let j=-1;j<=1;j++)box(rim,stitch,s*.112+.006*j,-.024,.024,.0014,.011,.002)
   }
 }
 const hy=gt?0:-.018;
 disc(rim,black,0,hy,.034,.033,.019,48);
 ring(rim,alu,0,hy,.044,.026,.0017,52);
 mesh(rim,crest,new T.CircleGeometry(.0249,56),0,hy,.045);
 bake(rim);
 const hands=[],trousers=group(interior,'Suit / knee panels and outside braid');
 const bend=vec(),line=vec(),dir=vec(),up=vec(0,1,0);
 // The knob and the driver's palm share one pivot. Move through the
 // centre of the H before crossing lanes, even when skipping a gear.
 const tunnel=group(interior,'Centre console');
 const pivot=vec(gt?0:-.038,gt?.437:.485,gt?-.136:-.131);
 const stick=group(interior,'Gear lever',pivot.x,pivot.y,pivot.z);
 const shifter=vec(),length=gt?.123:.129;
 if(!gt){
   box(tunnel,black,-.018,.464,.097,.213,.116,.781,.03);
   box(tunnel,resin,.008,.581,-.383,.231,.293,.14,.022,-.14);
   box(tunnel,black,.008,.673,-.292,.213,.075,.031,.006,-.14);
   box(tunnel,gun,.008,.692,-.269,.126,.018,.017,.002);
   for(let i=0;i<6;i++)box(tunnel,resin,.0237*(i-2.5),.667,-.271,.020,.011,.017,.002);
   for(const i of [-1,1]){
     disc(tunnel,black,i*.081,.678,-.263,.016,.021,22);
     ring(tunnel,alu,i*.081,.678,-.251,.015,.0009,24);
     box(tunnel,stitch,i*.081-.003,.687,-.251,.0016,.008,.005,.001,0,0,.299)
   }
   for(const i of [-1,0,1]){
     disc(tunnel,black,i*.063,.591,-.297,.024,.031,23);
     box(tunnel,stitch,i*.063,.603,-.28,.002,.012,.003);
     ring(tunnel,gun,i*.063,.591,-.281,.022,.0025,20)
   }
   box(tunnel,gun,-.038,.513,-.131,.142,.024,.171,.012);
   for(let i=0;i<6;i++)oval(tunnel,black,-.038,.523+.0064*i,-.131,.067-.006*i,.0082,.079-.008*i);
   tube(tunnel,black,.016,[[.032,.514,.193],[.032,.566,.102],[.032,.581,.002]],10,9);
   box(tunnel,black,.032,.573,.051,.044,.041,.165,.018,.16);
   disc(tunnel,alu,.032,.586,-.034,.009,.016,18);
   box(tunnel,resin,.018,.528,.301,.157,.072,.239,.031)
 }
 disc(stick,gt?alu:gun,0,length*.48,0,.0096,length*.96,20,0);
 oval(stick,gt?alu:leather,0,length,0,.026,.025,.026);
 ring(stick,gt?gun:alu,0,length+.0201,0,.0157,.00105,28,pi/2);
 const keycap=tex(192,192,(g,w,h)=>{
   g.fillStyle='#171c20';g.fillRect(0,0,w,h);
   g.strokeStyle=g.fillStyle='#eceadf';g.lineWidth=5;g.font='700 31px Arial';g.textAlign='center';
   g.beginPath();g.moveTo(39,96);g.lineTo(153,96);
   for(let i=0;i<3;i++){
     const a=39+57*i;g.moveTo(a,60);g.lineTo(a,132);
     g.fillText(String(i*2+1),a,53);g.fillText(!gt&&i===2?'R':String(i*2+2),a,162)
   }
   g.stroke()
 });
 const stamp=mat('H-pattern',0xffffff,.429,.08,{map:keycap});
 mesh(stick,stamp,new T.CircleGeometry(.0154,32),0,length+.0254,0,-pi/2);
 bake(stick);bake(tunnel);
 let fromGate=1;
 const slot=g=>g<0?(gt?-1.53:1):Math.floor((Math.max(g,1)-1)/2)-1;
 const row=g=>g<0||!(g%2)?1:-1;
 function shiftLever(gear,pulse){
   const moving=1-smooth(.381,.626,pulse);
   const fore=row(fromGate)*(1-smooth(.0,.313,moving))+row(gear)*smooth(.697,1.,moving);
   const lane=mix(slot(fromGate),slot(gear),smooth(.315,.693,moving));
   stick.rotation.set(.218*fore,0,-.185*lane);
   shifter.set(0,length,0).applyQuaternion(stick.quaternion).add(pivot)
 }
 for(let side of [-1,1]){
    const hand=outfit.grip(interior,side),upper=outfit.limb(interior,false,side),fore=outfit.limb(interior,true,side);
    const shoulder=vec(x+.172*side,gt?.793:.943,gt?.132:.074);
    const pos=vec(side*R*Math.cos(angle),R*Math.sin(angle),.0);
    const handTurn=new T.Quaternion().setFromAxisAngle(vec(0,0,1),angle*side);
    hands.push({side,hand,upper,fore,shoulder,pos,handTurn,wrist:vec(),elbow:vec()});
    // Thigh, kneecap pad, shin and two-tone seam below the lower spoke.
    const knee=vec(x+side*.102,y-.23,z+.041),hip=vec(x+side*.081,y-.332,z+.399);
    const path=new T.CatmullRomCurve3([hip,hip.clone().lerp(knee,.6),knee,vec(x+side*.101,y-.45,z-.211)]);
    function cut(u,t,lift=0){
       const c=path.getPoint(t),along=path.getTangent(t),a=u*tau;
       const right=vec(1,0,0),dorsal=right.clone().cross(along).normalize();
       right.crossVectors(along,dorsal).normalize();
       const flex=Math.exp(-Math.pow((t-.656)*9.5,2));
       const crease=.00178*Math.sin(77*t+1.76*Math.sin(a*2))+.0019*Math.cos(94*t+2.5*Math.cos(a))*flex;
       const r=.077+.0106*(1-t)+crease+lift;
       return c.addScaledVector(right,Math.sin(a)*r).addScaledVector(dorsal,Math.cos(a)*r*.984).toArray()
    }
    loft(trousers,outfit.sleeve,42,61,(u,t)=>cut(u,t));
    loft(trousers,outfit.glove,17,19,(u,t)=>cut((u-.5)*(.268+.072*Math.sin(pi*t)),.557+t*.198,.00235));
    for(let j=0;j<5;j++)loft(trousers,outfit.wrist,17,3,(u,t)=>cut((u-.5)*.211,.579+j*.032+.01*t+.013*Math.sin(u*pi),.00367));
    for(const offset of [-.16,.164]){
      loft(trousers,outfit.wrist,4,49,(u,t)=>cut(side*(offset+.012*(u-.5)),t,.00135));
      loft(trousers,stitch,3,49,(u,t)=>cut(side*(offset+.009+.0024*(u-.5)),t,.00154));
    }
    oval(trousers,black,x+.103*side,y-.456,z-.252,.055,.058,.12,-.414)
 }
 bake(trousers);
 const handleRot=new T.Quaternion().setFromEuler(new T.Euler(-.91,-.65,-.08));
 function link(mesh,a,b){
    dir.subVectors(b,a);mesh.position.copy(a);
    mesh.scale.y=dir.length()/mesh.userData.length;
    mesh.quaternion.setFromUnitVectors(up,dir.normalize())
 }
 function pose(o,reach,release,knob){
   const {side,hand,upper,fore,shoulder,pos,handTurn,wrist,elbow}=o;
   hand.position.copy(pos).applyQuaternion(rim.quaternion).applyQuaternion(shaft.quaternion).add(shaft.position);
   hand.quaternion.copy(shaft.quaternion).multiply(rim.quaternion).multiply(handTurn);
   if(side>0){
     hand.pose(release,knob);
     if(reach>0){
       const arc=4*reach*(1-reach);
       // Clear the spoke before crossing the gap to the centre console.
       hand.position.lerp(shifter,reach);
       hand.position.z+=.132*arc;
       hand.position.y+=.047*arc;
       hand.position.x+=.047*arc;
       hand.quaternion.slerp(handleRot,reach)
     }
   }
   wrist.set(side*.006,-.022,.068).applyQuaternion(hand.quaternion).add(hand.position);
   line.subVectors(wrist,shoulder);
   const d=Math.max(.026,line.length());line.multiplyScalar(1/d);
   const u=.268,f=.249,along=clamp((u*u-f*f+d*d)/(2*d),.02,u);
   bend.set(side*.348,-1,.034).addScaledVector(line,-bend.dot(line)).normalize();
   elbow.copy(shoulder).addScaledVector(line,along).addScaledVector(bend,Math.sqrt(Math.max(.0003,u*u-along*along)));
   elbow.x=clamp(elbow.x,x-.274,x+.27);
   link(upper,shoulder,elbow);link(fore,elbow,wrist)
 }
 const dash=group(interior,'Instrument cluster',x,gt?.815:.968,gt?-.471:-.506);
 dash.rotation.x=gt?-.311:-.296;
 const dashSkin=fabric('Textured vinyl',gt?0x191b20:0x2b2c29,.00056);
 const lip=gt?.073:.081;
 box(dash,dashSkin,0,-.013,-.068,.449,.166,.16,.039);
 box(dash,black,0,-.003,.006,.412,.128,.023,.015);
 box(dash,shadow,0,-.003,.012,.385,.115,.017,.012);
 box(dash,dashSkin,0,lip-.02,-.011,.399,.024,.117,.011);
 tube(dash,gt?accent:stitch,.00165,[[-.202,-.002,.036],[-.19,.046,.045],[-.127,.067,.045],[0,.069,.045],[.127,.067,.045],[.19,.046,.045],[.202,-.002,.036]],56,6);
 const markers=new T.MeshBasicMaterial({color:0xfa4d1d});
 let coolant=84,oil=2.1;
 const positions=[],lampColor=gt?'#f7e4be':'#d6edc4',face=gt?'#10131a':'#131d1c';
 function instrument(cx,cy,radius,units,max,numbers,steps,read){
   const radiusRing=radius+.00308;
   const backing=tex(512,512,(g,w,h)=>{
      const r=w/2;
      const vignette=g.createRadialGradient(r,r,8,r,r,r);
      vignette.addColorStop(0,gt?'#29292b':'#293731');vignette.addColorStop(1,face);
      g.fillStyle=vignette;g.fillRect(0,0,w,h);
      g.translate(r,r);g.textAlign='center';g.textBaseline='middle';
      const xy=a=>a*4.68-2.34;
      function line(t,r0,r1,width,tone){
        const a=xy(t);
        g.beginPath();g.strokeStyle=tone;g.lineWidth=width;
        g.moveTo(Math.sin(a)*r0,-Math.cos(a)*r0);g.lineTo(Math.sin(a)*r1,-Math.cos(a)*r1);g.stroke();
      }
      for(let k=0;k<=steps;k++){
        const main=k%(steps/numbers)===0,t=k/steps;
        const colour=t>.795&&units.includes('1000')?'#fd482a':lampColor;
        line(t,main?189:211,236,main?6:3,colour);
        if(main){
          const value=Math.round(t*max);
          g.fillStyle=colour;g.font='bold '+(max>70?38:46)+'px Arial';
          g.fillText(String(value),Math.sin(xy(t))*154,-Math.cos(xy(t))*154,78)
        }
      }
      if(units.includes('1000')){
        g.beginPath();g.arc(0,0,223,xy(.801)-pi/2,xy(1)-pi/2);g.strokeStyle='#ed533494';g.lineWidth=18;g.stroke()
      }
      g.font='700 34px Arial';g.fillStyle=lampColor;g.fillText(units,0,90,192);
      g.font='italic 900 25px Arial';g.fillStyle=gt?'#ff7856':'#d0b67c';g.fillText(gt?'VELOCE':'AURORA',0,144);
      g.strokeStyle='#928879';g.lineWidth=3;g.beginPath();g.arc(0,0,247,0,tau);g.stroke()
   });
   const dial=new T.MeshBasicMaterial({map:backing,color:0xe8e0d9});dial.name=units+' dial';
   disc(dash,gun,cx,cy,.022,radiusRing+.003,.012,60);
   ring(dash,gt?alu:gun,cx,cy,.029,radiusRing,.00267,63);
   mesh(dash,dial,new T.CircleGeometry(radius,66),cx,cy,.029);
   const hand=group(dash,'Needle '+units,cx,cy,.032);
   box(hand,markers,0,radius*.329,0,radius*.061,radius*1.077,.0016);
   disc(hand,gun,0,0,.001,radius*.149,.0046,18);
   disc(hand,alu,0,0,.00369,radius*.071,.00104,16);
   positions.push({hand,read,max})
 }
 instrument(-.055,0,.0442,gt?'×1000 rpm':'km/h',gt?9:200,gt?9:10,gt?45:40,s=>gt?s.rpm/1000:Math.abs(s.speed)*3.6);
 instrument(.055,0,.0442,gt?'km/h':'×1000 rpm',gt?300:8,gt?10:8,gt?50:40,s=>gt?Math.abs(s.speed)*3.6:s.rpm/1000);
 instrument(-.148,-.001,.0318,'TEMP °C',140,4,20,()=>coolant);
 instrument(.148,-.001,.0318,'OIL bar',8,4,20,()=>oil);
 for(let i=-1;i<=1;i++)for(const y of [-.048,.046])disc(dash,alu,i*.183,y,.023,.0022,.0042,8);
 bake(dash);
 // A separate timing module sits on the transmission side of the instrument hood.
 const boxClock=group(interior,'Chronometer',gt?.004:.084,gt?.804:.899,gt?-.498:-.532);
 boxClock.rotation.set(-.19,-.235,0,'YXZ');
 const screen=tex(640,192,(g,w,h)=>{g.fillStyle=face;g.fillRect(0,0,w,h)});
 screen.generateMipmaps=false;screen.minFilter=T.LinearFilter;
 const lcd=screen.image.getContext('2d');
 box(boxClock,black,0,0,-.011,.19,.069,.051,.009);
 box(boxClock,gun,0,0,.014,.177,.056,.008,.004);
 const digital=new T.MeshBasicMaterial({map:screen,color:0xffffff});digital.name='LCD / speed and gear';
 mesh(boxClock,digital,new T.PlaneGeometry(.164,.0492),0,0,.0192);
 for(const dx of [-.088,.088])disc(boxClock,alu,dx,0,.018,.00241,.003,8);
 const vent=group(interior,'Vents and trim / '+(gt?'Veloce':'Serra'));
 for(let sx of [gt?-.611:-.653,gt?.23:.242]){
   const y0=gt?.747:.799,z0=gt?-.442:-.393;
   box(vent,dashSkin,sx,y0,z0,.126,.081,.048,.014);
   box(vent,black,sx,y0,z0+.024,.11,.066,.015,.008);
   for(let n=-2;n<=2;n++)box(vent,resin,sx,y0+n*.0119,z0+.035,.097,.0047,.014,.002,-.215);
   box(vent,gun,sx-.01,y0,z0+.04,.0094,.058,.009,.0026);
   box(vent,alu,sx-.01,y0+.005,z0+.045,.018,.008,.009,.003)
 }
 // Stitched upper fascia and vent grilles in the scuttle.
 for(let k=0;k<2;k++){
   const y0=gt?.809:.858,z0=gt?-.619:-.563;
   tube(vent,k?gun:dashSkin,k?.00123:.0026,[[-.697,y0,z0+.044+k*.007],[-.537,y0,z0+k*.007],[.309,y0,z0-.004+k*.007],[.68,y0,z0+.024+k*.007]],54,5)
 }
 for(const side of [-1,1]){
   for(let j=0;j<20;j++)box(vent,shadow,side*(.198+.012*j),gt?.8088:.858,gt?-.804:-.746,.006,.005,.043,.0014,0,side*.19);
   const pts=gt?[[.589,1.218,-.258],[.645,1.164,-.476],[.692,1.013,-.703],[.766,.82,-.94]]:
     [[.604,1.435,-.335],[.621,1.361,-.424],[.668,1.19,-.593],[.711,1.02,-.749],[.748,.89,-.883]];
   const post=pts.map(([a,b,c])=>[side*a,b,c]);
   tube(vent,dashSkin,.032,post,31,12);
   tube(vent,gun,.0072,post.map(([a,b,c])=>[a-side*.027,b-.008,c+.013]),31,7)
 }
 bake(vent);
 let lastDial='';
 function gauges(s,time){
   for(const {hand,read,max} of positions)hand.rotation.z=2.34-4.68*clamp(read(s)/max,0,1);
   const gear=s.gear<0?'R':s.gear||'N',km=Math.round(3.6*Math.abs(s.speed)),bar=Math.round(s.rpm/(gt?7800:6800)*17);
   const tick=km+'|'+gear+'|'+bar;
   if(lastDial===tick)return;lastDial=tick;
   lcd.fillStyle='#090f10';lcd.fillRect(0,0,640,192);
   const c=gt?'#ffb157':'#b3e395';
   lcd.fillStyle=c;lcd.font='bold 31px Menlo,monospace';lcd.fillText('GEAR',22,47);
   lcd.font='900 121px Menlo,monospace';lcd.fillText(gear,18,169);
   lcd.font='bold 117px Menlo,monospace';lcd.fillText(String(km).padStart(3,'0'),169,166);
   lcd.font='bold 35px Menlo,monospace';lcd.fillText('KM/H',426,157);
   lcd.fillRect(126,17,5,157);
   for(let j=0;j<17;j++){lcd.fillStyle=j<bar?(j>13?'#ff3d15':c):'#342f27';lcd.fillRect(169+j*26,21,19,34)}
   screen.needsUpdate=true
 }

 let last=1,pulse=0;
 function update(dt,s,time,fp){
   const load=s.throttle*(.22+.78*clamp(s.rpm/7300,0,1));
   const ventilation=clamp(Math.abs(s.speed)/55,0,1);
   coolant+=(83+25.6*load-6.4*ventilation-coolant)*(1-Math.exp(-dt*(.059+.035*ventilation)));
   oil+=(1.12+4.45*(1-Math.exp(-s.rpm/3400))-.012*(coolant-82)-oil)*(1-Math.exp(-dt*6.9));
   gauges(s,time);glass.opacity=fp?.042:outside;
   if(!s.started)pulse=0;
   if(s.gear!==last&&s.started){pulse=1;fromGate=last}
   shiftLever(s.gear,pulse);
   last=s.gear;
   rim.rotation.z=-(gt?1.48:1.695)*Math.tanh(s.steer*(gt?5.046:4.718));
   const phase=1-pulse;
   const reach=smooth(.083,.323,phase)*(1-smooth(.692,.916,phase));
   const release=smooth(.0,.109,phase)*(1-smooth(.308,.391,phase))+
                 smooth(.616,.707,phase)*(1-smooth(.891,.999,phase));
   const grasp=smooth(.22,.3,phase)*(1-smooth(.716,.804,phase));
   for(const o of hands)pose(o,reach,release,grasp);
   pulse=Math.max(0,pulse-dt*(gt?2.53:2.28))
 }
 // The three glasses are independent optical surfaces. Forward mirrors
 // are refreshed round-robin, leaving the high-resolution road as priority.
 const monitors=[],rearView=new T.PerspectiveCamera(23,3.09,.045,1550),rearFocus=vec();
 function monitor(name,pos,width,height,turn,tilt,side){
   const shell=group(interior,name,...pos);
   shell.rotation.set(tilt,turn,0,'YXZ');
   if(gt&&side)oval(shell,black,0,0,-.018,width*.566,height*.624,.019);
   else box(shell,black,0,0,-.012,width+.014,height+.014,.021,.009);
   const r=Math.min(height*.14,.012),w=width*.5,h=height*.5;
   const shape=new T.Shape();
   shape.moveTo(-w+r,-h);shape.lineTo(w-r,-h);shape.quadraticCurveTo(w,-h,w,r-h);
   shape.lineTo(w,h-r);shape.quadraticCurveTo(w,h,w-r,h);
   shape.lineTo(-w+r,h);shape.quadraticCurveTo(-w,h,-w,h-r);
   shape.lineTo(-w,r-h);shape.quadraticCurveTo(-w,-h,-w+r,-h);
   const ellipse=new T.Shape();ellipse.absellipse(0,0,w,h,0,tau,false,0);
   const panel=new T.ShapeGeometry(gt&&side?ellipse:shape,24),uv=panel.getAttribute('uv');
   for(let i=0;i<uv.count;i++)uv.setXY(i,.5-uv.getX(i)/width,.5+uv.getY(i)/height);
   const rt=new T.WebGLRenderTarget(side?280:426,side?117:123,{type:hdr,depthBuffer:true});
   const feed=new T.MeshBasicMaterial({map:rt.texture,color:0xe4eeed,side:T.DoubleSide,toneMapped:false});
   const l=mesh(shell,feed,panel,0,0,.0018);l.castShadow=false;
   monitors.push({l,rt,feed,side});
 }
 const mirrorX=gt?-.047:-.057,mirrorY=gt?1.157:1.31,mirrorZ=gt?-.428:-.569;
 monitor('Interior mirror',[mirrorX,mirrorY,mirrorZ],.235,.062,-.233,.087,0);
 tube(interior,black,.0081,[[mirrorX,mirrorY,mirrorZ-.013],[mirrorX,mirrorY+.036,mirrorZ-.031],[mirrorX,mirrorY+.089,mirrorZ+.096]],12,9);
 box(interior,gun,mirrorX,mirrorY+.086,mirrorZ+.081,.07,.035,.042,.008,-.41);
 for(let side of [-1,1]){
   monitor('Door mirror '+side,gt?[side*.956,.9,-.615]:[side*.906,1.007,-.628],
    gt?.183:.151,gt?.078:.075,-side*(gt?(side===1?.44:.29):.183),-.054,side);
 }
 const order=[0,1,0,2];
 let phase=0;
 function mirrors(active,force,cycle,defer){
   let visible=0,enter=0;
   for(let i=0;i<monitors.length;i++){
     const m=monitors[i];
     m.l.material=active?m.feed:gun;
     const seen=active&&visibleMirror(m.l);
     if(seen)visible|=1<<i;
     if(seen&&!m.onScreen)enter|=1<<i;
     m.onScreen=seen
   }
   if(!visible)return;
   let requested=force?visible:enter;
   if(!requested){
     if(defer||frame%2&&(!quality||visible===1||fineLoad>0))return;
     do{requested=visible&(1<<order[phase++%4])}while(!requested)
   }
   const saved=renderer.shadowMap.needsUpdate;
   renderer.shadowMap.needsUpdate=false;
   for(const m of monitors)m.l.visible=false;
   body.updateWorldMatrix(true,false);
   const transform=body.matrixWorld;
   for(let i=0;i<monitors.length;i++){
     if(!(requested&(1<<i)))continue;
     const {side,rt}=monitors[i];
     rearView.aspect=rt.width/rt.height;
     rearView.fov=side?23:19;rearView.updateProjectionMatrix();
     rearView.position.set(side*(gt?.958:.911),side?(gt?.906:1.015):(gt?1.168:1.132),side?-.574:(gt?1.463:1.831)).applyMatrix4(transform);
     rearFocus.set(side*3.49,.771,8.96).applyMatrix4(transform);
     rearView.up.set(0,1,0).transformDirection(transform);rearView.lookAt(rearFocus);
     renderer.setRenderTarget(rt);renderer.render(scene,rearView)
   }
   renderer.setRenderTarget(null);
   for(const m of monitors)m.l.visible=true;
   renderer.shadowMap.needsUpdate=saved
 }

 return {eye,tilt:gt?.188:.176,fov:gt?69:70,update,mirrors}
}

// Transform the four frustum sides into local glass coordinates. The
// world-space bounding sphere is too loose for a wide, thin mirror.
const glassClip=new THREE.Matrix4(),glassFrustum=new THREE.Frustum();
function visibleMirror(glass){
 glass.updateWorldMatrix(true,false);
 if(!glass.geometry.boundingBox)glass.geometry.computeBoundingBox();
 glassClip.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(glass.matrixWorld);
 return glassFrustum.setFromProjectionMatrix(glassClip).intersectsBox(glass.geometry.boundingBox)
}
