// Zoom from the circuit to the service lane, using the same distances as
// the garage jambs, speed lines, stop mat and steering controller.
function pitMap(host){
 const track=host.querySelector('svg'),map=document.createElement('canvas');
 map.width=480;map.height=362;map.className='pitMap';
 map.style.cssText='width:100%;display:block';map.hidden=true;
 map.setAttribute('role','img');map.setAttribute('aria-label','Pit entry, box 12 and exit');
 track.after(map);
 const g=map.getContext('2d');
 g.scale(2,2);
 const white='#fff8e8',teal='#72e1c8',gold='#ffbf4d',red='#ff7762',dark='#081115';
 let visible=false;
 function stroke(color,width=1){
   g.lineWidth=width;g.strokeStyle=color;g.stroke()
 }
 function polygon(points,color,line,width){
   g.beginPath();
   for(let p of points)g.lineTo(...p);
   g.closePath();g.fillStyle=color;g.fill();
   if(line)stroke(line,width)
 }
 function carIcon(s,x,y,scale,yaw){
   g.save();g.translate(x,y);g.rotate(yaw);
   const k=Math.max(4.75,scale);
   g.scale(k,k);
   const tyre=(d,t,w,h,c)=>{g.fillStyle=c;g.fillRect(d-w/2,-t-h/2,w,h)};
   if(s.formula){
     const f=s.amr26?-amr26Contact.front.z:s.rb14?1.775:s.sf26?1.521979:s.w14?1.9956338:s.r26?1.70:s.x01?1.55:s.mp421?1.68:s.rb20?1.9:s.w11?2:1.6,r=s.amr26?amr26Contact.z:s.rb14?1.775:s.sf26?2.010998:s.w14?1.5947785:s.r26?1.70:s.x01?1.49:s.mp421?1.48:s.rb20?1.7:s.w11?1.726:1.36;
     for(let side of [-1,1]){
       const xf=s.amr26?amr26Contact.front.x:s.sf26?.800125:.78,xr=s.amr26?amr26Contact.x:s.sf26?.763569:.78;
       tyre(xf*side,f,.54,.91,dark);tyre(xr*side,-r,.63,.94,dark);
       tyre(xf*side,f,s.amr26?.331:s.sf26?.338:.32,.72,white);tyre(xr*side,-r,s.amr26?.414:s.sf26?.406:.42,s.amr26||s.sf26?.72:.76,white)
     }
     polygon([[-.14,-f-1],[.14,-f-1],[.31,-.89],[.71,-.43],[.63,.55],[.29,r+.13],[-.29,r+.13],[-.63,.55],[-.71,-.43],[-.31,-.89]],gold,dark,.16);
     tyre(0,f+.78,1.93,.39,gold);tyre(0,-r-.48,1.38,.4,gold);
     tyre(0,.11,.48,.62,dark)
   }else{
     const w=s.sport?.94:.82,l=s.sport?2.11:1.76;
     polygon([[-w,-l+.45],[-w*.6,-l],[w*.6,-l],[w,-l+.45],[w,l],[-w,l]],gold,dark,.16);
     tyre(0,.48,w*1.63,.63,dark);tyre(0,-.91,w*1.52,.43,dark)
   }
   polygon([[-.65,-3.45],[0,-4.24],[.65,-3.45]],white,dark,.12);
   g.restore()
 }
 return function paintLane(s,watch){
   const a=s.pit,t=relative(s.s);
   const active=!!(!watch&&t>=-220&&t<PIT.merge&&
      (a.guiding||a.lane||a.visit||!s.started&&a.practice||t< -118&&a.request&&!a.missed));
   if(active!==visible){
     visible=active;
     track.style.display=active?'none':'block';
     map.hidden=!active
   }
   if(!active)return;
   const detail=smooth(-15,22,t)*(1-smooth(39,67,t));
   const divided=smooth(-123,-68,t)*(1-smooth(115,165,t));
   const scale=2.36+2.55*divided+4.08*detail;
   const axis=3.35+5.48*divided+5.33*detail;
   const across=6.8+.46*divided+1.73*detail;
   const X=d=>120+(d-axis)*across,Y=z=>112-(z-t)*scale;
   const first=Math.floor(t-84/scale),last=Math.ceil(t+122/scale);
   const path=(x,z1,z2,color,w)=>{
     if(z2<first||z1>last)return;
     g.beginPath();
     for(let u=Math.max(z1,first);u<Math.min(z2,last);u+=.75)g.lineTo(X(x(u)),Y(u));
     g.lineTo(X(x(Math.min(z2,last))),Y(Math.min(z2,last)));stroke(color,w)
   };
   g.clearRect(0,0,240,181);g.save();
   g.lineJoin=g.lineCap='round';
   g.beginPath();g.roundRect(15,5,210,171,6);
   g.fillStyle='#0a1418ab';g.fill();stroke('#ffffff32');g.clip();
   const edge=z=>6.43+9.08*pitBlend(z);
   g.beginPath();g.moveTo(X(-6.43),Y(first));
   for(let u=first;u<=last;u++)g.lineTo(X(edge(u)),Y(u));
   g.lineTo(X(-6.43),Y(last));g.closePath();g.fillStyle='#334044';g.fill();
   path(()=>-6.43,first,last,'#faf6e19c',1.35);
   path(()=>6.43,first,last,'#fff9ecad',1.35);
   g.setLineDash([5,6]);path(()=>PIT.lane,PIT.entry,PIT.exit,'#93a9aa',1.65);
   g.setLineDash([]);
   const jamb1=PIT.start+PIT.jamb,jamb2=PIT.end-PIT.jamb;
   path(edge,first,jamb1,white,1.55);path(edge,jamb2,last,white,1.55);
   const wall=z=>7.5+pitExtension(z);
   path(()=>7.5,PIT.entry,PIT.exit,'#11171b',4.35);
   path(()=>7.5,PIT.entry,PIT.exit,white,2.42);
   path(wall,PIT.entry,PIT.exit,'#d5dedc',2.12);
   const lamp=a.done?teal:a.service?red:gold;
   if(last>PIT.entry&&first<PIT.exit){
     for(let n=-12;n<=17;n++){
       const u=PIT.start+n*6.23;
       if(u>last||u+6.23<first||u< -75||u>95||n>=0&&n<6)continue;
       g.fillStyle='#aababa42';
       g.fillRect(X(PIT.facade)+2,Y(u+6.23)+.8,Math.max(11,X(PIT.back)-X(PIT.facade)-2),6.23*scale-1.6)
     }
   }
   if(last>=jamb1&&first<=jamb2){
     const lo=X(PIT.facade),hi=X(PIT.back);
     g.fillStyle='#4e6365';g.fillRect(lo-.85,Y(jamb2),hi-lo+.85,Y(jamb1)-Y(jamb2));
     g.beginPath();g.moveTo(lo,Y(jamb1));g.lineTo(hi,Y(jamb1));
     g.lineTo(hi,Y(jamb2));g.lineTo(lo,Y(jamb2));stroke(white,2);
     const r=1.62*across,top=Y(PIT.stop+3.43),bottom=Y(PIT.stop-2.95);
     g.beginPath();g.rect(X(PIT.stall)-r,top,2*r,bottom-top);
     g.fillStyle=lamp+'35';g.fill();stroke(lamp,1.65);
     g.beginPath();g.moveTo(X(PIT.stall)-r-4,Y(PIT.stop));g.lineTo(X(PIT.stall)+r+4,Y(PIT.stop));stroke(lamp,1.83)
   }
   const box=a.guiding?a.box:true;
   const guidance=z=>a.guiding?approachPath(a,z):pitPath(z,box);
   path(guidance,first,last,'#101a1fcc',5.3);path(guidance,first,last,gold,2.43);
   for(let u=Math.ceil(first/12)*12;u<last;u+=12){
     if(Math.abs(u-PIT.stop)<6||Math.abs(u-t)<5)continue;
     const x=X(guidance(u)),y=Y(u);
     g.beginPath();g.moveTo(x-4,y+3);g.lineTo(x,y-2);g.lineTo(x+4,y+3);stroke(gold,2)
   }
   // Place markers on the surveyed station, even as the map changes scale.
   g.font='italic 800 13px Arial, sans-serif';g.textBaseline='middle';
   for(const [z,d,label] of [[PIT.entry,PIT.lane,'IN'],[PIT.stop,PIT.stall,'12'],[PIT.exit,PIT.lane,'OUT']]){
     const y=Y(z);
     if(y<15||y>166)continue;
     if(d===PIT.lane){g.beginPath();g.moveTo(X(7.82),y);g.lineTo(X(15.16),y);stroke(teal,2)}
     const x=label==='12'?X(d)-across*1.62-7:X(7.21);
     g.beginPath();g.moveTo(84,y);g.lineTo(x,y);stroke('#fffbea95');
     g.fillStyle=dark;g.fillRect(21,y-10,63,20);
     g.fillStyle=label==='12'?lamp:teal;g.textAlign='center';
     g.fillText(label==='12'?'BOX 12':'PIT '+label,52,y+.5)
   }
   const q=sample(s.s);
   const angle=s.yaw-Math.atan2(q.tx,-q.tz);
   carIcon(s,X(s.d),Y(t),Math.max(scale,6),Math.atan2(Math.sin(angle)*across,Math.cos(angle)*scale));
   g.restore()
 }
}
