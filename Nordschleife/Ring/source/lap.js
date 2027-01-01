// Manual laps, practice entries and the demonstration share one 120 Hz
// simulation. The only place that moves a stationary car is an explicit reset.
const ringGate=100;
function startRing(station=0,auto=false){
 const spawn=wrapStation(Number.isFinite(station)?station:0);
 options.watch=!!auto;
 dynamics.reset(spawn,guide.at(spawn).d);
 state=dynamics.state;state.steeringMode=speedProfile;
 const timing=spawn===0;
 run={spawn,elapsed:0,timing,ended:false,valid:timing&&!auto,reason:auto?'示范驾驶':timing?'':'分段练习',
      next:ringGate,progress:spawn,previous:spawn,top:0,enter:null,exit:null,assist,
      best:getBest(),lap:1,completed:0,last:0,lastValid:false,lastReason:'',record:false,showTime:0};
 state.checkpointCount=Math.ceil(trackLength/ringGate);
 state.best=run.best;state.timing=timing;
 held.krPower=1;held.krBrake=0;
 return run;
}
function ringInvalid(reason){
 if(run.valid){run.valid=false;run.reason=reason}
}
function setRingDemo(on){
 options.watch=!!on;
 if(on)ringInvalid('示范驾驶');
 else if(!state.started&&run.timing){
   run.valid=true;run.reason='';run.assist=assist;run.best=getBest();
 }
 held.krPower=1;held.krBrake=0;
}
function ringCross(v,after){
 if(run.timing){
   if(run.next<trackLength)ringInvalid('跳过计时点');
   run.last=run.elapsed-after;
   run.lastValid=run.valid&&!options.watch;
   run.lastReason=run.lastValid?'':run.reason;
   run.lastTop=run.top;run.lastEnter=run.enter;run.lastExit=run.exit;
   run.record=run.lastValid&&(!run.best||run.last<run.best);
   run.completed++;run.lap++;run.showTime=5;
   v.lastLap=run.last;v.lastDelta=run.best?run.last-run.best:0;
   v.personalBest=run.record;v.finishAge=0;
   if(run.record){run.best=run.last;storeSetting(recordName(),run.best)}
   if(typeof window!=='undefined')window.dispatchEvent(new CustomEvent('nordschleife-lap',{detail:{
     lap:run.completed,time:run.last,valid:run.lastValid,reason:run.lastReason,
     model:carKeys[selection],best:run.record,topKmh:run.lastTop*3.6
   }}));
 }
 // Reset lap budgets, never battery charge, speed or pose.
 if(v.hybrid)v.deployed=v.recovered=0;
 run.timing=true;run.next=ringGate;run.elapsed=after;
 run.valid=!options.watch;run.reason=options.watch?'示范驾驶':'';
 run.progress=v.s;run.top=Math.max(0,v.speed);run.assist=assist;
 run.enter=run.exit=null;
 v.lap=run.lap;v.timing=true;v.checkpoint=0;v.best=run.best;
}
function runStep(h){
 const v=state,prev=v.s;
 const auto=options.watch?guide.command(v,dynamics.chassis):null;
 held.krBrake=0;held.krPower=1;
 // The optional brake assist only modulates pedals while the driver asks
 // for forward power. Steering, coasting and reversing stay entirely manual.
 if(assist&&!auto&&v.speed>4&&(held.has('KeyW')||held.has('ArrowUp'))){
   const pedals=guide.pedals(v);
   held.krPower=pedals.gas;held.krBrake=pedals.brake;
 }
 dynamics.step(h,held,auto);
 if(!v.started)return;
 const ds=stationDelta(v.s,prev);
 const jumped=Math.abs(stationDelta(prev,run.previous))>.01 ||
              Math.abs(ds)>Math.max(3,1+2*h*Math.hypot(v.speed,v.lateral));
 run.previous=v.s;
 run.showTime=Math.max(0,run.showTime-h);
 v.finishAge+=h;
 if(options.watch)ringInvalid('示范驾驶');
 if(run.assist!==assist){
   if(run.elapsed>0)ringInvalid('途中切换制动辅助');
   run.assist=assist;run.best=getBest();v.best=run.best;
 }
 if(jumped)ringInvalid('跳过计时点');
 if(v.offWheels===4)ringInvalid('四轮离开赛道');
 if(v.wrongWay)ringInvalid('逆向行驶');
 // Signed progress prevents reversals across T13 from awarding a lap or
 // resetting the timer. Only a full forward circuit may close a timed lap.
 const crossed=ds>0&&prev>v.s;
 const after=crossed?clamp(v.s/ds,0,1)*h:0;
 if(run.timing){
   const before=run.progress;
   run.progress+=ds;
   if(jumped)run.progress=v.s;
   if(run.progress>=run.next){
     if(before>=run.next||run.progress>=run.next+ringGate)ringInvalid('跳过计时点');
     do{run.next+=ringGate}while(run.next<trackLength&&run.progress>=run.next);
     v.checkpoint=run.next/ringGate-1;
   }
   if(K.joints?.length){
     const hit=gate=>before<gate&&run.progress>=gate&&ds>0;
     const time=gate=>run.elapsed+h*clamp((gate-before)/ds,0,1);
     const start=K.joints[0],end=K.joints[K.joints.length-1];
     if(run.enter==null&&hit(start))run.enter=time(start);
     if(run.exit==null&&hit(end))run.exit=time(end);
   }
   run.top=Math.max(run.top,v.speed);
   run.elapsed+=h;
 }
 if(!jumped&&crossed&&(!run.timing||run.progress>=trackLength-.001)){
   ringCross(v,after);
   if(v.offWheels===4)ringInvalid('四轮离开赛道');
 }
 v.lapTime=run.elapsed;
}
