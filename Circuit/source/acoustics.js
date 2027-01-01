// Axle offsets and tyre dimensions in metres, local positive Z points rearward.
const hatchContact={x:.714,z:1.18,r:.294,width:.184,length:3.78};
const veloceContact={x:.783,z:1.26,r:.321,width:.266,length:4.36};
const f97Contact={x:.795,z:1.36,r:.326,width:.378,
  front:{x:.83,z:-1.60,r:.326,width:.29}};
const w11Contact={x:.795,z:1.726,r:.335,width:.405,
  front:{x:.845,z:-2,r:.335,width:.305}};
const rb20Contact={x:.7975,z:1.7,r:.36,width:.405,
  front:{x:.845,z:-1.9,r:.36,width:.31}};
const mp421Contact={x:.7095,z:1.48,r:.33,width:.336,
  front:{x:.724,z:-1.68,r:.33,width:.346}};
const x01Contact={x:.83614,z:1.49,r:.336,width:.36472,
  front:{x:.85554,z:-1.55,r:.336,width:.31622}};
const rb14Contact={x:.7975,z:1.775,r:.335,width:.405,front:{x:.8475,z:-1.775,r:.335,width:.305}};
const audiContact={x:.762,z:1.70,r:.354,width:.376,front:{x:.804,z:-1.70,r:.354,width:.292}};
function contactFor(s){return s.amr26?amr26Contact:s.rb14?rb14Contact:s.sf26?sf26Contact:s.w17?w17Contact:s.mac26?mac26Contact:s.w14?w14Contact:s.rb22?rb22Contact:s.r26?audiContact:s.x01?x01Contact:s.mp421?mp421Contact:s.rb20?rb20Contact:s.hybrid?w11Contact:s.formula?f97Contact:s.sport?veloceContact:hatchContact}
function tireMoisture(s,offset,axle){
  if(!s.sport)return wetness(s.s+axle,s.d+offset);
  // The rear axle can move well outside the car's line during a power slide.
  const c=Math.cos(s.yaw),sn=Math.sin(s.yaw);
  const q=nearRoad(s.x+c*offset+sn*axle,s.z+sn*offset-c*axle);
  return wetness(q.s,q.d);
}
// Resolve contact for both axles independently. The corrugation period is
// shared by the mesh, the steering feedback, the neck and the audio source.
function curbLoad(s,side){
 const rig=contactFor(s),front=rig.front||rig;
 if(Math.abs(s.d)<4.76||Math.abs(s.d)>8.36)return 0;
 const c=Math.cos(s.yaw),sn=Math.sin(s.yaw);
 function wheel(foot,along){
   const across=side*foot.x;
   const q=nearRoad(s.x+c*across+sn*along,s.z+sn*across-c*along);
   const under=smooth(.002,.0045,Math.abs(sample(q.s).k))*(1-pitBlend(q.s));
   return under*(1-smooth(.27,.473+foot.width*.33,Math.abs(Math.abs(q.d)-6.438)))
 }
 return .58*wheel(front,rig.front?-front.z:rig.z)+.42*wheel(rig,-rig.z)
}
// All engines share a single context, with separate engine buses.
function makeAudio() {
  let ac, mix, soundtrack, score, exhaust, intake, valve, exhaustEQ, air, grit, tires, water, crowd, scream, buffeting, mechanical, induction, scrub, squeal, engine, levels, hiss, spectator, vehicle, carPan;
  let helmet,interior,rumble,kerbPan,clatter,reflectionGain,leftGun,rightGun;
  let lastService=0;
  let prevGear = 1, prevImpact = 0, prevWater = 0, lastBump = -10, lastSplash = -10, nextCheer = 0;
  let gt,v10,hybrid,activeCar=hatchContact;
  const random = rng(199713);
  function gain(to, value=0) {
    const n=ac.createGain(); n.gain.value=value; n.connect(to); return n;
  }
  function filter(to,type,freq,q) {
    const n=ac.createBiquadFilter(); n.type=type; n.frequency.value=freq; n.Q.value=q; n.connect(to); return n;
  }
  function loop(buf,to,offset=0) {
    const n=ac.createBufferSource(); n.buffer=buf; n.loop=true; n.connect(to); n.start(0,offset); return n;
  }
  function pan(to,x) {
    const n=ac.createStereoPanner(); n.pan.value=x; n.connect(to); return n;
  }
  function noise(to,freq,q=.7,type='bandpass') {
    const level=gain(to), eq=filter(level,type,freq,q);
    loop(hiss,eq,random()*2.95);
    return {amp:level.gain, freq:eq.frequency};
  }
  // One complete firing order per two crank revolutions, with uneven cylinder pulses.
  function motor(to, mode) {
    const wave=ac.createOscillator(), re=new Float32Array(129), im=new Float32Array(129);
    for(let i=1;i<129;i++){
      const f=i*.25;
      const imbalance=i%4===0?1:i%2===0?.19:.057;
      const power=mode===0?1/(1+.14*f*f):mode===1?f/(1+.09*f*f):Math.pow(f,.7)/(1+.009*f*f);
      const amp=power*imbalance*(.76+.24*Math.cos(1.19*f)), ph=-Math.atan(f*.48)-f*.41+random()*.2;
      re[i]=amp*Math.cos(ph); im[i]=amp*Math.sin(ph);
    }
    wave.setPeriodicWave(ac.createPeriodicWave(re,im)); wave.frequency.value=7.6;
    wave.connect(to); wave.start(); return wave.frequency;
  }
  // Aurora 3.2. Three pulses per bank in 720 degrees, banks offset by 120.
  // Phase-coherent headers and a common six-runner plenum have different spectra.
  function makeSix(){
    const bus=gain(vehicle), pipes=gain(bus), throat=gain(bus);
    const low=filter(pipes,'lowpass',790,.75), resonance=filter(throat,'bandpass',910,1.02);
    const rasp=noise(bus,570,1.13), cams=noise(bus,1860,1.48);
    const voices=[], pulses=[1,.956,.987,1.025,.971,.994], delay=[0,.0025,-.0012,.002,.0008,-.0014];
    for(let bank=0;bank<3;bank++){
      const re=new Float32Array(193),im=new Float32Array(193);
      const manifold=bank===2;
      for(let i=1;i<193;i++){
        const k=i/6;
        const magnitude=manifold?k/(1+.048*k*k):1/(1+.19*k+.029*k*k);
        const phase=-Math.atan(k*.54)-(manifold?.59:.18)*k;
        for(let n=0;n<6;n++){
          const direct=manifold||(n%2===bank);
          const a=phase-i*Math.PI*2*(n/6+delay[n]+(direct?0:.008));
          const pulse=magnitude*pulses[n]*(direct?1:.29);
          re[i]+=pulse*Math.cos(a);im[i]+=pulse*Math.sin(a);
        }
      }
      const osc=ac.createOscillator();
      osc.setPeriodicWave(ac.createPeriodicWave(re,im));
      osc.frequency.value=7.5;
      osc.connect(manifold?resonance:pan(filter(low,'highpass',36,.76),bank===0?-.32:.32));
      voices.push(osc);
    }
    const startAt=ac.currentTime+.006;
    for(const osc of voices)osc.start(startAt);
    return {bus,pipes:pipes.gain,throat:throat.gain,low:low.frequency,resonance:resonance.frequency,
      voices,rasp,cams,lastLoad:0,nextPop:0};
  }
  function updateSix(s,t,rev,hz,load){
    const open=smooth(.43,.91,rev), lift=gt.lastLoad>.2&&load<=.2;
    const pulse=1-.24*smooth(7540,7690,s.rpm)*(.5+.5*Math.sin(t*63));
    for(let i=0;i<3;i++)ease(gt.voices[i].frequency,hz,t,s.shifting>0?.011:.021);
    ease(gt.pipes,(.268+.249*load+.075*open)*pulse,t,.028);
    ease(gt.low,440+1130*rev+1410*load+open*470,t,.039);
    ease(gt.resonance,560+1160*rev+460*open,t,.037);
    ease(gt.throat,(.072+.224*load+.33*open*load)*pulse,t,.027);
    ease(gt.rasp.freq,220+rev*440,t);
    ease(gt.rasp.amp,.087+load*(.31+.21*rev),t);
    ease(gt.cams.freq,1130+rev*1730,t);
    ease(gt.cams.amp,.028+.057*load+.084*open,t);
    if(lift&&s.rpm>3550&&t>gt.nextPop){
      // Short exhaust burble on high-load upshifts and abrupt lift-off.
      burst(gt.bus,t+.018,.21*rev,710,132,.185,'noise',1.25);
      burst(gt.bus,t+.018,.117*rev,171,69,.126,'triangle');
      if(s.rpm>5680)burst(gt.bus,t+.085,.125,1280,180,.133);
      gt.nextPop=t+.47;
    }
    gt.lastLoad=load;
  }
  // Engine recordings are stored in firing-angle space. All layers advance
  // together from the same crank position, including the currently silent ones.
  // They loop at whole 720-degree boundaries without restarting on a shift.
  let banks, sampled;
  function recording(name){
    banks??=JSON.parse(document.getElementById('vd-engines').textContent);
    const bank=banks[name];
    function decode(layer){
      if(typeof layer[1]!=='string')return;
      const bytes=atob(layer[1]),buffer=ac.createBuffer(1,bytes.length/2,48000);
      const samples=buffer.getChannelData(0);
      for(let i=0;i<samples.length;i++){
        const word=bytes.charCodeAt(2*i)|(bytes.charCodeAt(2*i+1)<<8);
        samples[i]=(word<<16)/2147483648;
      }
      layer[1]=buffer;
    }
    bank.drive.forEach(decode);bank.coast.forEach(decode);
    return bank;
  }
  function switchRecording(s,t){
    if(sampled){
      ease(sampled.bus.gain,0,t,.012);
      for(const layer of sampled.layers)layer.src.stop(t+.10);
      sampled=null;
    }
    if(!s.hybrid&&!s.mp421)return;
    const bank=recording(s.mp421?'MP421':(s.rb14||s.rb20||s.r26)?'RB20':'W11');
    const bus=gain(vehicle), level=gain(bus), tone=filter(level,'lowpass',6500,.69);
    const ratePerRPM=bank.cylinders*banks.points/(120*48000);
    function voice([rpm,buffer]){
      const channel=gain(tone),src=ac.createBufferSource();
      src.buffer=buffer;src.loop=true;src.playbackRate.value=s.rpm*ratePerRPM;
      src.connect(channel);
      return {rpm,src,amp:channel.gain}
    }
    const drive=bank.drive.map(voice),coast=bank.coast.map(voice),layers=drive.concat(coast);
    const start=Math.max(t,ac.currentTime)+.005;
    for(const layer of layers)layer.src.start(start);
    sampled={bus,level:level.gain,cutoff:tone.frequency,ratePerRPM,drive,coast,layers,blipUntil:0};
    ease(bus.gain,1,t,.016);
  }
  function blend(group,rpm,volume,t){
    // Adjacent recordings share a phase-aligned firing tone but have partly
    // uncorrelated mechanical noise. Compensate for that noise in the overlap.
    let i=0;
    while(i<group.length-2&&rpm>group[i+1].rpm)i++;
    const x=smooth(group[i].rpm,group[i+1].rpm,rpm);
    const scale=volume*(1+.65*x*(1-x));
    for(let j=0;j<group.length;j++){
      ease(group[j].amp,scale*(j===i?1-x:j===i+1?x:0),t,.022);
    }
  }
  function updateRecording(s,t,doppler){
    const m=sampled, rpm=s.rpm, v8=s.mp421;
    const shifting=s.shifting>0||prevGear!==s.gear;
    if(prevGear>s.gear&&s.gear>0)m.blipUntil=t+(v8?.078:.062);
    const down=t<m.blipUntil;
    const rev=smooth(v8?4350:3800,v8?19000:13000,rpm);
    const rate=rpm*m.ratePerRPM*doppler;
    for(const layer of m.layers)ease(layer.src.playbackRate,rate,t,shifting?.005:.012);
    // Shift cuts affect combustion level, never the shaft speed. Let the
    // physical RPM rise and a short opening of the intake carry downshifts.
    const throttle=down?.9:s.throttle;
    const coast=smooth(v8?4650:4000,v8?8000:6300,rpm)*(1-smooth(.03,.66,throttle));
    blend(m.drive,rpm,1-.84*coast,t);
    blend(m.coast,rpm,.89*coast,t);
    const limiter=v8?smooth(19150,19490,rpm):smooth(14100,14990,rpm);
    const cut=shifting&&!down?.30:1-limiter*(.34+.30*Math.cos(t*88));
    const power=.46+.31*rev+.52*throttle+.16*coast;
    ease(m.level,power*cut,t,shifting?.004:.021);
    ease(m.cutoff,(v8?3200:2050)+rev*2550+throttle*(v8?5400:4100),t,.033);
  }
  // Keep the original turbo, transmission and energy recovery cues on a
  // separate, quieter bus underneath the two distinct V6 recordings.
  function makeHybrid(){
    const bus=gain(vehicle);
    const rush=noise(bus,850,1.42),gearbox=noise(bus,1530,3.5);
    const tone=()=>{
      const o=ac.createOscillator(),amp=gain(bus);
      o.connect(amp);o.start();
      return {freq:o.frequency,amp:amp.gain}
    };
    return {bus,rush,gearbox,compressor:tone(),ers:tone(),lastLoad:0,nextLift:0}
  }
  function updateHybrid(s,t,rev,hz,load,doppler){
    const m=hybrid,shifting=s.shifting>0;
    ease(m.rush.freq,860+rev*1260,t,.086);ease(m.rush.amp,.055+.23*rev*load,t,.087);
    ease(m.gearbox.freq,s.rb14?628+1885*rev:s.w14?644+1950*rev:s.rb20?675+2010*rev:620+1840*rev,t,.018);ease(m.gearbox.amp,.035+.074*rev,t,.031);
    ease(m.compressor.freq,(440+rev*1020+load*444)*doppler,t,load>.2?.12:.24);
    ease(m.compressor.amp,.006+.019*load*rev,t,.11);
    ease(m.ers.freq,20*hz,t,.027);
    ease(m.ers.amp,.001+.016*s.boost/120+.023*s.harvest/154,t,.036);
    if(m.lastLoad>.34&&load<=.34&&!shifting&&t>m.nextLift&&rev>.5){
      burst(m.bus,t+.01,.156,2680,603,.16,'noise',1.53);m.nextLift=t+.3
    }
    m.lastLoad=load
  }
  // F97. Both five-into-one headers fire into separate collectors. An intake
  // voice reinforces the combined tenth order for the full 720 degree cycle.
  function makeTen() {
    const bus=gain(vehicle),pipes=gain(bus),trumpets=gain(bus);
    const cut=filter(pipes,'lowpass',1850,.79),vowels=filter(trumpets,'bandpass',2400,.86);
    const induction=noise(bus,1100,1.06),gears=noise(bus,3100,3.7);
    const voices=[], delays=[0,.0012,-.0014,.0004,.0017,-.0011,.0002,-.0017,.0006,-.0003];
    for(let bank=0;bank<3;bank++){
      const re=new Float32Array(121), im=new Float32Array(121);
      const intake=bank===2;
      for(let h=1;h<=120;h++){
        const order=h*.1;
        const mag=intake?order/(1+.185*order*order):1/(.86+.19*order+.12*order*order);
        const phase=-Math.atan(order*.67)-(intake?.63:.22)*order;
        for(let cyl=0;cyl<10;cyl++){
          const main=intake||bank===(cyl&1);
          const angle=phase-2*Math.PI*h*(cyl*.1+delays[cyl]+(main?0:.005));
          const power=mag*(main?1:.217)*(1+.052*Math.sin(cyl*4.59));
          re[h]+=power*Math.cos(angle); im[h]+=power*Math.sin(angle);
        }
      }
      const osc=ac.createOscillator();
      osc.setPeriodicWave(ac.createPeriodicWave(re,im));osc.frequency.value=3800/120;
      osc.connect(intake?vowels:pan(filter(cut,'highpass',87,.75),bank? .39:-.39));
      voices.push(osc);
    }
    const epoch=ac.currentTime+.007;
    for(const osc of voices)osc.start(epoch);
    return {bus,voices,induction,gears,pipes:pipes.gain,trumpets:trumpets.gain,
      cut:cut.frequency,formant:vowels.frequency,lastLoad:0,nextLift:0};
  }
  function updateTen(s,t,rev,hz,load) {
    const m=v10,open=smooth(.46,.94,rev),shifting=s.shifting>0;
    const lift=m.lastLoad>.27&&load<=.27;
    const cut=shifting?.28:1-.39*smooth(16650,16990,s.rpm)*(.5+.5*Math.cos(88*t));
    // At 17,000 rpm the firing tone reaches 1,417 Hz. Keep the upper partials
    // softer than the note itself, especially in the external TV pass-by.
    for(let i=0;i<3;i++)ease(m.voices[i].frequency,hz,t,shifting?.005:.013);
    ease(m.pipes,(.275+.154*load+.035*open)*cut,t,shifting?.005:.017);
    ease(m.cut,720+rev*1540+load*1870,t,.016);
    ease(m.formant,1050+open*1870+load*290,t,.02);
    ease(m.trumpets,(.072+.15*load+.186*open*load)*cut,t,.012);
    ease(m.induction.freq,380+1280*rev,t,.021);ease(m.induction.amp,.104+.22*load,t,.017);
    ease(m.gears.freq,1150+1810*rev,t,.017);ease(m.gears.amp,.043+.072*open,t,.02);
    if(lift&&rev>.59&&t>m.nextLift){
      burst(m.bus,t+.008,.198,2180,390,.104,'noise',1.36);
      burst(m.bus,t+.012,.098,314,93,.087,'triangle');
      if(!shifting)burst(m.bus,t+.089,.128,1420,222,.137,'noise',1.17);
      m.nextLift=t+.18;
    }
    m.lastLoad=load;
  }
  // Output-device discovery can block the first throttle frame. Prepare only
  // the context during loading. No buses or voices exist until user input.
  function openDevice(){
    const Audio=window.AudioContext||window.webkitAudioContext;
    if(!Audio)return;
    try{ac=new Audio({latencyHint:'interactive'});}catch{ac=null}
  }
  openDevice();
  if(ac?.state==='running')ac.suspend().catch(()=>{});
  function start() {
    if(!ac)openDevice(); // Some browsers need a gesture even for creation.
    if(!ac)return;
    if(ac.state!=='running') ac.resume().catch(()=>{});
    if(mix)return;
    const master=ac.createDynamicsCompressor();
    master.threshold.value=-10; master.ratio.value=3.7; master.knee.value=8; master.attack.value=.004; master.release.value=.17;
    master.connect(ac.destination); mix=gain(master); soundtrack=gain(master);
    hiss=ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate);
    const data=hiss.getChannelData(0); for(let i=0;i<data.length;i++)data[i]=random()*2-1;
    // Direct sound and two short, unequal side-wall returns, followed by
    // a darker reflected tail. Music bypasses the helmet and tunnel filters.
    helmet=filter(mix,'lowpass',19000,.652);
    interior=filter(helmet,'peaking',219,.77);interior.gain.value=0;
    carPan=pan(interior,0);vehicle=gain(carPan,1);
    const envelope=gain(interior,0);reflectionGain=envelope.gain;
    for(const [seconds,angle,amp] of [[.039,-.76,.52],[.067,.686,.396],[.111,.21,.244],[.165,-.46,.153]]){
      const delay=ac.createDelay(.25);delay.delayTime.value=seconds;
      vehicle.connect(delay);
      const channel=pan(envelope,angle),level=gain(channel,amp);
      const absorb=filter(level,'lowpass',2940-seconds*7250,.58);
      delay.connect(absorb)
    }
    kerbPan=pan(vehicle,0);
    leftGun=pan(vehicle,-.64);rightGun=pan(vehicle,.64);
    const bump=gain(kerbPan);rumble=ac.createOscillator();rumble.type='triangle';
    rumble.connect(bump);rumble.start();rumble.level=bump.gain;
    clatter=noise(kerbPan,328,2.6);
    engine=gain(vehicle,1);
    const base=gain(engine), mids=gain(engine), top=gain(engine);
    exhaustEQ=filter(mids,'lowpass',700,.86);
    exhaust=motor(filter(base,'highpass',42,.78),0);
    intake=motor(exhaustEQ,1); valve=motor(filter(top,'bandpass',2050,1.12),2);
    levels={base:base.gain,mids:mids.gain,top:top.gain};
    mechanical=noise(engine,500,1.6); induction=noise(engine,100,.95);
    buffeting=noise(vehicle,155,.6,'lowpass'); air=noise(vehicle,735,.65);
    tires=noise(vehicle,390,.76); water=noise(vehicle,3800,.66);
    grit=noise(vehicle,1090,.94); scrub=noise(vehicle,1620,1.3);
    squeal=noise(vehicle,825,24);
    spectator=pan(helmet,-.5); crowd=noise(spectator,870,1.27); scream=noise(spectator,1410,3.7);
  }
  // Small one-shot voices are disconnected by the audio engine after their stop time.
  function burst(to,t,amp,freq,end,duration,type='noise',q=.85) {
    const vol=gain(to), noiseVoice=type==='noise';
    const src=noiseVoice?ac.createBufferSource():ac.createOscillator();
    let f;
    if(noiseVoice) {
      src.buffer=hiss; const eq=filter(vol,'bandpass',freq,q); src.connect(eq); f=eq.frequency;
    }else{ src.type=type; src.connect(vol); f=src.frequency; }
    f.setValueAtTime(freq,t); f.exponentialRampToValueAtTime(end,t+duration);
    vol.gain.setValueAtTime(.00001,t); vol.gain.linearRampToValueAtTime(amp,t+.008);
    vol.gain.exponentialRampToValueAtTime(.00001,t+duration);
    src.start(t); src.stop(t+duration+.01);
  }
  // Original eight-bar loop. Synthesize to a stereo buffer once, including its delay tails.
  function* compose() {
    const sr=24000, step=3072, len=step*128, buf=ac.createBuffer(2,len,sr);
    const L=buf.getChannelData(0), R=buf.getChannelData(1), tau=2*Math.PI;
    const chords=[[50,57,60,65,69],[46,53,57,62,65],[41,48,55,57,60],[48,55,58,62,64],
                  [50,57,60,65,69],[46,53,57,62,65],[43,50,53,57,62],[45,52,55,61,64]];
    const seq=[69,72,74,77,76,72,69,65,69,72,77,79,81,76,73,69];
    const tones=Array.from({length:96},(_,i)=>tau*440*2**((i-69)/12)/sr);
    const arp=[1,3,4,2,3,1,4,3], melody=[0,3,6,10,14,19,22,27,32,35,38,42,46,51,54,59];
    const rand=rng(9713);
    function add(at,n,voice,dur,amp,p){
      const omega=tones[n], N=Math.floor(dur*step), offset=at*step;
      let lo=0;
      for(let j=0;j<N;j++){
        const t=j/sr, f=j*omega, k=(offset+j)%len;
        let v=0;
        if(voice===0) v=Math.sin(f+.56*Math.sin(f*2)*Math.exp(-16*t))*Math.exp(-6*t);
        if(voice===1) v=(Math.sin(f)+.38*Math.sin(f*1.006)+.21*Math.sin(2*f))*Math.sin(Math.PI*j/N);
        if(voice===2) v=Math.sin(f+1.64*Math.sin(f*2.003)*Math.exp(-19*t))*Math.exp(-12*t);
        if(voice===3) v=(Math.sin(f+.7*Math.sin(f))+.46*Math.sin(f*.995))*Math.exp(-4.8*t);
        if(voice===4) v=Math.sin(tau*52*t+5.2*(1-Math.exp(-104*t)))*Math.exp(-15*t);
        if(voice===5||voice===6) {
          const white=2*rand()-1; lo+=(white-lo)*(voice===5?.29:.72);
          v=voice===5?(lo+.4*Math.sin(182*t*tau))*Math.exp(-17*t):(white-lo)*Math.exp(-46*t);
        }
        v*=amp*Math.min(1,(N-j)/220,j/(voice>3?18:80));
        L[k]+=v*(1-p); R[k]+=v*(1+p);
      }
    }
    for(let b=0;b<8;b++){
      const c=chords[b], a=b*16;
      for(let n=1;n<5;n++){
        add(a,c[n],1,19,.053,n%2?.37:-.37);
        if(n%2===0)yield;
      }
      for(let j=0;j<16;j++){
        if(j%4===0)add(a+j,0,4,2,.58,0);
        if(j%8===4)add(a+j,0,5,2.6,.36,-.06);
        if(j%2===0||j===15)add(a+j,0,6,1,j%4===2?.28:.12,j%4===2?.27:-.22);
        if(j%4===2||j===7||j===13)add(a+j,c[0]-(j===7?0:12),0,1.76,.29,0);
        if(j%2===0)add(a+j,c[arp[j/2]]+12,2,2.75,.096,j%4===0?-.31:.31);
      }
      yield;
    }
    for(let i=0;i<16;i++)add(64+melody[i],seq[i],3,3.85,.14,.02);
    yield;
    const delay=3*step, tailL=L.slice(-delay), tailR=R.slice(-delay);
    for(let i=len-1;i>=0;i--){
      const j=i-delay;
      L[i]=.69*(L[i]+.18*(j<0?tailR[i]:R[j]));
      R[i]=.69*(R[i]+.18*(j<0?tailL[i]:L[j]));
    }
    return loop(buf,soundtrack);
  }
  function queueScore(){
    const parts=compose();
    function renderChunk(){
      const result=parts.next();
      if(result.done)score=result.value;
      else setTimeout(renderChunk,0);
    }
    score=parts;
    setTimeout(renderChunk,0);
  }
  const targets=new WeakMap();
  function ease(param,target,now,tc=.043){
    if(targets.get(param)===target)return;
    targets.set(param,target);
    param.setTargetAtTime(target,now,tc);
  }
  function update(s,time,options) {
    if(!mix)return;
    const t=ac.currentTime;
    if(options.music && !score)queueScore();
    ease(mix.gain,options.sound&&!options.paused?.84:0,t,.023);
    ease(soundtrack.gain,options.music&&!options.paused?.26:0,t,.10);
    const sport=!!s.sport,formula=!!s.formula,contact=contactFor(s);
    if(contact!==activeCar){
      if(contact===veloceContact&&!gt)gt=makeSix();
      switchRecording(s,t);
      const tenCylinder=contact===f97Contact||contact===x01Contact;
      if(tenCylinder&&!v10)v10=makeTen();
      if(s.hybrid&&!hybrid)hybrid=makeHybrid();
      ease(engine.gain,contact===hatchContact?1:0,t,.021);
      if(gt){ease(gt.bus.gain,contact===veloceContact?1:0,t,.021);gt.lastLoad=gt.nextPop=0;}
      if(hybrid){ease(hybrid.bus.gain,s.hybrid?.52:0,t,.021);hybrid.lastLoad=hybrid.nextLift=0;}
      if(v10){ease(v10.bus.gain,tenCylinder?1:0,t,.021);v10.lastLoad=v10.nextLift=0;}
      activeCar=contact;prevGear=s.gear;prevWater=prevImpact=0;lastBump=lastSplash=-10;
    }
    const service=s.pit.service;
    const prior=lastService;lastService=service;
    if(options.paused || !options.sound){prevGear=s.gear;return}
    if(service>prior&&service-prior<.28){
      // Schedule pneumatic impacts once at the mechanical engagement point.
      // Silence, pause and camera changes must not replay previous bursts.
      for(const [i,bus] of [rightGun,leftGun,rightGun,leftGun].entries()){
        const offset=[0,.039,.072,.111][i];
        for(const when of [.42,2.34]){
          if(prior>=when+offset||service<when+offset)continue;
          const hz=1720+i*107;
          burst(bus,t,.152,hz,when<1?3160:800,.225,'sawtooth');
          burst(bus,t,.37,4000,1440,.31,'noise',1.75);
          for(let j=0;j<8;j++)burst(bus,t+j*(.014+.001*j),.207,865,277,.043,'noise',2.4)
        }
      }
      for(const at of [.13,2.82])if(prior<at&&service>=at){
        burst(vehicle,t,.38,145,48,.21,'triangle');burst(vehicle,t,.285,2440,430,.44)
      }
      if(prior<PIT.seconds&&service>=PIT.seconds)burst(vehicle,t,.145,1260,1260,.16,'sine')
    }
    const v=Math.abs(s.speed), roll=formula?clamp(v/68,0,1.35):clamp(v/48,0,sport?1.28:1), load=s.shifting>0?0:s.throttle;
    const rubber=s.surface==='road', grip=rubber?s.slip:0;
    const spin=sport&&rubber?smooth(.055,formula?.78:.65,s.wheelspin||0):0;
    // Trackside cameras hear the car approach and recede at the projected radial velocity.
    const broadcast=options.view===2, eye=camera.position, basis=camera.matrixWorld.elements;
    const dx=eye.x-s.x,dz=eye.z-s.z,dist=Math.max(.5,Math.hypot(dx,eye.y-s.y-.5,dz));
    const radial=(dx*Math.sin(s.yaw)-dz*Math.cos(s.yaw))*s.speed/dist;
    const limitRadial=formula?94:52;
    const doppler=broadcast?343/(343-clamp(radial,-limitRadial,limitRadial)):1;
    ease(vehicle.gain,broadcast?clamp(24/(dist+12),.13,1):1,t,.085);
    ease(carPan.pan,broadcast?clamp(-(dx*basis[0]+dz*basis[2])/dist,-1,1):0,t,.071);
    const rev=clamp(s.rpm/(s.mp421?19500:s.hybrid?14800:formula?17000:sport?7700:7500),.1,1), wobble=Math.sin(t*9.7)*.004+Math.cos(t*17)*.0026;
    const hz=Math.max(6,s.rpm/120)*(1+wobble*(1-rev))*doppler;
    if(sampled){
      updateRecording(s,t,doppler);
      if(s.hybrid)updateHybrid(s,t,rev,hz,load,doppler);
    }else if(formula)updateTen(s,t,rev,hz,load);
    else if(sport)updateSix(s,t,rev,hz,load);
    else{
      const tc=s.shifting>0?.019:.031;
      ease(exhaust,hz,t,tc);ease(intake,hz,t,tc);ease(valve,hz,t,tc);
      ease(exhaustEQ.frequency,340+rev*1220+load*1060,t);
      ease(levels.base,.238+load*.195-rev*.038,t);
      ease(levels.mids,.088+load*.144+rev*.079,t);
      ease(levels.top,.032+rev*.105+load*.088,t);
      ease(induction.freq,95+rev*220,t);ease(induction.amp,.10+load*.48,t);
      ease(mechanical.freq,670+rev*1380,t);ease(mechanical.amp,.035+load*.047+rev*.081,t);
    }
    // Wind around a driver's helmet is much stronger than the distant
    // trackside microphone's wind pickup. Preserve the V10 pass-by tone.
    const inside=options.view===1&&!options.inspect;
    const wind=formula?(broadcast?.23:inside?.914:.78):inside?.274:.782;
    ease(helmet.frequency,inside?(formula?6150:3440):17900,t,.105);
    ease(interior.gain,inside?(formula?1.34:3.28):0,t,.127);
    const bridge=1-smooth(9.,19.,Math.abs(s.s-1406));
    const rock=Math.max(1-smooth(82,147,Math.abs(s.s-1391)),1-smooth(44,100,Math.abs(s.s-559)));
    const pits=1-smooth(81,148,Math.abs(relative(s.s)));
    const bay=smooth(14.2,17.8,s.d)*Number(inGarage(relative(s.s)));
    ease(reflectionGain,.023+.184*rock+.542*bridge+.147*pits+.32*bay,t,.041);
    const left=curbLoad(s,-1),right=curbLoad(s,1),rumbling=Math.max(left,right)*smooth(.9,7,v);
    ease(kerbPan.pan,clamp((right-left)*.712,-.76,.76),t,.04);
    ease(rumble.frequency,Math.max(18,v*1.875),t,.02);
    ease(rumble.level,rumbling*(.058+.056*roll),t,.029);
    ease(clatter.freq,149+v*4.68,t,.033);
    ease(clatter.amp,.347*rumbling,t,.026);
    ease(buffeting.amp,.77*roll*roll*wind,t,.16);
    ease(air.freq,340+900*roll,t);ease(air.amp,.18*roll*roll*wind,t);
    ease(tires.freq,224+roll*548*(.294/contact.r),t);ease(tires.amp,.23*Math.sqrt(roll),t);
    let splash=0;
    if(rubber&&roll>0){
      const front=contact.front||contact, z=formula?-front.z:contact.z;
      const rear=formula?.5*(tireMoisture(s,-contact.x,-contact.z)+tireMoisture(s,contact.x,-contact.z)):s.wet;
      splash=(.5*rear+.25*tireMoisture(s,-front.x,z)+.25*tireMoisture(s,front.x,z))*roll;
    }
    ease(water.amp,.19*splash,t,.042);ease(water.freq,2300+roll*2670,t);
    ease(grit.amp,rubber?0:(s.surface==='grass'?.32:.52)*Math.sqrt(roll)*(.86+.12*Math.sin(91*t)),t);
    ease(grit.freq,s.surface==='grass'?825:1670,t);
    const sliding=Math.max(smooth(1,6,v)*grip,spin*(1-s.wet*.48));
    ease(scrub.amp,.57*sliding+.074*s.brake*roll,t);
    ease(squeal.freq,700+sliding*407+36*Math.sin(t*18)+11*Math.sin(t*51),t);
    ease(squeal.amp,(formula?1.23:1.79)*sliding*sliding,t);
    let toStandX=-13-eye.x,toStandZ=clamp(eye.z,-78,40)-eye.z;
    let standDist=Math.max(1,Math.hypot(toStandX,toStandZ));
    for(const bench of benches){
      const x=bench.x-eye.x,z=bench.z-eye.z,d=Math.max(1,Math.hypot(x,z));
      if(d<standDist){standDist=d;toStandX=x;toStandZ=z}
    }
    const nearStand=1-smooth(19,105,standDist);
    ease(spectator.pan,clamp(.64*(toStandX*basis[0]+toStandZ*basis[2])/standDist,-1,1),t,.18);
    ease(crowd.amp,nearStand*(.233+.075*Math.cos(t*2.13)),t,.26);
    ease(scream.amp,nearStand*(.144+.071*Math.sin(t*4.1)),t,.28);
    ease(scream.freq,1220+140*Math.sin(.79*t)+55*Math.sin(4.8*t),t);
    if(nearStand>.4 && t>nextCheer){
      nextCheer=t+.47+random()*1.88;
      const pitch=545+220*random();
      burst(spectator,t,.145*nearStand,pitch,pitch*1.39,.86,'noise',14);
      if(random()>.53)burst(spectator,t+.14,.011*nearStand,1990+random()*465,2470,.41,'sine');
    }
    if(s.gear!==prevGear){
      if(s.hybrid){
        burst(hybrid.bus,t,.119,2130,280,.048);
        burst(hybrid.bus,t,.077,169,59,.05,'triangle');
      }else if(s.mp421){
        burst(sampled.bus,t,.157,2830,534,.075);
        burst(sampled.bus,t,.088,211,76,.067,'triangle');
      }else if(formula){
        burst(v10.bus,t,.157,2830,534,.075);
        burst(v10.bus,t,.088,211,76,.067,'triangle');
        if(s.gear<prevGear&&s.gear>0)burst(v10.bus,t,.084,hz*8,hz*10,.082,'sine');
      }else if(sport){
        burst(vehicle,t,.215,1810,231,.101);
        burst(vehicle,t,.122,137,58,.112,'triangle');
      }else{
        burst(vehicle,t,.19,1320,177,.147);burst(vehicle,t,.086,123,62,.135,'triangle');
      }
      prevGear=s.gear;
    }
    if(s.impact>prevImpact+.035 && t-lastBump>.13){
      const power=Math.sqrt(s.impact);
      burst(vehicle,t,1.08*power,2100,125,.41); burst(vehicle,t,.39*power,129,38,.31,'triangle');
      burst(vehicle,t+.042,.43*power,3590,790,.57,'noise',2.1);
      lastBump=t;
    }
    if(splash>.23 && splash>prevWater+.06 && t-lastSplash>.28){
      burst(vehicle,t,.39*splash,4230,811,.55);lastSplash=t;
    }
    prevWater=splash;prevImpact=s.impact;
  }
  return {start,update};
}
