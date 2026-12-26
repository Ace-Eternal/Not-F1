// Track operations. Small articulated figures have a helmet, ear defenders,
// flexed elbows, shoes and separately shaded overalls. Dimensions are metres.
function raceWeekend(kit){
 const {site,track,whole,R,range,pick,pi,tau,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper}=kit;
 const safety=0xf16b28,white=0xede9e1,night=0x223341;
 function official(b,x,y,z,coat=safety,kneel=false){
   const {box,hoop,oval,beam}=b,skin=pick([0xaa6b49,0xba7d5d,0xd3a680,0x8b5940,0xba7652]);
   const h=kneel?.557:.959;
   oval(x,y+h+.207,z,.423,.644,.324,coat,damper);
   box(x,y+h+.351,z,.438,.212,.271,coat,damper);
   box(x,y+h+.416,z+.142,.416,.053,.014,linen,damper);
   hoop(x,y+h+.472,z,.176,.207,skin,damper);
   oval(x,y+h+.619,z+.032,.246,.323,.246,skin,damper);
   oval(x,y+h+.723,z,.29,.213,.318,white);
   box(x,y+h+.674,z+.118,.249,.074,.098,0x1b3038,pane);
   box(x,y+h+.744,z+.147,.248,.023,.166,coat);
   hoop(x,y+h-.011,z,.371,.095,iron,damper);
   box(x,y+h,z+.184,.129,.059,.035,al,metal);
   for(let s of [-1,1]){
     const k=x+.126*s;
     hoop(x+.126*s,y+h+.632,z,.149,.082,black,damper,1,true);
     hoop(x+.168*s,y+h+.632,z,.118,.036,ochre,metal,1,true);
     const elbow=[x+s*.274,y+h+.137,z+.077],hand=[x+s*.198,y+h+(kneel?.429:.257),z+.311];
     beam([x+.192*s,y+h+.411,z],elbow,.134,coat,damper);
     oval(...elbow,.141,.145,.141,coat,damper);
     beam(elbow,hand,.106,coat,damper);
     oval(...hand,.094,.077,.136,black,damper);
     const knee=[k,y+.497,z+(kneel?.344:.07)],boot=[k,y+.106,z+(kneel?.397:.052)];
     beam([k,y+h,z],knee,.154,coat,damper);
     beam(knee,boot,.123,coat,damper);
     hoop(k,y+.228,z+(kneel?.377:.067),.127,.076,linen,damper);
     oval(boot[0],y+.074,boot[2]+.074,.154,.167,.287,black,damper)
   }
   beam([x-.158,y+h+.586,z+.046],[x-.058,y+h+.531,z+.191],.012,iron);
   oval(x-.059,y+h+.533,z+.18,.052,.049,.074,black)
 }
 for(const [i,z] of [53,34,15,-13,-32,-51,-70,-89].entries()){
   const badge=['vento','aurora','serra','vale','radio'][i%5],tone=[green,0xb48a36,red,iron,blue][i%5];
   const b=site('Muro dos boxes / '+i,8.439,0,z,-pi*.5,315);
   const {box,hoop,oval,wire,sign,beam}=b;
   box(0,.062,0,9.46,.285,1.472,0xa6a096,cement);
   box(0,.454,-.726,9.49,1.108,.123,0x978c72,cement);
   box(0,1.12,.508,9.36,.097,.503,iron);
   box(0,2.632,0,9.767,.169,1.897,0xe0ddd0,metal);
   box(0,2.578,.967,9.858,.542,.098,tone);
   box(0,2.504,-.632,9.747,.258,.382,tone,metal);
   for(let j of [-1,1]){
     sign(badge,j*2.434,2.561,1.031,4.81,.504);
     box(j*4.624,1.294,0,.076,2.64,1.54,tone);
     box(j*4.684,1.526,0,.023,1.315,1.431,0x344849,pane);
     hoop(j*3.617,3.36,-.151,.044,1.641,iron);
     oval(j*3.617,4.251,-.151,.083,.173,.093,black);
     for(const u of [-1,1])beam([j*4.347,.2,u*.61],[j*4.347,2.619,u*.61],.072,al)
   }
   for(let j=-3;j<=3;j++){
     const xx=j*1.214;
     if(R()>.217)official(b,xx,.224,-.193,i===3?linen:tone,true);
     box(xx,.481,-.253,.504,.382,.469,black,damper);
     box(xx,.925,-.477,.463,.62,.109,black,damper);
     box(xx,1.441,.401,.553,.382,.097,black);
     box(xx,1.421,.458,.449,.263,.04,iron);
     sign('timing',xx,1.449,.486,.443,.231);
     hoop(xx,1.229,.393,.052,.349,al);
     wire([xx-.168,1.42,.419],[xx-.278,1.16,.456],.015,black,.1,5);
     box(xx,2.462,.13,.893,.048,.076,0xffe9c7,lamp);
   }
   b.finish()
 }
 // Tapered pit-lane divider. The collision profile in contacts() uses the same edges.
 const barrier=site('Via dos boxes / divider',0,0,0,0,352);
 for(let j=-62;j<99;j+=2){
    const half=pitExtension(j+1);
    if(half<.013)continue;
    barrier.box(7.753+half*.5,.393,-j-1,half,.805,2.008,0xaaa18c,cement);
    barrier.box(7.753+half,.701,-j-1,.038,.164,2.009,j%4?red:linen);
 }
 barrier.finish()
 function utility(b,type,paint){
   const {box,hoop,oval,beam,sign,wire}=b;
   const rescue=type==='resgate',media=type==='track',camper=type==='camper';
   const base=rescue?0xd4412c:media?blue:paint;
   const accent=camper?0xde774a:rescue?red:0xc5d0d5;
   box(0,.467,0,5.57,.26,1.81,0x262829,damper);
   box(-.682,1.648,0,4.119,2.257,2.156,linen);
   box(1.868,1.003,0,1.946,1.173,2.045,base);
   box(1.593,1.968,0,1.552,.961,2.041,0x27393d,pane);
   box(1.502,2.449,0,1.856,.168,2.119,linen);
   box(2.477,1.633,0,.081,1.551,2.047,0x2a383f,pane,0,0,.304);
   box(2.717,1.361,0,.38,.237,1.997,base);
   box(2.852,1.088,0,.091,.367,.912,iron);
   box(2.971,.649,0,.162,.233,2.043,black,damper);
   for(let k=0;k<4;k++)box(2.903,.928+k*.087,0,.036,.042,.871,al,metal);
   for(let s of [-1,1]){
     box(2.961,1.159,s*.781,.12,.241,.414,0xe7d5a5,pane);
     box(2.969,1.17,s*.997,.067,.19,.076,ochre);
     box(-2.786,.88,s*.905,.085,.37,.217,red);
     box(-2.775,1.92,.509*s,.063,1.656,.976,sand);
     box(-2.828,2.09,.534*s,.062,.553,.731,0x3a4848,pane);
     box(-.686,1.402,s*1.089,4.07,.347,.044,base);
     box(-.68,1.052,s*1.092,4.07,.072,.044,accent);
     box(1.547,1.197,s*1.034,1.295,.516,.063,linen);
     box(1.022,1.289,s*1.069,.174,.078,.062,black);
     box(2.421,1.973,s*1.031,.092,1.008,.09,linen,metal,0,0,.275);
     box(1.013,1.93,s*1.062,.111,.961,.079,linen);
     beam([2.273,1.595,s*1.024],[2.209,1.737,s*1.258],.055,black);
     box(2.218,1.867,s*1.235,.114,.296,.196,iron);
     if(camper){
       box(-.705,2.069,s*1.084,3.666,.71,.085,0x48565c,pane);
       for(let i=0;i<5;i++)box(-2.5+.91*i,2.045,s*1.151,.074,.754,.078,linen)
     }else sign(type,-.644,2.045,s*1.119,3.557,.863,s<0?pi:0);
     for(const x of [-1.806,1.924]){
       hoop(x,.405,1.031*s,.852,.245,black,damper,2,true);
       hoop(x,.405,1.177*s,.539,.075,al,metal,2,true);
       hoop(x,.405,1.223*s,.255,.061,iron,metal,2,true);
       for(let k=0;k<6;k++)hoop(x+.186*Math.cos(k*tau/6),.405+.186*Math.sin(k*tau/6),1.223*s,.047,.058,black,metal,2)
     }
   }
   if(rescue){
     box(1.685,2.627,0,.419,.159,1.757,iron);
     for(let s of [-1,1])box(1.685,2.771,s*.507,.42,.187,.752,0xbb2421);
     for(let s of [-1,1]){
       box(1.521,1.192,1.069*s,.367,.104,.067,red);box(1.521,1.192,1.071*s,.115,.356,.062,red)
     }
   }else if(media){
     hoop(-1.607,3.426,0,.177,1.559,al);
     oval(-1.547,4.031,0,1.89,.284,1.986,0xd8d6c9,metal,0,.51,.31);
     beam([-1.801,4.142,.916],[-1.649,5.004,.416],.043,iron);
     hoop(-1.649,5.028,.446,.194,.229,0x2f3538);
     hoop(.535,4.518,0,.05,3.844,black);
   }else{
     box(-1.076,2.898,0,1.441,.256,1.157,linen);
     for(let i=0;i<5;i++)box(-1.51+.22*i,3.037,0,.087,.073,1.11,iron)
   }
 }
 for(let [s,side,d,kind] of supportArea){
    const b=track(kind+' / '+s,s,d*side,-side*pi*.5,.27,329,true);
    const {box,hoop,beam,oval,flag}=b;
    box(0,-.591,0,11.8,1.142,5.614,0x8a8575,cement);
    for(let along of [-1,1]){
      box(0,.004,along*2.668,11.4,.008,.079,linen);
      box(5.662*along,.004,0,.079,.008,5.39,linen);
      for(let j=0;j<6;j++)
        box(5.365*along,.014,-2.07+.827*j,.812,.009,.112,ochre,enamel,.73);
    }
    for(let j=0;j<4;j++){
      box(-4.17+j*2.803,.158,-2.672,2.77,.281,.198,sand,cement);
      box(-4.17+j*2.803,.307,-2.672,1.07,.023,.212,ochre)
    }
    box(0,-.035,0,11.8,.067,5.604,0x817e71);
    utility(b,kind,0x30486f);
    official(b,3.794,0,1.116,kind==='resgate'?linen:safety);
    official(b,4.665,0,1.27,kind==='track'?blue:safety);
    for(let k=0;k<3;k++){
      let x=-3.975+k*.958;
      hoop(x,.317,2,.178,.513,0xef5c22);hoop(x,.317,2,.183,.143,linen);
      box(x,.045,2,.342,.092,.342,black)
    }
    if(kind==='track'){
      for(let k of [-1,1])beam([3.821,1.382,1.795],[3.821+k*.48,.042,2.149],.047,al);
      beam([3.821,1.382,1.795],[3.992,.019,1.115],.052,al);
      box(3.821,1.61,1.796,.293,.333,.602,iron);
      hoop(3.83,1.614,2.114,.214,.289,black,damper,2,true);
      oval(3.83,1.614,2.265,.178,.171,.057,blue,pane)
    }
    b.finish()
 }
 for(let i=0;i<10;i++){
    let x=32.61+(i%2)*1.7,z=39-i*14.38;
    const b=site('Oficina móvel '+i,x,.023,z,-pi/2,381);
    utility(b,i<2?'track':i<6?'visita':'camper',pick([green,red,blue,ochre]));b.finish()
 }
 buildDepot(kit,official)
}
