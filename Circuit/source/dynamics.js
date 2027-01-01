// AMR26 沿用原模型原点，游戏局部 +Z 指向车尾。胎面宽取自轮胎网格，单位米。
const amr26Contact={x:.7367,z:1.919903,r:.3542,width:.401605,
  front:{x:.777,z:-1.479064,r:.35415,width:.315245},offset:.016618};
function makePhysics(sport=false,formula=false,demo=false,w11=false,rb20=false,mp421=false,race=false,x01=false,custom=''){
  const w17=custom==='w17';
  const mac26=custom==='mac26';
  const w14=custom==='w14'&&!rb20;
  const rb14=custom==='rb14'||custom==='rb14d';
  const rb22=custom==='rb22';
  const amr26=custom==='amr26';
  const sf26=custom==='sf26';
  // r26 is the shared 2026 power unit switch. sf26 identifies the Ferrari.
  const r26=amr26||sf26||w17||rb22||mac26||custom==='r26'||custom==='r26-27';
  const hybrid=w11||rb20||w14||rb14||r26;
  sport=sport||formula;
  const baseRPM=x01?3950:mp421?4350:formula?3800:940;
  const L=trackLength, N=Math.ceil(L/24), spacing=L/N, gates=new Float64Array(N+1);
  const recordKey='vale-dourado.1997.'+Math.round(L)+'.v2'+(custom?'.'+custom:x01?'.x01':mp421?'.mp421':rb20?'.rb20':w11?'.w11':formula?'.f97':sport?'.aurora':'');
  let reference=null, elapsed=0, next=1, progress=0;
  try {
    const value=!race && !demo && JSON.parse(localStorage.getItem(recordKey));
    if(Array.isArray(value) && value.length===N+1 && value[0]===0 &&
      value.every((t,i)=>Number.isFinite(t)&&(!i||t>value[i-1]))) reference=value;
  } catch(e){}
  const p={
    sport,formula,w11,rb20,mp421,hybrid,w14,x01,rb14,r26,mac26,rb22,w17,sf26,amr26,steeringMode:1,x:0,y:0,z:22.5,yaw:0,speed:0,lateral:0,yawRate:0,
    rpm:baseRPM,gear:1,steer:0,brake:0,throttle:0,handbrake:0,shifting:0,
    pitch:0,roll:0,heave:0,slope:0,bank:0,
    slip:0,wheelspin:0,impact:0,s:L-22.5,d:0,wet:0,surface:'road',
    lap:1,lapTime:0,best:reference?reference[N]:0,delta:0,lastLap:0,finishAge:999,
    lastDelta:0,personalBest:false,checkpoint:0,checkpointCount:N,
    started:false,timing:false,wrongWay:false,pit:pitState()
  };
  // Shaft torque in N m at 500 rpm intervals. The coupe peaks at
  // 290 N m × 7000 rpm (213 kW) and transmits its torque to the rear.
  // F97 free-breathing V10. Its 15,750 rpm torque is 334.55 N m,
  // yielding 552 kW. The six ratios keep the engine above 11,500 rpm.
  // W11 launch specification. Dimensions, tyre centres and aero coefficients
  // are estimates; the power and ratio curves are tuned for this circuit.
  if(hybrid)Object.assign(p,{das:0,drs:0,drsReady:false,energy:4,boost:0,harvest:0,deployed:0,recovered:0});
  // RB20, 2024 launch. Chassis sizes follow the visual model. Power,
  // gearbox, load sensitivity and drag are game calibration values.
  // MP4-21 • seven speeds, naturally aspirated V8. The crankshaft
  // torque samples and final drive are game parameters, not telemetry.
  // X-01. 3.0 L twin-turbo V10 (1006 kW) drives the rear axle.
  // The independent 336 kW motor drives the front axle through shifts.
  if(x01)Object.assign(p,{energy:6,heat:32,boost:0,harvest:0,fan:.38,wing:0,mode:0,thermalCut:false});
  // Both Audi trims share one simulation calibration; axle positions come
  // from the two Studio rigs. Torque, drag and hybrid control are game values.
  // RB14 · TAG Heuer 2018. The model origin is the axle midpoint.
  // Static load and yaw moments use the estimated mass centre 142 mm aft.
  // Both entries use one calibration. See RB14/game/README.md for sources.
  const chassis=rb14?{
    mass:733,wheelbase:3.55,front:1.775,halfTrack:.8225,frontTrack:1.695,rearTrack:1.595,cgAft:.142,
    inertia:1205,wheelRadius:.335,halfLength:2.58546,halfWidth:.8924,radius:.108,centreOffset:.255346,
    finalDrive:4.15,limitRPM:15000,
    ratios:[4.47,3.61,2.92,2.36,1.98,1.684,1.47,1.306,1.112],
    torque:[44,59,81,110,145,181,216,259,305,337,361,378,396,413,429,
      441,454,466,476,485,492,477,457.5,437,417,396,372,344,312,280],
    gripF:149000,gripR:182500,airDrag:.819,brakeAccel:47.85
  }:w14?{
    mass:798,wheelbase:3.5904123,halfTrack:.8248169,front:1.9956338,inertia:1330,wheelRadius:.3601224,
    halfLength:2.644926,halfWidth:.938006,radius:.111,finalDrive:4.42,limitRPM:15000,
    ratios:[4.52,3.89,3.045,2.448,2.044,1.735,1.481,1.253,1.068],
    torque:[52,67,94,126,159,194,241,297,342,378,398,424,445,462,478,491,505,520,532,547,548,535,523,505,480,456,431,401,368,329],
    gripF:153700,gripR:191000,airDrag:.789,brakeAccel:49.35
  }:r26?{
    mass:768,wheelbase:sf26?3.532977:3.4,halfTrack:sf26?.781847:rb22?.7635:.783,front:sf26?1.521979:1.70,inertia:sf26?1282:1188,wheelRadius:sf26?.35763:.354,
    halfLength:sf26?2.653:rb22?2.589:custom==='r26' ? 2.58 : 2.596,halfWidth:sf26?.870:rb22?.834:.84,radius:.11,finalDrive:4.36,limitRPM:15000,
    ratios:[4.6,3.95,3.07,2.47,2.06,1.76,1.51,1.285,1.074],
    torque:[43,56,74,93,122,147,173,191,217,244,259,278,298,311,326,341,349,358,361,363,361,352,338,322,306,284,265,242,217,198],
    gripF:150500,gripR:184000,airDrag:.687,brakeAccel:48.8
  }:x01?{
    mass:780,wheelbase:3.04,halfTrack:.84584,front:1.55,inertia:1080,wheelRadius:.336,
    halfLength:2.249,halfWidth:.928,radius:.108,finalDrive:4.42,limitRPM:17000,
    ratios:[4.7,4.14,3.08,2.40,1.93,1.60,1.36,1.163,1.0],
    torque:[65,86,112,150,185,222,258,302,354,393,435,474,518,551,589,611,
      627,643,660,677,691,699,702,707,711,705,695,680,661,640,619,600,540,430],
    gripF:175000,gripR:208000,airDrag:.974,brakeAccel:58
  }:mp421?{
    mass:605,wheelbase:3.16,halfTrack:.71675,front:1.68,inertia:902,wheelRadius:.33,
    halfLength:2.247,halfWidth:.795,radius:.106,finalDrive:5.6,limitRPM:19500,
    ratios:[4.55,3.46,2.634,2.124,1.803,1.573,1.385,1.223],
    torque:[37,48,55,65,79,93,119,132,144,151,163,171,179,186,195,202,
      210,218,229,237,243,247,251,256,262,269,277,283,289,294,300,304,306,
      304,301,296,288,278,248],
    gripF:119000,gripR:144000,airDrag:.659,brakeAccel:45.5
  }:rb20?{
    mass:798,wheelbase:3.6,halfTrack:.82125,front:1.9,inertia:1327,wheelRadius:.36,
    halfLength:2.638,halfWidth:.893,radius:.111,finalDrive:4.45,limitRPM:15000,
    ratios:[4.57,3.86,3.02,2.421,2.030,1.722,1.478,1.244,1.058],
    torque:[53,68,95,127,159,197,249,303,348,382,401,426,451,468,482,494,512,526,538,552,551,541,526,508,482,461,434,405,372,331],
    gripF:155000,gripR:194000,airDrag:.782,brakeAccel:49.7
  }:w11?{
    mass:746,wheelbase:3.726,halfTrack:.82,front:2.0,inertia:1265,wheelRadius:.335,
    halfLength:2.66,halfWidth:.89,radius:.112,finalDrive:4.2,limitRPM:15000,
    ratios:[4.6,3.76,2.965,2.388,2.012,1.71,1.464,1.242,1.066],
    torque:[55,68,92,124,153,191,246,294,343,373,391,411,432,448,466,485,506,520,533,541,540,525,505,489,464,441,413,393,363,327],
    gripF:148000,gripR:181000,airDrag:.814,brakeAccel:49
  }:formula?{
    mass:605,wheelbase:2.96,halfTrack:.81,front:1.60,inertia:835,wheelRadius:.326,
    halfLength:2.16,halfWidth:.887,radius:.12,finalDrive:5,limitRPM:17000,
    ratios:[4.8,3.71,2.61,2.065,1.70,1.428,1.192],
    torque:[45,55,66,84,104,131,151,171,183,193,207,221,232,244,255,266,280,
      291,301,309,317,325,332,339,345,350,353,355,353,348,339.8,329.3,311,275],
    gripF:111000,gripR:139000,airDrag:.645,brakeAccel:43
  }:sport?{
    mass:1260,wheelbase:2.52,halfTrack:.783,front:1.31,inertia:1640,wheelRadius:.321,
    halfLength:2.04,halfWidth:.823,radius:.14,finalDrive:3.82,limitRPM:7700,
    ratios:[3.44,3.38,2.18,1.61,1.25,1.018,.85],
    torque:[135,175,209,233,250,262,275,294,309,318,320,316,305,290,260,218],
    gripF:129000,gripR:156000,airDrag:.425,brakeAccel:11.9
  }:{
    mass:850,wheelbase:2.36,halfTrack:.714,front:.955,inertia:974,wheelRadius:.284,
    halfLength:1.72,halfWidth:.765,radius:.115,finalDrive:4.16,limitRPM:7500,
    ratios:[3.28,3.52,2.04,1.365,1.025,.815],
    torque:[62,80,94,105,113,116,116,115,113,111,108,100,91,72,42],
    gripF:79800,gripR:69600,airDrag:.427,brakeAccel:9.18
  };
  if(w17)Object.assign(chassis,{wheelbase:3.400229575,halfTrack:.757712693,front:1.615315923,halfLength:2.585,halfWidth:.849});
  if(mac26)Object.assign(chassis,{wheelbase:3.400071,halfTrack:.7533505,front:1.7000355,halfLength:2.613053,halfWidth:.855496});
  // 圆角碰撞盒的包络以实测长宽为准，窄边和长边各扣掉一次圆角半径。
  if(amr26)Object.assign(chassis,{
    wheelbase:amr26Contact.z-amr26Contact.front.z,front:-amr26Contact.front.z,
    halfTrack:(amr26Contact.x+amr26Contact.front.x)/2,wheelRadius:amr26Contact.r,
    halfLength:2.715648-chassis.radius,halfWidth:.958187-chassis.radius
  });
  const {mass,wheelbase,halfTrack,front,inertia,wheelRadius,halfLength,halfWidth,radius,
    finalDrive,limitRPM,ratios,torque,gripF,gripR,airDrag,brakeAccel}=chassis;
  const rear=wheelbase-front,g=9.81;
  const ease=(k,h)=>1-Math.exp(-k*h);
  let safe=L-22.5,safeD=0,safeProgress=-22.5,safeLap=1,slowTime=0,lockout=0,reverseTime=0;
  let pitchV=0,rollV=0,heaveV=0,ax=0,ay=0,phase=0,prevSlope=0,prevBank=0;
  const wrap=s=>s-Math.floor(s/L)*L;
  // Contact profile corresponding to the raised kerbs, grass and gravel
  // ribbons. Four separate footprint samples give suspension and axle tilt.
  function shoulder(s,d){
    const ad=Math.abs(d);
    if(ad<6.04||d>13.8&&inGarage(relative(s)))return 0;
    const q=sample(s),pit=pitBlend(s);
    const paved=d>=-6.42&&d<=6.43+9.56*pit;
    let level=0;
    if(!paved){
      const fill=clamp((limit(s,Math.sign(d))-11.36)*6,0,1)*(1-pit);
      const soil=ground(q.x+q.rx*d,q.z+q.rz*d)-roadY(s,d);
      level=Math.max(-.13+.12*fill,clamp(soil,-.12,.08));
      level*=smooth(6.42,6.85,ad);
    }
    if(ad>=6.96)return level;
    const r=smooth(.002,.0045,Math.abs(q.k))*(1-pit);
    const a=-.1+.106*r,b=-.085+.14*r,c=-.1+.136*r;
    const curb=ad<6.31?mix(a,b,(ad-6.04)/.27):ad<6.81?mix(b,c,(ad-6.31)/.5):mix(c,-.1,(ad-6.81)/.15);
    return Math.max(level,curb);
  }
  function attitude(q){
    const sin=Math.sin(p.yaw),cos=Math.cos(p.yaw);
    const along=q.tx*sin-q.tz*cos, across=q.rx*sin-q.rz*cos;
    p.slope=q.slope*along+q.bank*across;
    p.bank=q.bank*along-q.slope*across;
    p.y=roadY(p.s,p.d); p.wet=clamp(wetness(p.s,p.d),0,1); p.surface=surfaceAt(p.s,p.d);
    if(Math.abs(p.d)>(formula?4.23:sport?4.55:4.65)){
      if(mac26){
        const at=(dist,x)=>shoulder(p.s+dist*along+x*across,p.d+dist*across-x*along);
        const fl=at(front,.772688),fr=at(front,-.772688),rl=at(-rear,.734013),rr=at(-rear,-.734013);
        p.y+=(fl+fr+rl+rr)*.25;
        p.slope+=(fl+fr-rl-rr)/(2*wheelbase);
        p.bank+=.25*((fr-fl)/.772688+(rr-rl)/.734013);
        return
      }
      if(w14){
        const at=(dist,x)=>shoulder(p.s+dist*along+x*across,p.d+dist*across-x*along);
        const fl=at(front,.8367273),fr=at(front,-.8367227),rl=at(-rear,.8129095),rr=at(-rear,-.8129081);
        p.y+=(fl+fr+rl+rr)*.25;
        p.slope+=(fl+fr-rl-rr)/(2*wheelbase);
        p.bank+=.25*((fr-fl)/.836725+(rr-rl)/.8129088);
        return
      }
      const f=formula?front:wheelbase*.5,r=formula?rear:f;
      const ft=amr26?amr26Contact.front.x:rb14?chassis.frontTrack*.5:w17?.778849403:halfTrack,rt=amr26?amr26Contact.x:rb14?chassis.rearTrack*.5:w17?.736575983:halfTrack;
      const a=f*along,b=ft*along,c=f*across,e=ft*across;
      const fl=shoulder(p.s+a+e,p.d+c-b),fr=shoulder(p.s+a-e,p.d+c+b);
      const rl=shoulder(p.s-r*along+rt*across,p.d-r*across-rt*along),rr=shoulder(p.s-r*along-rt*across,p.d-r*across+rt*along);
      p.y+=(fl+fr+rl+rr)*.25;
      p.slope+=(fl+fr-rl-rr)/(2*wheelbase);
      p.bank+=amr26||rb14?.25*((fr-fl)/ft+(rr-rl)/rt):(fr+rr-fl-rl)/(4*halfTrack);
    }
  }
  attitude(sample(p.s));
  function pitRequest(){
    if(demo)return;
    if(!p.started){
      // Only a standing start can be relocated. A live lap never teleports.
      const practice=!p.pit.practice;
      p.pit=pitState();p.pit.practice=p.pit.request=practice;
      safeProgress=practice?PIT.preview:-22.5;
      safe=wrap(safeProgress);safeD=practice?pitPath(PIT.preview):0;
      reset()
    }else{
      const a=p.pit;
      a.request=!a.request;a.manual=!a.request;
      if(!a.request)a.guiding=false
    }
  }
  function reset(){
    // Recover to the last settled, forward-facing location. The clock keeps
    // running, and recovery cannot award intermediate timing gates.
    const q=sample(safe);
    if(p.timing)progress=safeProgress-(p.lap-safeLap)*L;
    Object.assign(p,{x:q.x+q.rx*safeD,z:q.z+q.rz*safeD,yaw:Math.atan2(q.tx,-q.tz),s:safe,d:safeD,
      speed:0,lateral:0,yawRate:0,gear:1,steer:0,brake:0,throttle:0,
      handbrake:0,shifting:0,pitch:0,roll:0,heave:0,rpm:baseRPM,slip:0,wheelspin:0,impact:0,wrongWay:false});
    if(hybrid)Object.assign(p,{das:0,drs:0,drsReady:false,boost:0,harvest:0});
    if(x01)Object.assign(p,{boost:0,harvest:0,fan:.38,wing:0,mode:0});
    if(!p.pit.done)p.pit.service=0;
    p.pit.guiding=false;
    slowTime=lockout=reverseTime=pitchV=rollV=heaveV=ax=ay=0;
    attitude(q);prevSlope=p.slope;prevBank=p.bank;
  }
  function clock(ds,dt){
    p.finishAge+=dt;
    if(!p.timing){
      if(ds<=0 || p.s>ds+1e-5) return;
      if(hybrid)p.deployed=p.recovered=0;
      p.timing=true; progress=p.s;elapsed=dt*p.s/ds;
    }else{
      elapsed+=dt;progress+=ds;
      if(ds>0 && progress>=spacing*next){
        const after=clamp((progress-spacing*next)*dt/ds,0,dt);
        gates[next]=elapsed-after;
        if(next===N){
          p.lastLap=gates[N];p.lastDelta=p.best?p.lastLap-p.best:0;
          p.personalBest=!p.best||p.lastLap<p.best;
          if(p.personalBest){
            reference=Array.from(gates);p.best=p.lastLap;
            if(!demo)try{localStorage.setItem(recordKey,JSON.stringify(reference));}catch(e){}
          }
          if(hybrid)p.deployed=p.recovered=0;
          ++p.lap;p.finishAge=0;next=1;progress-=L;elapsed=after;
        }else next++;
      }
    }
    p.checkpoint=next-1;p.lapTime=elapsed;
    if(reference){
      const f=clamp(progress/spacing,0,N-1e-6),i=Math.floor(f);
      p.delta=elapsed-(reference[i]+(reference[i+1]-reference[i])*(f-i));
    }
  }
  // One-sided impulse against a rail, a concrete wall or a rounded pit nose.
  // ns,nd are the components of the inward normal in the local track frame.
  let vx=0,vz=0;
  function hit(q,ns,nd,gap,dt){
    const nx=q.tx*ns+q.rx*nd,nz=q.tz*ns+q.rz*nd;
    const sn=Math.sin(p.yaw),cs=Math.cos(p.yaw),f=sn*nx-cs*nz,r=cs*nx+sn*nz;
    const overlap=halfLength*Math.abs(f)+halfWidth*Math.abs(r)+radius-gap-(amr26?amr26Contact.offset*f:rb14?chassis.centreOffset*f:w14?.5155455*f:r26?(sf26?.025:mac26?.273429:w17?.169:rb22?.2395:custom==='r26'?.24:.256)*f:x01?.247*f:mp421?.323*f:rb20?.358*f:hybrid?.356*f:formula?.25*f:0);
    if(overlap<=0)return false;
    p.x+=nx*(overlap+.001);p.z+=nz*(overlap+.001);
    const approach=Math.max(0,-vx*nx-vz*nz);
    if(approach>.01){
      const loss=1-Math.min(.42,.017*approach+dt*1.25);
      vx=(vx+nx*approach)*loss+.12*nx*approach;
      vz=(vz+nz*approach)*loss+.12*nz*approach;
      p.impact=Math.max(p.impact,clamp((approach-.45)/9,0,1));
      const impulse=clamp(approach*.21,0,1);
      p.yawRate*=1-.58*impulse;
      // A glancing hit rotates the leading corner back out of the barrier.
      p.yawRate+=clamp(r*Math.sign(p.speed)*Math.min(.68,approach*.105),-.68,.68);
      rollV+=r*.67*impulse; pitchV+=f*.52*impulse;
    }
    return true
  }
  // SAT against the jambs: the car has a longitudinally offset centre and
  // rounded corners. The narrowest separating axis is also the impulse axis.
  // This lets the front wing enter before the centre crosses the threshold.
  function wallBox(q,h,t,d,lo,hi){
    const fs=Math.cos(p.yaw),fd=Math.sin(p.yaw);
    const mid=(lo+hi)*.5,extent=(hi-lo)*.5,across=6;
    const a=t-mid,b=d-PIT.facade-across;
    const offset=amr26?amr26Contact.offset:rb14?chassis.centreOffset:w14?.5155455:r26?(sf26?.025:mac26?.273429:w17?.169:rb22?.2395:custom==='r26'?.24:.256):x01?.247:mp421?.323:rb20?.358:hybrid?.356:formula?.25:0;
    let depth=Infinity,ns=0,nd=0,best=0;
    for(const [u,v] of [[1,0],[0,1],[fs,fd],[-fd,fs]]){
      const ax=fs*u+fd*v,side=fs*v-fd*u;
      const proj=a*u+b*v,bound=extent*Math.abs(u)+across*Math.abs(v);
      const margin=halfLength*Math.abs(ax)+halfWidth*Math.abs(side)+radius+bound-Math.abs(proj+offset*ax);
      if(margin<=0)return false;
      const sign=proj+offset*ax>=0?1:-1;
      if(margin<depth){depth=margin;ns=sign*u;nd=sign*v;best=sign*proj-bound}
    }
    return hit(q,ns,nd,best,h)
  }
  function contacts(h){
    const n=nearRoad(p.x,p.z),q=sample(n.s);
    const ss=n.s>L*.5?n.s-L:n.s;
    const side=n.d<0?-1:1,concrete=side<0&&ss>=-97&&ss<=125;
    const gap=limit(n.s,side)-Math.abs(n.d)-(concrete?.24:0);
    let touched=false;
    if(side>0&&ss> -80&&ss<110){
      if(n.d>PIT.facade-3.6){
        if(ss<PIT.start+4.2)touched=wallBox(q,h,ss,n.d,-90,PIT.start+PIT.jamb);
        if(ss>PIT.end-4.2)touched=wallBox(q,h,ss,n.d,PIT.end-PIT.jamb,120);
        if(n.d>PIT.back-3.6)touched=hit(q,0,-1,PIT.back-n.d,h)||touched;
      }
    }else if(gap<(hybrid?3.46:formula?2.86:sport?2.55:2.1)){
      const k=(limit(wrap(n.s+.6),side)-limit(wrap(n.s-.6),side))/1.2;
      const inv=1/Math.sqrt(1+k*k);
      hit(q,k*inv,-side*inv,gap*inv,h);touched=true;
    }
    if(ss>-83 && ss<113 && Math.abs(n.d-7.5)<pitExtension(ss)+(hybrid?3.75:formula?3.16:sport?2.82:2.4)){
      const a=ss-clamp(ss,-80,110),b=n.d-7.5,dist=Math.hypot(a,b);
      if(dist>1e-6){
        const extra=b>0?pitExtension(ss):0;
        const slope=extra?(pitExtension(ss+.25)-pitExtension(ss-.25))/.5:0;
        const scale=Math.hypot(1,slope);
        touched=hit(q,(a/dist-slope)/scale,b/(dist*scale),(dist-.24-extra)/scale,h)||touched
      }
    }
    const loc=touched?nearRoad(p.x,p.z):n;
    const ds=wrap(loc.s-p.s+L*.5)-L*.5;
    p.s=wrap(loc.s);p.d=loc.d;
    const road=touched?sample(p.s):q; attitude(road);
    p.speed=Math.sin(p.yaw)*vx-Math.cos(p.yaw)*vz;
    p.lateral=Math.cos(p.yaw)*vx+Math.sin(p.yaw)*vz;
    const alignment=Math.sin(p.yaw)*road.tx-Math.cos(p.yaw)*road.tz;
    if((alignment<-.25&&Math.abs(p.speed)>1.7)||(ds<-.009&&p.speed<-1.5))reverseTime+=h;
    else reverseTime=Math.max(0,reverseTime-3*h);
    p.wrongWay=reverseTime>.5;
    // A discontinuity in projection must never advance the lap.
    if(Math.abs(ds)>Math.max(1.8,Math.hypot(vx,vz)*h*3.5)){
      p.timing=false;next=1;elapsed=progress=p.lapTime=p.delta=p.checkpoint=0;
    } else if(!race)clock(ds,h);
    const pitSafe=p.d>9.95&&ss>-95&&ss<126 && p.d<garageEdge(ss)-1.2;
    if(!touched && (Math.abs(p.d)<5.3||pitSafe) && p.speed>2 && alignment>.8 &&
       p.slip<.55 && p.impact<.05 && ds>0 && !p.wrongWay){
      safe=p.s;safeD=pitSafe&&p.d>14.1&&ss>PIT.start+4&&ss<PIT.end-4?PIT.stall:pitSafe?PIT.lane:0;
      safeLap=p.lap;safeProgress=p.timing?progress:p.s-L;
    }
  }
  const driver=demo?makeDriver(p):null;
  function step(h,keys,control){
    const input=control??driver?.();
    const gas=input?input.gas>0:keys.has('KeyW')||keys.has('ArrowUp'),back=input?input.brake>0:keys.has('KeyS')||keys.has('ArrowDown');
    if(!p.started){
      phase+=h;p.rpm=baseRPM+(formula?56:14)*Math.sin(phase*5.4)+(formula?24:6)*Math.sin(phase*13.4);
      if(!gas){
        // Dry steering on the grid. Keep the automated start identical
        // and let live drivers check the rack travel before setting off.
        if(!driver){
          const input=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));
          const target=input*(amr26?17*Math.PI/180:rb14||sf26?Math.PI/10:w14?Math.PI/10:w17?Math.PI/10:formula?.474:.526);
          p.steer+=((mac26?input*Math.PI/10:target)-p.steer)*ease(input?4.85:8.55,h);
          if(!input&&Math.abs(p.steer)<.00002)p.steer=0
        }
        if(x01){
          const lift=keys.has('ShiftLeft')||keys.has('ShiftRight')||keys.has('DemoDRS');
          p.wing=clamp(p.wing+(lift?4:-6)*h,0,1);
          p.mode=lift?1:0;
        }
        if(hybrid){
          p.drs=clamp(p.drs+((!((w14||rb14)&&back)&&(keys.has('ShiftLeft')||keys.has('ShiftRight')||keys.has('DemoDRS')))?5:-8)*h,0,1);
          if(w11)p.das=clamp(p.das+((keys.has('KeyX')||keys.has('DemoDAS'))?3.7:-5.1)*h,0,1)
        }
        return
      }
      if(hybrid)p.das=p.drs=0;
      p.started=true;
    }
    const left=keys.has('KeyA')||keys.has('ArrowLeft'),right=keys.has('KeyD')||keys.has('ArrowRight');
    const u=p.speed,v=p.lateral,w=p.yawRate,U=Math.abs(u),absV=Math.abs(v);
    const paved=p.surface==='road',grass=p.surface==='grass';
    const hand=keys.has('Space');
    const pit=!driver?pitControls(p,h,wheelbase,rear,left||right):null;
    if(!control&&back&&!gas&&u<.22&&!hand&&!pit?.hold)slowTime+=h;else slowTime=0;
    if(slowTime>.32 && p.gear>0){p.gear=-1;p.shifting=.08;}
    if(gas && !back && u>-.22 && p.gear<0){p.gear=1;p.shifting=.08;}
    const rev=p.gear<0;
    const pedal=(!rev&&gas&&!back&&u>-.22||rev&&back&&!gas&&u<.22)&&!pit?.hold;
    const foot=(back&&!rev)||(gas&&rev)||(gas&&u<-.22)||(back&&u>.22);
    const braking=foot||pit?.brake>0;
    const cap=race&&!rev&&Number.isFinite(p.convoyCap)?clamp((p.convoyCap-u)*.75,0,1):1;
    p.throttle+=((input?.gas??(pedal?Math.min(cap,pit?.power??1):0))-p.throttle)*ease(formula?(pedal?17:24):pedal?11:16,h);
    p.brake+=((input?.brake??(foot?1:(pit?.brake??0)))-p.brake)*ease(braking?23:18,h);
    p.handbrake+=(Number(hand)-p.handbrake)*ease(hand?19:12,h);
    p.impact*=Math.exp(-6.5*h);
    const cmd=+right-+left;
    // Keyboard steering. Reverse the rack quickly across neutral, then
    // approach the new lock progressively so a quick correction stays precise.
    const fast=smooth(10,50,U),sensitivity=p.steeringMode-1;
    const lock=sport?.019+.50/(1+.0117*U*U):.95*(.026+.525/(1+.0125*U*U));
    const gain=1.14-.065*fast+sensitivity*(.112-.045*fast);
    // Above 80 km/h, ease off part of the speed-sensitive rack limit.
    // Use the same ramp on turn-in, reversal and release. Full help at 150.
    const high=smooth(80/3.6,150/3.6,U);
    // On the gentle setting ease the initial rack response but retain
    // enough steering lock to reach the aero-assisted tyre limit at speed.
    const formulaGain=1+sensitivity*(sensitivity<0?.045:.135);
    const rackRange=formula?(.019+.455/(1+.0072*U*U))*(1+.25*high)*formulaGain*(hybrid?1+.225*smooth(8,24,U):1):
      Math.min(.61,lock*gain*(1+high*(.45+.14*sensitivity)));
    const range=amr26?Math.min(17*Math.PI/180,rackRange):sf26||rb14?Math.min(Math.PI/10,rackRange):rackRange;
    const opposite=cmd*p.steer<0;
    const attack=(19.6-6.4*fast)*(1+.32*sensitivity);
    const response=cmd===0?23-3*fast+9*high:opposite?34-4*fast+17*high:attack*(1+.88*high);
    if(pit?.steer!=null)p.steer+=(clamp(pit.steer,-range,range)-p.steer)*ease(18,h);
    else if(input)p.steer+=(clamp(input.steer,-range,range)-p.steer)*ease(14,h);
    else p.steer+=(cmd*range-p.steer)*ease(formula?response*1.16*(sensitivity<0?1.21:1):response,h);
    if(w17)p.steer=clamp(p.steer,-Math.PI/10,Math.PI/10);
    if(mac26)p.steer=clamp(p.steer,-Math.PI/10,Math.PI/10);
    if(w14)p.steer=clamp(p.steer,-Math.PI/10,Math.PI/10);
    if(!cmd&&Math.abs(p.steer)<.00002)p.steer=0;
    let ratio=ratios[Math.max(0,p.gear)]*finalDrive;
    const wheelRPM=U*9.549296586/wheelRadius;
    p.shifting=Math.max(0,p.shifting-h);lockout-=h;
    if(!rev&&lockout<=0&&!p.shifting){
      let change=0;
      const shaft=wheelRPM*ratio;
      const up=rb14?10750+1800*p.throttle:x01?13700+2450*p.throttle:mp421?15400+3510*p.throttle:hybrid?10800+2050*p.throttle:formula?13400+3100*p.throttle:sport?5450+1930*p.throttle:5000+1530*p.throttle;
      // Downshift earlier under braking. Compare angular speeds in RPM,
      // independently from the aerodynamic load applied to the tyres.
      const downshiftRPM=rb14?7390+1380*p.throttle+1950*p.brake:x01?9500+1450*p.throttle+1240*p.brake:mp421?10300+1870*p.throttle+1900*p.brake:w14?7480+1450*p.throttle+1910*p.brake:rb20?7620+1340*p.throttle+1950*p.brake:hybrid?7050+1680*p.throttle:formula?8200+2400*p.throttle:sport?2130+1680*p.throttle:1650+1510*p.throttle;
      if(shaft>up && p.gear<ratios.length-1 && p.throttle>.24 && (!(w14||rb14)||!braking&&p.brake<.02&&gas))change=1;
      else if(shaft<downshiftRPM && p.gear>1 && wheelRPM*ratios[p.gear-1]*finalDrive<(x01?15100:mp421?18000:hybrid?12150:formula?15600:sport?6840:5900))change=-1;
      if(change){
        p.gear+=change;ratio=ratios[p.gear]*finalDrive;
        p.shifting=x01?(change>0?.028:.04):mp421?(change>0?.042:.054):hybrid?(change>0?.032:.046):formula?(change>0?.065:.05):sport?(change>0?.155:.115):(change>0?.235:.16);
        lockout=formula?.15:sport?.39:.51;
      }
    }
    phase+=h;
    const engaged=wheelRPM*ratio, idle=baseRPM+(formula?60:15)*Math.sin(phase*5.4)+(formula?28:7)*Math.sin(phase*13.4);
    const rpmTarget=Math.max(engaged,idle+(p.shifting?80:(formula?5400:sport?2410:1530)*p.throttle));
    p.rpm=clamp(p.rpm+(rpmTarget-p.rpm)*ease(formula?(p.shifting?48:31):p.shifting?(sport?22:14):19,h),formula?3600:830,limitRPM);
    const knot=clamp(p.rpm*.002-1,0,torque.length-1.001),j=knot|0;
    let engine=(torque[j]+(torque[j+1]-torque[j])*(knot-j))*p.throttle;
    // Shift opens the upper flap on a straight. Braking, steering, a lift,
    // leaving the road or running backwards disarms the actuator automatically.
    // ERS units are MJ and kW. Recovery is part of rear braking, not extra drag.
    if(hybrid){
      const straight=Math.abs(p.steer)<.021 && Math.abs(w)<.215 && p.slip<.38;
      p.drsReady=(r26||!race||p.allowDRS) && !pit && u>=120/3.6 && straight && paved && gas && !back && !hand && p.throttle>.68 && p.brake<.035;
      const request=control?(r26?!p.pit.lane&&Math.abs(control.steer)<.011:control.drs):demo?Math.abs(input.steer)<.011:keys.has('ShiftLeft')||keys.has('ShiftRight');
      // Dual-axis steering is independent of the wing. A straight-line pull
      // removes nominal toe-out; the game models only a small scrub change.
      const pull=w11&&(demo?u>47:keys.has('KeyX'))&&paved&&straight&&u>22.22&&!back&&!hand&&!braking;
      if(w11)p.das=clamp(p.das+(pull?3.7:-5.1)*h,0,1);
      const open=request&&p.drsReady;
      p.drs=clamp(p.drs+(open?6.4:-10.8)*h,0,1);
      const omega=p.rpm*Math.PI/30;
      // At a 2018 standing start the MGU-K may supply power only after
      // crossing 100 km/h. Slow corners later in the lap keep it available.
      if(rb14&&p.launchHold&&u>=100/3.6)p.launchHold=false;
      const available=!rev&&!braking&&!p.shifting&&!hand&&paved&&!p.launchHold;
      const pass=(r26||w14||rb14)&&(demo||control?request:keys.has('KeyX'));
      const electric=rb14?(pass?120:84):w14?(pass?120:82):r26?(pass?350:204)*(1-.89*smooth(pass?87:78,pass?97:93,u)):120;
      const target=available?electric*smooth(.5,.99,p.throttle)*smooth(14,34,u)*(1-.75*p.wheelspin):0;
      p.boost=Math.max(0,Math.min(target,1000*p.energy/h,1000*((r26?8.5:4)-p.deployed)/h));
      engine+=1000*p.boost/omega;
    }
    const coast=formula?-(1-p.throttle)*(14+p.rpm*.0015)*smooth(4800,8600,engaged):
      -(1-p.throttle)*(sport?18+p.rpm*.0041:8+p.rpm*.0021)*smooth(1000,1900,engaged);
    const cut=x01?(rev?smooth(6800,7950,engaged):smooth(16400,16990,engaged)):mp421?(rev?smooth(8900,10000,engaged):smooth(19150,19490,engaged)):hybrid?(rev?smooth(7100,7800,engaged):smooth(14100,14990,engaged)):formula?(rev?smooth(9000,9700,engaged):smooth(16700,16990,engaged)):sport?(rev?smooth(5500,5900,engaged):smooth(7480,7690,engaged)):smooth(7190,7480,engaged);
    const drive=(rev?-1:1)*ratio*(formula?.923:sport?.91:.884)/wheelRadius*(p.shifting?0:
        (engine*(1-cut)+coast)*(1-p.brake));
    // Dynamic axle loads and combined longitudinal/lateral tyre capacity.
    // The wings add vertical load proportional to dynamic pressure. Tyre
    // load sensitivity makes useful grip rise more slowly than normal force.
    // Fan suction is independent of dynamic pressure. Seal loss off
    // asphalt, duct response and flap travel use the same 120 Hz clock.
    let motorForce=0;
    if(x01){
      const straight=paved&&!pit&&!hand&&!rev&&!braking&&p.throttle>.6&&Math.abs(p.steer)<.016&&Math.abs(w)<.2;
      const attack=control?control.drs:demo?straight&&u>65:keys.has('KeyX');
      const reduce=attack||(control?control.drs:demo?straight:keys.has('ShiftLeft')||keys.has('ShiftRight'));
      if(p.heat>=92)p.thermalCut=true;
      if(p.heat<=69)p.thermalCut=false;
      const full=attack&&p.energy>.004&&!p.thermalCut&&paved&&!rev&&!hand&&!braking&&!pit&&p.throttle>.2;
      p.mode=full?2:reduce&&straight&&u>27.78?1:0;
      const flap=reduce&&straight&&u>27.78?1:braking&&paved&&u>18?-.48:0;
      p.wing+=clamp(flap-p.wing,-8*h,4.8*h);
      p.fan+=((paved?.98-.43*smooth(36,98,U)-.32*Math.max(0,p.wing):.09)-p.fan)*ease(8,h);
      const demand=paved&&!rev&&!hand&&!braking&&!pit&&!p.thermalCut?
        (full?336:(demo?15:94)*(1-smooth(64,100,U)))*p.throttle:0;
      const kw=Math.min(demand*(1-.32*smooth(82,92,p.heat)),.93*p.energy*1000/h);
      motorForce=Math.min(6200*p.throttle,kw*1000/Math.max(4,u));
    }
    const down=rb14?.000319*U*U*(1-.132*p.drs)*(1-(race?.145*p.tow:0)):x01?.49*p.fan+.000344*U*U*(1-.39*p.wing):mp421?.000302*U*U:r26?.000297*U*U*(1-.24*p.drs):w14?.000314*U*U*(1-.134*p.drs):rb20?.000321*U*U*(1-.126*p.drs):hybrid?.000316*U*U*(1-.151*p.drs):formula?.000285*U*U:0;
    const grip=formula?((rb14?1.735:x01?1.782:mp421?1.716:1.76)-p.wet*(.17+.16*smooth(22,64,U)))*(1+.82*down):sport?1.21-p.wet*(.145+.105*smooth(17,42,U)):1.015-p.wet*(.134+.083*smooth(17,42,U));
    const mu=paved?grip*(race&&p.lockup ? .63 : 1):(grass?.485:.55);
    const frontLoad=formula?clamp(((rb14?rear-chassis.cgAft:rear)/wheelbase+(rb14?.451+.071*p.drs:hybrid?.443+.061*p.drs:.435)*down-.272*ax/(g*wheelbase))/(1+down),.30,.69):sport?clamp(rear/wheelbase-.44*ax/(g*wheelbase),.30,.71):
      clamp(rear/wheelbase-.49*ax/(g*wheelbase),.455,.745);
    if(rb14)p.brakeBias=frontLoad+.05;
    const capF=mass*g*frontLoad*mu,capR=mass*g*(1-frontLoad)*mu;
    const drag=(airDrag*(race?1-(rb14?.178:.19)*p.tow:1)*(rb14?1-.162*p.drs:x01?1-.372*p.wing:r26?1-.272*p.drs:w14?1-.184*p.drs:rb20?1-.195*p.drs:hybrid?1-.177*p.drs:1)*u*U+(paved?0:grass?19:40)*u);
    const roll=(paved?(hybrid?.0145-.00065*p.das:.0145):grass?.075:.136)*mass*g;
    const brake=p.brake*mass*brakeAccel, hb=p.handbrake;
    const brakeSign=clamp(u/.23,-1,1);
    const c=Math.cos(p.steer),s=Math.sin(p.steer),fv=v+front*w,creep=formula?5.4:2.9;
    const af=Math.atan2(fv*c-u*s,Math.max(creep,Math.abs(u*c+fv*s)));
    const ar=Math.atan2(v-rear*w,Math.max(creep,U));
    // Reserve rear lateral capacity as cornering load builds. The parking
    // brake disconnects the driven axle and bypasses traction control.
    const turn=sport?clamp(Math.max(Math.abs(w*u)/(mu*g),Math.abs(ar)*10),0,1):0;
    const fDemand=smooth(.12,.96,Math.abs(p.steer)/range);
    const traction=formula?.967-.75*smooth(.1,.97,Math.max(turn,fDemand*.7)):
      sport?.969-.64*smooth(.15,1,turn):1;
    const wantedF=x01?Math.min(motorForce,capF*traction)-brake*(frontLoad+.034)*brakeSign:formula?-brake*(frontLoad+.05)*brakeSign:sport?-brake*.675*brakeSign:drive-brake*.715*brakeSign;
    const wantedR=formula?clamp(drive,-capR*traction,capR*traction)*(1-hb)-brakeSign*(brake*((x01?.966:.95)-frontLoad)+hb*10400):
      sport?clamp(drive,-capR*traction,capR*traction)*(1-hb)-brakeSign*(brake*.325+hb*7900):
      -brakeSign*(brake*.285+hb*4400);
    // Leave lateral grip on the driven front wheels when accelerating
    // through a turn. Straight-line torque and braking are independent.
    const frontDemand=smooth(.05,.86,Math.abs(p.steer)/range);
    const frontDrive=(sport||rev||braking) ? .952 : .952-(.46-.08*fast)*frontDemand*(1-hb);
    const fxF=clamp(wantedF,-capF*(formula?.965-.22*fDemand:.932),capF*frontDrive);
    // Ease rear braking when steering under braking has unloaded the rear
    // axle. Keep straight-line stops and intentional handbrake slides intact.
    const bias=paved?p.brake*smooth(13,26,U)*(1-hb)*Math.max(frontDemand,smooth(.015,.065,Math.abs(ar))):0;
    const rearLimit=formula?.967+.02*hb-(.11+.32*Math.max(fDemand,smooth(.018,.075,Math.abs(ar))))*p.brake*(1-hb):
      (sport?(.969+.021*hb):(.83+.16*hb))*(1-.37*bias);
    const fxR=clamp(wantedR,-capR*rearLimit,capR*rearLimit);
    if(x01){
      // Measure useful motor work at the contact patch. Regeneration
      // recovers a fraction of braking already applied by the front axle.
      p.boost=Math.max(0,Math.min(motorForce,fxF)*u*.001);
      p.harvest=braking&&!rev&&!hand&&paved?clamp(-fxF*u*.00076,0,Math.min(415,(6-p.energy)*1000/h)):0;
      p.energy=clamp(p.energy+(p.harvest-p.boost/.93)*.001*h,0,6);
      p.heat=clamp(p.heat+h*(.018*p.boost+.004*p.harvest-(.024+.00045*U)*(p.heat-29)),29,98);
    }
    if(hybrid){
      // Only debit delivered torque after traction limits. MGU-H contribution
      // is a throttle/rpm approximation, without a turbo thermodynamic model.
      p.boost*=drive>0?clamp(fxR/drive,0,1):0;
      const used=p.boost*h*.001;
      p.deployed+=used;
      const recovered=!rev&&!hand&&p.brake>.02?Math.max(0,-fxR*u*.00072):0;
      const kinetic=Math.max(0,Math.min(r26?350:120,recovered,1000*((r26?8.5:2)-p.recovered)/h,1000*(4-p.energy+used)/h));
      p.recovered+=kinetic*h*.001;
      const thermal=r26?0:34*smooth(7800,11900,p.rpm)*p.throttle;
      p.harvest=Math.min(kinetic+thermal,Math.max(0,1000*(4-p.energy+used)/h));
      p.energy=clamp(p.energy-used+p.harvest*h*.001,0,4);
    }
    // Arcade cornering assist. Increase initial tyre response AND the peak
    // lateral force. Rear support builds slightly faster to keep the velocity
    // aligned with the nose. It uses no path, heading or track centre data.
    // The friction ellipse still accounts for surface water and braking.
    const assist=paved?high*(1-hb):0;
    const lateralGrip=paved?(formula?1.12+.15*assist:1.145*(1+.50*assist)):1;
    const maxF=lateralGrip*Math.sqrt(Math.max(1,capF*capF-fxF*fxF));
    const maxR=lateralGrip*Math.sqrt(Math.max(1,capR*capR-fxR*fxR))*(1-.71*hb);
    const fyF=-maxF*Math.tanh(gripF*(formula?1+.7*down:1+1.14*assist)*af/maxF);
    const fyR=-maxR*Math.tanh(gripR*(formula?1+.81*down:1+1.34*assist)*ar/maxR);
    const sideF=fyF*c+fxF*s;
    let longAcc=(fxF*c-fyF*s+fxR-drag)/mass;
    const latAcc=(sideF+fyR)/mass;
    let yawAcc=(front*sideF-rear*fyR+(rb14?chassis.cgAft*(sideF+fyR):0))/inertia;
    // Mild passive yaw damping and a low-speed transition to rolling contact.
    const damper=formula?2.04+1.3*smooth(30,75,U):sport?1.70+.62*smooth(25,53,U):1.45;
    // Arrest sustained lift-off oversteer at speed without dulling the
    // first turn-in, countersteer or the handbrake. ar is rear slip angle.
    const stability=4.2*smooth(23,47,U)*smooth(.053,.117,Math.abs(ar));
    // Damp rotation only while the rear is swinging out. Once the yaw
    // reverses in a switchback, the opposing input gets full authority.
    const recovery=paved&&w*ar<0?smooth(14,29,U)*smooth(.037,.094,Math.abs(ar))*(2.9*high+11*p.brake):0;
    yawAcc-=w*(.4+(damper+stability+recovery+1.35*smooth(.08,.38,absV/Math.max(3,U)))*(1-hb));
    let r=clamp(w+h*yawAcc,-2.45,2.45);
    let uu=u+(longAcc-g*Math.sin(p.slope))*h;
    let vv=v+(latAcc-g*Math.sin(p.bank))*h;
    // State velocity is at the visual origin; resolve CG acceleration there.
    if(rb14)vv+=chassis.cgAft*(r-w);
    const resistance=(roll/mass)*h;
    uu=Math.sign(uu)*Math.max(0,Math.abs(uu)-resistance);
    if(U<.23 && (braking||hand) && !pedal)uu=0;
    if(U<.12 && !pedal && absV<.13 && Math.abs(p.slope)<.024)uu=0;
    const low=1-smooth(.4,3.8,Math.hypot(u,v));
    const kr=uu*Math.tan(p.steer)/wheelbase;
    r+=(kr-r)*low*ease(30,h);
    vv+=(kr*rear-vv)*low*ease(41,h);
    const sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
    vx=uu*sn+vv*cs;vz=-uu*cs+vv*sn;
    const rise=Math.cos(p.slope);
    p.x+=h*vx*rise;p.z+=h*vz*rise;
    p.yaw+=(w+r)*.5*h;p.yawRate=r;
    const spin=sport?clamp((Math.abs(drive)-capR*traction)/Math.max(1,capR),0,1)*
      p.throttle*(1-hb)*(1-.85*turn):0;
    const spinning=formula?spin*(.64-.54*smooth(6,36,U)):spin;
    p.wheelspin+=(spinning-p.wheelspin)*ease(13,h);
    const demand=Math.max(Math.abs(wantedF)/capF,Math.abs(wantedR)/capR);
    const scrub=Math.max(smooth(.087,.30,Math.max(Math.abs(af),Math.abs(ar))),
      .59*smooth(.78,1.45,demand),hb);
    p.slip+=(scrub*smooth(1.8,5,U+absV)-p.slip)*ease(15,h);
    const oldY=p.y;
    contacts(h);
    // Sprung body. Wheel contact follows the road independently of body tilt.
    ax+=(longAcc-ax)*ease(8,h);ay+=(latAcc-ay)*ease(8,h);
    const rough=paved?.0014:grass?.012:.017;
    const bump=rough*smooth(1,15,U)*(Math.sin(p.s*3.13)+.45*Math.sin(p.s*5.47+p.d));
    if(rb14){
      pitchV+=(410*(clamp(.00051*ax,-.013,.010)-p.pitch)-31*pitchV)*h;
      rollV+=(372*(clamp(.00057*ay,-.019,.019)-p.roll)-28*rollV)*h;
      heaveV+=(492*(bump-.0056*down-p.heave)-33*heaveV)*h;
    }else if(formula){
      // Short-travel pushrods and aerodynamic compression on the straights.
      pitchV+=(435*(clamp(.00056*ax,-.017,.011)-p.pitch)-30*pitchV)*h;
      rollV+=(398*(clamp(.00052*ay,-.018,.018)-p.roll)-29*rollV)*h;
      heaveV+=(525*(bump-.006*down-p.heave)-34*heaveV)*h;
    }else{
      const targetPitch=clamp((sport?.0029:.0042)*ax,-.049,.033);
      const targetRoll=clamp((sport?.0041:.0065)*ay,-.071,.071);
      pitchV+=(178*(targetPitch-p.pitch)-19*pitchV)*h;
      rollV+=(133*(targetRoll-p.roll)-15.6*rollV)*h;
      heaveV+=(254*(bump-p.heave)-21*heaveV)*h;
    }
    p.pitch=clamp(p.pitch+pitchV*h-.38*(p.slope-prevSlope),-.085,.085);
    p.roll=clamp(p.roll+rollV*h-.39*(p.bank-prevBank),-.12,.12);
    p.heave=clamp(p.heave+heaveV*h-.45*(p.y-oldY-h*(u*p.slope+v*p.bank)),-.042,.048);
    prevSlope=p.slope;prevBank=p.bank;
  }
  // A race owns its own timing gates and recovery position. Only the initial
  // grid and explicit recovery use this path. Parking never moves the chassis.
  function place(s,d){
    safe=wrap(s);safeD=d;p.pit=pitState();reset();p.started=true;
  }
  if(race){p.tow=0;p.allowDRS=false}
  return {state:p,step,reset,pitRequest,place,chassis};
}
