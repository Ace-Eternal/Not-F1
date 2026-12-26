// Independent spectator enclosures with stepped floors, stair aisles, seats,
// roof trusses, railings, handrails, race control and crowd animation.
function buildTerraces(kit){
 const {track,pi,pick,range,R,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper,paddock}=kit;
 for(const [s,side,gap,bays,n,badge,seats,roof] of spectatorBanks){
   const b=track('Tribuna '+s,s,side*gap,-side*pi/2,.75,484,true);
   const {box,beam,sign,flag,hoop}=b,width=8.42*bays,half=width/2;
   const slope=.438,pitch=.818,y0=1.55,depth=n*pitch,top=y0+slope*n;
   const crowd=[[],[],[]];
   for(let i=0;i<=bays;i++){
     const x=-half+i*8.42;
     for(const z of [-depth-.63,-.1]){
       const cap=z<-.5?top+.03:y0,lo=Math.min(-.6,b.altitude(x,z)-.53);
       box(x,(lo+cap)*.5,z,.42,cap-lo,.44,sand,cement);
       box(x,lo+.28,z,1.16,.57,1.11,0x827d73,cement);
       if(i<bays)box(x+4.21,cap-.35,z,8.44,.52,.227,0xabaa9c,cement);
       if(i<bays&&z<-.5)for(let k of [-1,1])beam([x+4.2+3.99*k,cap-.43,z],[x+4.21-4*k,lo+.31,z],.127,iron)
     }
     beam([x,y0-.44,.08],[x,top-.33,-depth],.31,al,metal,true);
     if(roof){
       const back=top+3.55,edge=back-.52;
       box(x,back*.5,-depth-.47,.29,back,.32,linen,metal);
       for(const z of [-depth-.47,-depth*.48,.93]){
         const yy=edge-z*.058;
         box(x,yy,z,.107,.106,1.224,al,metal);
         beam([x,back-2.74,-depth-.47],[x,yy-.18,z],.16,linen,metal,true)
       }
       beam([x,back,-depth-.74],[x,edge,1.46],.185,iron,metal,true);
       beam([x,back-.69,-depth-.74],[x,edge-.188,1.46],.101,al,metal,true);
       for(let j=0;j<=6;j++){
         let z=mix(-depth-.63,1.33,j/7),Z=mix(-depth-.63,1.33,(j+1)/7);
         beam([x,back-j*.071-(j%2?.61:0),z],[x,back-(j+1)*.071-(j%2?0:.61),Z],.069,al)
       }
       box(x,back-1.02,-depth-.5,.45,.82,.52,iron);
       box(x,back-1.02,-depth-.23,.35,.71,.04,black,damper);
       if(i<bays){
         box(x+4.21,edge+.26,-depth/2,8.46,.16,depth+3.21,0xdfded2,metal,.0,.058);
         box(x+4.21,edge-.07,1.581,8.48,.68,.16,seats);
         box(x+4.21,edge+.278,1.6,8.49,.084,.237,linen);
         for(let j=0;j<8;j++)box(x+.42+j*1.07,edge+.375,-depth/2,.098,.072,depth+3.2,al,metal,0,.058)
       }
     }
     if(i===0||i===bays){
       const base=roof?top+3.85:top;
       flag(x,base,-depth,3.28,2.21,range(-.75,.56));
       beam([x,y0+1,.13],[x,top+1,-depth],.077,al);
       beam([x,y0+.52,.13],[x,top+.52,-depth],.052,al);
       for(let j=0;j<=n;j+=2)hoop(x,y0+slope*j+.52,-j*pitch,.072,1.1,al)
     }
   }
   const colors=[seats,linen,seats,seats,0x98a69b];
   for(let j=0;j<n;j++){
     const z=-(j+.5)*pitch,y=y0+slope*j;
     box(0,y-.14,z,width+.2,.28,pitch+.05,0xb7b4a4,cement);
     box(0,y-.28,z+pitch*.49,width+.1,.48,.111,sand,cement);
     for(let i=0;i<bays;i++){
       const left=-half+i*8.42;
       box(left+.54,y+.082,z-.21,.93,.17,.409,0xaba598,cement);
       box(left+.54,y+.17,z-.021,.98,.032,.075,ochre);
       for(let k=0;k<11;k++){
         const x=left+1.48+k*.615,tone=pick(colors);
         box(x,y+.416,z,.475,.085,.399,tone);
         box(x,y+.587,z-.18,.469,.331,.069,tone,enamel,0,-.11);
         if(R()<.112)continue;
         const act=R(),pose=act<.22?2:act<.36?1:0;
         crowd[pose].push([x+range(-.045,.045),y,z+(pose?.317:0)]);
       }
     }
   }
   // Aisle rails and sponsored front fascia.
   for(let i=0;i<=bays;i++){
     let x=-half+i*8.42;
     box(x,y0+.52,.179,.073,1.13,.073,al,metal);
     if(i<bays){
       for(const h of [.55,1.06])box(x+4.21,y0+h,.179,8.46,.055,.067,al,metal);
       sign(i%2?'vale':badge,x+4.21,y0-.333,.342,8.293,1.69);
       if(roof&&i%2===0)sign(badge,x+4.21,top+2.826,1.77,7.35,1.22)
     }
   }
   for(let i=0;i<=bays*4;i++)hoop(-half+i*2.105,top+.52,-depth-.53,.065,1.06,al);
   for(let h of [.46,1])box(0,top+h,-depth-.53,width,.068,.07,al,metal);
   box(0,top-.42,-depth-.42,width+.35,.288,1.421,linen,cement);
   paddock.terrace(b.parent,crowd);
   b.finish()
 }
}

// Lattice pedestrian crossings. The end towers and switchback flights stand
// outside the catch fence, with no beam below the 6.45 metre clearance.
function buildCrossings(kit){
 const {track,pi,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper}=kit;
 for(const [s,tone,advert] of [[183,green,'vento'],[868,blue,'summit'],[2584,red,'aurora']]){
   const b=track('Passarela '+s,s,0,0,0,530,true);
   const {box,beam,sign,flag,hoop,wire}=b;
   const half=s===183?18:20,height=7.53;
   box(0,height,0,2*half+2,.38,2.69,sand,cement);
   for(let z of [-1.22,1.22]){
     for(let y of [height-.57,height+1.67])box(0,y,z,2*half+.27,.22,.235,tone,metal);
     for(let j=0;j<16;j++){
       let a=mix(-half,half,j/16),c=mix(-half,half,(j+1)/16);
       box(a,height+.6,z,.147,2.188,.147,linen,metal);
       beam([a,height+(j%2?-.50:1.61),z],[c,height+(j%2?1.61:-.50),z],.146,linen,metal,true);
       beam([a,height-.49,z],[c,height-.49,-z],.084,al)
     }
     box(half,height+.56,z,.139,2.188,.139,linen,metal);
     const dir=Math.sign(z);
     box(0,height+.71,z*1.16,2*half+.35,2.36,.14,tone);
     for(const i of [-1,0,1])
       sign(i===0?advert:(s===868?'vale':advert),i*half*.589,height+.71,z*1.242,half*.575,2.285,z<0?pi:0)
   }
   for(const x of [-.6*half,.6*half,0]){
      box(x,height-.29,.03,2.29,.21,.67,iron);
      box(x,height-.406,.03,2.084,.03,.463,0xffebbd,lamp);
      hoop(x,height+.33,-1.61,.093,.762,iron)
   }
   for(let i of [-1,1]){
     let x=half*i;
     const base=Math.min(-.5,b.altitude(x,0)-.66);
     box(x-.36*i,(base+height-.8)*.5,0,1.01,height-.8-base,3.24,sand,cement);
     box(x-.36*i,height-.757,0,2.41,.521,3.55,iron,metal);
     for(let z of [-1.51,1.51])for(const xoff of [-.94,.94]){
       let xx=x+xoff;
       box(xx,height*.5+.48,z,.217,height+3.12,.217,tone,metal);
       box(xx,.28,z,.647,1.18,.647,sand,cement);
       beam([xx,2.45,z],[x-i*3.15,height-.76,z],.205,al,metal,true);
     }
     const centre=x+i*2.23;
     for(let floor=0;floor<2;floor++){
       let y=height*.5*floor;
       const za=floor?-5.89:-.66,zb=floor?-.66:-5.89;
       for(let j=0;j<21;j++)box(centre,y+(j+1)*height/42,mix(za,zb,j/21),2.29,.135,.322,al,metal);
       box(centre,y+height/2,zb-.433,2.5,.2,1.92,al,metal);
       for(const dx of [-1.13,1.13]){
         const xx=centre+dx;
         for(const dy of [0,.52,1.08])beam([xx,y+dy,za],[xx,y+height*.5+dy,zb],dy===0?.18:.061,al,metal,true);
         for(let n=0;n<=4;n++)hoop(xx,y+height*.5*n/4+.53,mix(za,zb,n/4),.058,1.15,al)
       }
     }
     flag(x,height+2.04,0,3.6,2.01,-.35+i*.28);
     box(x,height+2.16,0,2.63,.24,3.75,linen,metal);
     wire([x,height-.83,-1.2],[0,height-.411,-1.2],.043,black,.414)
   }
   b.finish()
 }
}

function buildViaduct(kit){
 const {track,site,pi,range,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper}=kit;
 const b=track('Estrada de Pedra Branca / bridge',1406,0,0,0,580,true);
 const {box,hoop,oval,sign,beam,wire}=b;
 const height=9.36,len=62,width=20;
 box(0,height-.63,0,len,1.23,width,0xbeb6a5,cement);
 box(0,height+.05,0,len,.109,width-.09,0x484743,damper);
 for(const k of [-1,1]){
   const z=k*(width*.5-.16);
   box(0,height+.44,z,len,.767,.398,sand,cement);
   box(0,height-.44,z+k*.26,len,.286,.162,linen);
   for(let x=-29;x<30;x+=3.08)hoop(x,height+1.383,z,.081,1.141,al);
   for(let j=0;j<4;j++)box(0,height+1+j*.305,z,len,.065,.078,al,metal);
   for(let j=-3;j<=3;j++){
     box(j*8.4,height-.21,z+k*.364,8.27,1.673,.156,iron,metal);
     sign(j===0?'tunnel':Math.abs(j)===1?'serra':'vale',j*8.4,height-.207,z+k*.461,8.177,1.574,k<0?pi:0);
   }
   for(let x=-24;x<=24;x+=12)box(x,height+.116,k*4,6,.015,.121,linen);
   box(0,height+.118,k*.165,len,.016,.106,ochre);
   for(let j=-1;j<=1;j++){
     const x=j*23;
     hoop(x,height+3.5,z,.133,6.991,iron);
     beam([x,height+6.914,z],[x,height+7.42,z-k*1.34],.121,al);
     box(x,height+7.45,z-k*1.56,.532,.181,.892,iron);
     box(x,height+7.335,z-k*1.56,.457,.053,.71,0xffdb97,lamp)
   }
   for(let j=-1;j<=1;j++){
     const h=7.56+j*.36;
     box(k*11.48,h,0,.153,.154,width,iron,metal);
     for(let i=-9;i<10;i+=3)box(k*11.51,h,i,.24,.231,.13,al,metal)
   }
   const x=k*14.31;
   box(x,2.855,0,3.6,9.88,width+.26,0xaa9e8b,cement);
   box(x,7.562,0,4.3,1.131,width+.72,sand,cement);
   for(let j=0;j<6;j++){
     const z=-9.37+3.753*j;
     box(k*12.474,3.32,z,.191,8.07,.251,0x827a6b,cement);
     box(k*12.28,2.91,z,.226,.142,.421,ochre);
     box(k*12.28,3.32,z,.221,.16,.425,black);
     hoop(k*12.1,4.11,z,.126,7.67,iron);
   }
   box(k*12.465,3.39,0,.183,.44,width,ochre);
   for(const e of [-1,1]){
     // Retaining wings overlap the carved rock. Flared entries protect apex sightlines.
     const low=b.altitude(k*20,e*16);
     box(k*17.36,3.21,e*12.03,10.54,9.82,1.87,0xb0a38f,cement,k*e*-.423);
     box(k*17.36,8.08,e*12.03,10.91,.343,2.13,linen,cement,k*e*-.423);
     box(k*18.65,4.32,e*10.06,7.66,9.29,1.12,sand,cement);
     if(low<6)box(k*24.1,(4.22+low)*.5,e*8.91,10.84,10.21-low,3.02,0x847c70,cement);
     box(k*12.86,3.398,e*10.252,.56,6.04,.189,black);
     for(let j=0;j<6;j++)box(k*12.86,.824+j*.972,e*10.367,.561,.487,.041,ochre)
   }
   box(k*23,1.04,0,14,14.6,width,0x967f68,cement);
   // Paired linear sodium fixtures run underneath the bridge girders.
   for(let i=-8;i<=8;i+=4){
     const x=k*5.59;
     box(x,6.88,i,.526,.243,2.47,iron,metal);
     box(x,6.733,i,.361,.069,2.344,0xffcd79,lamp);
     for(let j of [-1,1]){
       box(x+.222*j,6.782,i,.041,.133,2.42,al,metal);
       hoop(x,7.365,i+j*.907,.064,.92,al)
     }
   }
   // Small rectangular under-deck service access doors.
   box(k*12.32,1.42,0,.113,2.72,1.811,0x355d56);
   box(k*12.19,2.741,0,.134,.12,2.13,linen);
   box(k*12.139,2.196,0,.107,.214,.773,0x97f6bd,lamp);
   for(let j of [-1,1])box(k*12.227,1.36,.956*j,.166,2.78,.13,al,metal);
   wire([x,6.992,-9.94],[x,7.283,9.93],.042,black,.493)
 }
 for(let j=-4;j<=4;j++){
    box(0,7.688,j*2.14,26.31,.89,.616,0xa9a291,cement);
    box(0,7.207,j*2.14,26.31,.179,1.179,0xbeb7ac,cement);
    for(let x of [-9.3,-8.96,9.11,8.81])hoop(x,7.008,j*2.14,.191,2.33,iron,metal,2)
 }
 // Glazed maintenance hut on the bridge, with rooftop repeater.
 box(17.65,10.859,-4.8,4.12,3.11,3.664,linen,cement);
 box(17.65,11.35,-4.8,4.25,1.24,3.798,0x46575a,pane);
 box(17.65,12.48,-4.8,4.57,.274,4.22,green);
 for(let i=-2;i<=2;i++)box(17.65+i*.969,11.35,-2.876,.061,1.413,.084,al,metal);
 hoop(17.61,14,-4.92,.065,4.3,al);
 b.finish()
}
