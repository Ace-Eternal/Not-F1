// Invert every road vertex, drive into metal beams from both sides of the course,
// and independently test an oriented rounded vehicle body after resolving each contact.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {K,runFinish,krOffset,start,runStep,held,nearRoad,roadY,krRailContact,names}=require('./runtime.cjs');
const dt=1/120,active=model=>start(names.indexOf(model),false).dynamics;
function finite(p){for(const n of ['x','y','z','s','bank','slope','yaw','speed','yawRate','lateral','rpm','pitch','roll','heave'])assert(Number.isFinite(p[n]),n+':'+p[n])}
const n=K.s.length,cols=K.d.length/n;
const err={vertices:K.d.length,sMax:0,dMax:0,yMax:0,directYMax:0};
const values=[];
for(let i=0;i<n;i++){
 for(let j=0;j<cols;j++){
   const idx=i*cols+j, x=K.road[3*idx],y=K.road[3*idx+1],z=K.road[3*idx+2],d=K.d[idx];
   const r=nearRoad(x,z),delta=Math.abs(roadY(r.s,r.d)-y);
   err.sMax=Math.max(err.sMax,Math.abs(r.s-K.s[i]));
   err.dMax=Math.max(err.dMax,Math.abs(r.d-d));
   err.yMax=Math.max(err.yMax,delta);
   err.directYMax=Math.max(err.directYMax,Math.abs(roadY(K.s[i],d)-y));
   values.push(delta)
 }
}
err.yP95=values.sort((a,b)=>a-b)[Math.floor(.95*values.length)];
console.log('Geometry, metres',err);
assert(err.directYMax<.000001 && err.yMax<.001 && err.sMax<.001);
const models=names;
const ofs={sf26:.025,w14:.5155455,rb20:.358,x01:.247,mp421:.323,w17:.169,mac26:.273429,rb22:.2395,r26:.24,'r26-27':.256,w11:.356,e20:.323}
let tests=0,contacts=0,issue=[],penetrations=[],maxHeave=0,maxResidual=0;
for(let car of models){
 const drive=active(car),p=drive.state,ch=drive.chassis;
 for(const s of [27,50,70,90,117,124,145,156,176,181,216,230,243,251,260,278,295,312,330,341,365,388,398,409,436,458,471,490])
 for(const side of s>=199&&s<363?[1]:[-1,1]){
   for(const speed of [13,29,60,85])for(const angle of [.64,Math.PI/2]){
    tests++;
    drive.place(s)
    p.speed=speed;p.yaw+=side*angle;
    let struck=0,first=null;
    for(let i=0;i<280;i++){
       drive.step(dt,new Set(['KeyW']));
       finite(p);
       maxHeave=Math.max(maxHeave,Math.abs(p.heave));
       if(p.rail){
        if(first===null){first=i;contacts++;}
        struck++;
        const r=krRailContact(p,ofs[car],ch.halfLength,ch.halfWidth,ch.radius);
        if(r){maxResidual=Math.max(maxResidual,r.depth);penetrations.push([r.depth,car,s,side,speed,angle,p.s,p.d,p.railHits,p.impact]);}
       }
       if(first!==null&&i>first+15)break;
    }
    if(!struck||side===1&&p.d>13||side===-1&&p.d< -14)issue.push([car,s,side,speed,angle,p.s,p.d,p.railHits,p.impact]);
   }
 }
}

const impact={models,tests,contacts,issues:issue.length,penetrations:penetrations.length,maxResidual,maxHeave};
console.log('Impacts',impact,issue.slice(0,2),penetrations.slice(0,2));
assert.equal(contacts,tests);assert.equal(issue.length,0);assert.equal(penetrations.length,0);
for(const [i,name] of names.entries()){
 const {dynamics,state:p,run}=start(i,false);
 assert.equal(p.started,false);
 held.add('KeyS');
 for(let t=0;t<120*7;t++){runStep(dt);finite(p);assert(p.s>=10 && p.s<=28.1)}
 assert(p.s<10.2 && p.gear<0 && !run.ended,name+' reverse at start');
 dynamics.reset();assert.equal(p.s,28);assert.equal(p.speed,0);assert.equal(p.railHits,0);assert.equal(p.started,false);
 dynamics.place(245,krOffset(245,'left')-4);held.clear();runStep(dt);
 assert(!run.valid && p.offWheels===4,name+' off-course');
 dynamics.place(runFinish-.02);p.speed=15;held.add('KeyW');runStep(dt);
 assert(run.ended && !run.valid && !run.record,'shortcut must not be a personal best');
}
fs.writeFileSync('../checks/contacts.json',JSON.stringify({gridMetres:err,impact,boundaries:names.length,resetAndShortcut:true},null,2)+'\n');
