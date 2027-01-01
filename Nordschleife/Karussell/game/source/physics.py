"""Build the open-section car adapter around the existing simulation core."""

def _between(source: str, start: str, end: str, body: str) -> str:
    if source.count(start) != 1 or source.count(end) != 1:
        raise ValueError(f"Missing or ambiguous Karussell adapter boundary: {start!r}, {end!r}")
    i = source.index(start)
    j = source.index(end, i + len(start))
    return source[:i] + body + source[j:]


def _edit(source: str, start: str, body: str) -> str:
    if source.count(start) != 1:
        raise ValueError(f"Unexpected dynamics.js version at {start!r}")
    return source.replace(start, body, 1)


def adapt_dynamics(source: str) -> str:
    """Keep drivetrains, steering, tyres, impulses, body dynamics and input signature."""
    # Timing and records belong to the run controller. Keep the dashboard's
    # existing state shape, while making the interval finite and non-periodic.
    s = _between(source, '  const L=trackLength,', '  const p={', '')
    s = _edit(s, 's:L-22.5,d:0', 's:28,d:0')
    s = _edit(s, 'best:reference?reference[N]:0', 'best:0')
    s = _edit(s, 'checkpointCount:N', 'checkpointCount:0')
    s = _between(s, '  let safe=L-22.5,', '  let pitchV=', '  let slowTime=0,lockout=0,reverseTime=0;\n')
    s = _between(s, '  const wrap=s=>', '    const approach=Math.max(0,-vx*nx-vz*nz);', CONTACT)
    s = _between(s, '  // SAT against the jambs:', '  function step(h,keys,control){', STEP)
    s = _edit(s, '    const input=control??driver?.();', '    const input=control;')
    s = _edit(s, '      if(!gas){', '      if(!gas&&!back){')
    s = _edit(s, '        if(!driver){', '        if(!control){')
    s = _edit(s, '    const pit=!driver?pitControls(p,h,wheelbase,rear,left||right):null;', '    const pit=null;')
    s = _edit(s, '    const mu=paved?grip*(race&&p.lockup ? .63 : 1):(grass?.485:.55);', LOAD)
    s = _edit(s, '    let vv=v+(latAcc-g*Math.sin(p.bank))*h;', '    let vv=v+(latAcc-g*Math.sin(p.bank)*Math.cos(p.slope))*h;')
    s = _edit(s, '    vv+=(kr*rear-vv)*low*ease(41,h);', HOLD)
    s = _edit(s, '    const rise=Math.cos(p.slope);\n    p.x+=h*vx*rise;p.z+=h*vz*rise;', PROJECT)
    s = _between(s, '  // A race owns its own timing gates', '  if(race){p.tow=0;', '  reset();\n')
    return s


CONTACT = r"""  let vx=0,vz=0;
  // Front and rear tyre centres differ on most of the installed chassis.
  const widths=rb14?[chassis.frontTrack*.5,chassis.rearTrack*.5]:w17?[.778849403,.736575983]:mac26?[.772688,.734013]:w14?[.836725,.8129088]:
    sf26?[.800125,.763569]:rb22?[.791,.736]:r26?[.804,.762]:w11?[.845,.795]:
    rb20?[.845,.7975]:mp421?[.724,.7095]:x01?[.85554,.83614]:[halfTrack,halfTrack];
  const centreOffset=rb14?chassis.centreOffset:w14?.5155455:r26?(sf26?.025:mac26?.273429:w17?.169:rb22?.2395:custom==='r26'?.24:.256):
    x01?.247:mp421?.323:rb20?.358:hybrid?.356:formula?.25:0;
  const feet=p.wheels=[
    {along:front,across:-widths[0]}, {along:front,across:widths[0]},
    {along:-rear,across:-widths[1]}, {along:-rear,across:widths[1]}
  ];
  function attitude(q,initial=false){
    const sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
    // The root uses YXZ, with -Z forward. Banking shortens the horizontal
    // tyre footprint: sample the projected tracks, then refit on the road.
    let pitch=p.slope,bank=p.bank;
    for(let pass=0;pass<(initial?5:3);pass++){
      const cp=Math.cos(pitch),sp=Math.sin(pitch),sb=Math.sin(bank),cb=Math.cos(bank);
      for(let i=0;i<4;i++){
        const wheel=feet[i];
        const frontDistance=wheel.along*cp-wheel.across*sp*sb;
        const rightDistance=wheel.across*cb;
        wheel.x=p.x+frontDistance*sn+rightDistance*cs;
        wheel.z=p.z-frontDistance*cs+rightDistance*sn;
        const n=krContact.nearest(wheel.x,wheel.z,q.s);
        wheel.s=n.s;wheel.d=n.d;
        wheel.y=krContact.height(n,n.d);
      }
      const left=feet[0].y,right=feet[1].y,backL=feet[2].y,backR=feet[3].y;
      const yf=(left+right)*.5,yr=(backL+backR)*.5;
      p.y=(rear*yf+front*yr)/wheelbase;
      const a=Math.asin(clamp((yf-yr)/wheelbase,-.75,.75));
      const b=Math.asin(clamp(((right-left)/widths[0]+(backR-backL)/widths[1])/(4*Math.cos(a)),-.80,.80));
      const stable=Math.abs(a-pitch)+Math.abs(b-bank)<.00008;
      pitch=a;bank=b;
      if(stable)break;
    }
    p.bank=bank;p.slope=pitch;p.wet=0;
    p.material=krContact.material(p.s,p.d);
    p.surface=p.material==='grass'?'grass':'road';
    p.offWheels=0;p.concreteWheels=0;
    for(const wheel of feet){
      wheel.material=krContact.material(wheel.s,wheel.d);
      if(wheel.material==='grass')p.offWheels++;
      if(wheel.material==='concrete')p.concreteWheels++;
      wheel.travel=wheel.y-p.y-wheel.along*Math.sin(pitch)-wheel.across*Math.cos(pitch)*Math.sin(bank);
    }
  }
  function setPose(s,d,started){
    const q=sample(s);
    d=d??.5*(krOffset(q.s,'left')+krOffset(q.s,'right'));
    Object.assign(p,{x:q.x+q.rx*d,z:q.z+q.rz*d,yaw:Math.atan2(q.tx,-q.tz),s:q.s,d,
      speed:0,lateral:0,yawRate:0,gear:1,steer:0,brake:0,throttle:0,handbrake:0,
      shifting:0,pitch:0,roll:0,heave:0,rpm:baseRPM,slip:0,wheelspin:0,impact:0,
      wrongWay:false,started,timing:false,lap:1,lapTime:0,lastLap:0,finishAge:999,
      delta:0,lastDelta:0,personalBest:false,checkpoint:0,bank:0,slope:0,
      pit:pitState(),rail:null,railHits:0});
    if(hybrid)Object.assign(p,{energy:4,das:0,drs:0,drsReady:false,boost:0,harvest:0,deployed:0,recovered:0});
    if(x01)Object.assign(p,{energy:6,heat:32,boost:0,harvest:0,fan:.38,wing:0,mode:0,thermalCut:false});
    vx=vz=phase=slowTime=lockout=reverseTime=pitchV=rollV=heaveV=ax=ay=0;
    attitude(q,true);prevSlope=p.slope;prevBank=p.bank;
  }
  function reset(){setPose(28,null,false)}
  function place(s,d){setPose(s,d,true)}
  function pitRequest(){return false}
  function hit(nx,nz,overlap,dt){
    const f=Math.sin(p.yaw)*nx-Math.cos(p.yaw)*nz;
    const r=Math.cos(p.yaw)*nx+Math.sin(p.yaw)*nz;
    p.x+=nx*(overlap+.001);p.z+=nz*(overlap+.001);
"""

STEP = r"""  function contacts(h){
    const prior=p.rail;
    p.rail=null;
    // A chassis can touch two adjacent pieces of a curved beam at once.
    for(let pass=0;pass<4;pass++){
      const edge=krRailContact(p,centreOffset,halfLength,halfWidth,radius);
      if(!edge)break;
      if(!pass){
        p.rail=edge.name;
        if(prior!==edge.name)p.railHits++;
      }
      hit(edge.nx,edge.nz,edge.depth,h);
    }
    const q=nearRoad(p.x,p.z);
    const ds=q.s-p.s;
    if((q.s<=10&&q.along<0)||(q.s>=trackLength&&q.along>0)){
      // Open ends: stop safely instead of teleporting across the survey.
      p.x-=q.tx*q.along;p.z-=q.tz*q.along;
      vx=vz=p.yawRate=0;
    }
    p.s=q.s;p.d=q.d;
    attitude(q);
    p.speed=Math.sin(p.yaw)*vx-Math.cos(p.yaw)*vz;
    p.lateral=Math.cos(p.yaw)*vx+Math.sin(p.yaw)*vz;
    const alignment=Math.sin(p.yaw)*q.tx-Math.cos(p.yaw)*q.tz;
    if((alignment<-.25&&Math.abs(p.speed)>1.7)||(ds<-.009&&p.speed<-1.5))reverseTime+=h;
    else reverseTime=Math.max(0,reverseTime-3*h);
    p.wrongWay=reverseTime>.5;
  }
"""

LOAD = r"""    // Normal reaction supplied by gravity and the inward component
    // of the bank. Aerodynamic loading is already included in grip.
    const loadFactor=clamp(Math.cos(p.slope)*Math.cos(p.bank)-u*w*Math.sin(p.bank)/g,.55,1.85);
    const mu0=paved?grip*(race&&p.lockup ? .63 : 1):(grass?.485:.55);
    const mu=mix(mu0,.485,paved?p.offWheels*.25:0)*(1+(loadFactor-1)/(1+down));"""

PROJECT = r"""    // Resolve chassis-frame speeds in the horizontal plane using
    // the same rotation order as the displayed chassis.
    const forward=uu*Math.cos(p.slope)-vv*Math.sin(p.bank)*Math.sin(p.slope);
    const across=vv*Math.cos(p.bank);
    p.x+=h*(forward*sn+across*cs);p.z+=h*(-forward*cs+across*sn);"""


HOLD = r"""    vv+=(kr*rear-vv)*low*ease(41,h);
    // Static friction holds a stopped car against gravity on the bank.
    // Retain the existing brake-to-reverse transition and drifting at speed.
    if((hand||braking)&&!pedal&&Math.abs(uu)<.23&&Math.abs(vv)<.15&&Math.abs(r)<.08&&
       Math.hypot(Math.tan(p.slope),Math.tan(p.bank))<mu){
      uu=vv=r=0;
    }"""
