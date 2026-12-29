// World metres: east, elevation, south. The last measured cross section
// repeats station zero. Timing, wheel probes and cameras share the same wrap.
const trackLength=20832;
function wrapStation(s){return s>=0&&s<trackLength?s:s-Math.floor(s/trackLength)*trackLength}
function stationDelta(to,from){
 const ds=to-from;
 return Math.abs(ds)<trackLength*.5?ds:wrapStation(ds+trackLength*.5)-trackLength*.5;
}
const krContact=(()=>{
 let survey;
 const cell=(x,z)=>Math.floor(x/8)+65536*Math.floor(z/8);
 function index(){
   if(survey)return survey;
   const n=K.s.length,cols=K.d.length/n;
   if(cols!==123||K.road.length!==3*n*cols||K.s[0]!==0||K.s[n-1]!==trackLength)
     throw Error('Nordschleife: unexpected survey dimensions');
   const x=new Float64Array(n),z=new Float64Array(n);
   const rx=new Float64Array(n),rz=new Float64Array(n);
   const coarse=[],roadGrid=new Map(),railGrid=new Map();
   let next=-1;
   for(let i=0;i<n;i++){
     if(i&&K.s[i]<=K.s[i-1])throw Error('Road station order at row '+i);
     const a=i*cols,b=a+cols-1;
     const dx=K.road[3*b]-K.road[3*a],dz=K.road[3*b+2]-K.road[3*a+2],length=Math.hypot(dx,dz);
     if(!(length>2))throw Error('Road width at row '+i);
     // Preserve the affine survey map P = origin + d * R, including the
     // tiny scale error in the Float32 coordinates several km from origin.
     // Normalising R prematurely can shift a vertex past the end of the
     // apron, where even a fraction of a mm may lie in a steep verge cell.
     const span=K.d[b]-K.d[a];
     rx[i]=dx/span;rz[i]=dz/span;
     x[i]=K.road[3*a]-rx[i]*K.d[a];
     z[i]=K.road[3*a+2]-rz[i]*K.d[a];
     if(K.s[i]>=next||i===n-1){
       coarse.push(i);next=K.s[i]+3;
       const key=cell(x[i],z[i]);
       if(!roadGrid.has(key))roadGrid.set(key,[]);
       roadGrid.get(key).push(i);
     }
   }
   // Both rail paths have a point per station. Their bases also close the
   // grass strip outside the last measured pavement vertex on either side.
   const edges={};
   for(const name of ['inner','outer']){
     const vertices=K[name],base=K[name+'Base'];
     if(vertices.length!==n*3||base&&base.length!==n)throw Error(name+' guardrail dimensions');
     const d=new Float32Array(n),y=new Float32Array(n);
     edges[name]={d,y};
     for(let i=0;i<n;i++){
       const j=i*3,ax=vertices[j],az=vertices[j+2];
       d[i]=((ax-x[i])*rx[i]+(az-z[i])*rz[i])/(rx[i]*rx[i]+rz[i]*rz[i]);
       y[i]=base?base[i]:vertices[j+1]-1.12;
       if(i===n-1||K[name+'Flags']&&!(K[name+'Flags'][i]&1))continue;
       addRail(name,i,ax,az,vertices[j+3],vertices[j+5]);
     }
   }
   // Recessed returns protect access openings. Leave the unguarded parts open.
   const returns=K.railReturns;
   for(let i=0;returns&&i+6<returns.length;i+=7){
     const row=lower(K.s,wrapStation(returns[i]),0,n-1);
     addRail('return',row,returns[i+1],returns[i+3],returns[i+4],returns[i+6]);
   }
   function addRail(name,i,ax,az,bx,bz){
       const length=Math.hypot(bx-ax,bz-az);
       if(length<1e-5)return;
       const seg={name,i,x:(ax+bx)*.5,z:(az+bz)*.5,tx:(bx-ax)/length,tz:(bz-az)/length,span:length*.5};
       for(let u=Math.floor((Math.min(ax,bx)-4)/8);u<=Math.floor((Math.max(ax,bx)+4)/8);u++)
         for(let v=Math.floor((Math.min(az,bz)-4)/8);v<=Math.floor((Math.max(az,bz)+4)/8);v++){
           const key=u+v*65536;
           if(!railGrid.has(key))railGrid.set(key,[]);
           railGrid.get(key).push(seg);
         }
   }
   return survey={x,z,rx,rz,n,cols,coarse,edges,roadGrid,railGrid};
 }
 function lower(A,v,i,j){
   while(i+1<j){const t=(i+j)>>>1;if(A[t]<=v)i=t;else j=t}
   return i;
 }
 function offset(st,name){
   const s=wrapStation(st),i=lower(K.s,s,0,K.s.length-1),a=K[name];
   return mix(a[i],a[i+1],(s-K.s[i])/(K.s[i+1]-K.s[i]));
 }
 function frame(st){
   const a=index(),s=wrapStation(st),i=lower(K.s,s,0,a.n-1);
   const f=(s-K.s[i])/(K.s[i+1]-K.s[i]);
   const ux=mix(a.rx[i],a.rx[i+1],f),uz=mix(a.rz[i],a.rz[i+1],f);
   const inv=1/Math.sqrt(ux*ux+uz*uz);
   return {s,i,f,x:mix(a.x[i],a.x[i+1],f),z:mix(a.z[i],a.z[i+1],f),
           tx:uz*inv,tz:-ux*inv,rx:ux*inv,rz:uz*inv,dPerMetre:inv};
 }
 function nearest(x,z,seed){
   const a=index();
   let s=seed;
   if(s==null){
     let best=Infinity;
     function search(candidates){
       if(!candidates)return;
       for(const i of candidates){
         const dx=x-a.x[i],dz=z-a.z[i],r=dx*dx+dz*dz;
         if(r<best){best=r;s=K.s[i]}
       }
     }
     const key=cell(x,z);
     for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)search(a.roadGrid.get(key+i+j*65536));
     if(best>16*16)search(a.coarse);
   }
   let q;
   // The station parameter is not arc length away from the centre. Include
   // the varying transverse basis in the inverse of each measured strip.
   for(let t=0;t<=5;t++){
     q=frame(s);
     const dx=x-q.x,dz=z-q.z,i=q.i;
     const d=(dx*q.rx+dz*q.rz)*q.dPerMetre,error=dx*q.tx+dz*q.tz;
     q.d=d;q.along=error;
     if(Math.abs(error)<.0000001)break;
     const du=(a.x[i+1]-a.x[i])*q.tx+(a.z[i+1]-a.z[i])*q.tz;
     const dr=(a.rx[i+1]-a.rx[i])*q.tx+(a.rz[i+1]-a.rz[i])*q.tz;
     const step=error*(K.s[i+1]-K.s[i])/Math.max(.0001,du+d*dr);
     s=q.s+clamp(step,-7,7);
   }
   return q;
 }
 function height(q,d){
   const {cols,edges}=index(),i=q.i*cols,last=i+cols-1;
   const D=K.d,R=K.road,f=q.f;
   let a=i,b=last,da=mix(D[i],D[i+cols],f),db=mix(D[last],D[last+cols],f);
   if(d<da||d>db){
     const left=d<da,k=left?i:last,edge=left?da:db;
     const rail=left?edges.inner:edges.outer,m=q.i;
     const rd=mix(rail.d[m],rail.d[m+1],f),ry=mix(rail.y[m],rail.y[m+1],f);
     const y=mix(R[3*k+1],R[3*(k+cols)+1],f);
     // Some beams stand on the paved apron. There is then no grass strip
     // to interpolate between the outside edge and the foot of the beam.
     const gap=Math.max(0,left?edge-rd:rd-edge);
     const outside=Math.abs(d-edge);
     if(gap>0&&outside<=gap)return mix(y,ry,outside/gap);
     const verge=gap>0?ry:y;
     if(!K.groundHeight)return verge;
     return mix(verge,K.groundHeight(q.x+q.rx*d/q.dPerMetre,q.z+q.rz*d/q.dPerMetre),smooth(0,.45,outside-gap));
   }
   while(a+1<b){
     const m=(a+b)>>>1,v=mix(D[m],D[m+cols],f);
     if(v<=d){a=m;da=v}else{b=m;db=v}
   }
   const w=clamp((d-da)/Math.max(.000001,db-da),0,1),l=3*a+1,r=l+3,c=3*cols;
   return mix(mix(R[l],R[r],w),mix(R[l+c],R[r+c],w),f);
 }
 function terrain(x,z){
   if(K.groundHeight)return K.groundHeight(x,z);
   const q=nearest(x,z);return height(q,q.d);
 }
 function sample(s){
   const q=frame(s),a=frame(q.s-.85),b=frame(q.s+.85);
   const span=Math.max(.1,Math.hypot(b.x-a.x,b.z-a.z));
   q.y=height(q,0);
   q.k=(a.tx*b.tz-a.tz*b.tx)/span;
   q.slope=Math.atan2(height(b,0)-height(a,0),span);
   q.bank=Math.atan2(height(q,.75)-height(q,-.75),1.5);
   return q;
 }
 function slab(st,d){
   const s=wrapStation(st),inside=j=>j?.length&&s>=j[0]&&s<=j[j.length-1];
   if(!inside(K.joints)&&!inside(K.littleJoints))return false;
   const ci=offset(s,'ci'),co=offset(s,'co');
   return d>=Math.min(ci,co)&&d<=Math.max(ci,co);
 }
 function material(st,d){
   const s=wrapStation(st);
   if(!K.style)return d<offset(s,'left')||d>offset(s,'right')?'grass':slab(s,d)?'concrete':'asphalt';
   const cols=index().cols,i=lower(K.s,s,0,K.s.length-1),base=i*cols;
   const f=(s-K.s[i])/(K.s[i+1]-K.s[i]),D=K.d;
   let a=base,b=base+cols-1;
   if(d<mix(D[a],D[a+cols],f)||d>mix(D[b],D[b+cols],f))return 'grass';
   while(a+1<b){
     const m=(a+b)>>>1;
     if(mix(D[m],D[m+cols],f)<=d)a=m;else b=m;
   }
   const id=K.style[(a-i)*4+3];
   return id===1||id===4?'concrete':id===6?'grass':id===2||id===3?'kerb':'asphalt';
 }
 function jointDistance(st){
   const s=wrapStation(st);
   function distance(J){
     if(!J?.length)return Infinity;
     const i=lower(J,s,0,J.length-1);
     return Math.min(Math.abs(stationDelta(s,J[i])),Math.abs(stationDelta(s,J[Math.min(i+1,J.length-1)])),
                     Math.abs(stationDelta(s,J[0])),Math.abs(stationDelta(s,J[J.length-1])));
   }
   return Math.min(distance(K.joints),distance(K.littleJoints));
 }
 return {index,offset,frame,nearest,height,terrain,sample,slab,material,jointDistance};
})();
function sample(s){return krContact.sample(s)}
function nearRoad(x,z,seed){return krContact.nearest(x,z,seed)}
function krOffset(s,name){return krContact.offset(s,name)}
function roadY(s,d){return krContact.height(krContact.frame(s),d)}
function ground(x,z){return krContact.terrain(x,z)}
function surfaceAt(s,d){return krContact.material(s,d)==='grass'?'grass':'road'}
function karOnSlab(s,d){return krContact.slab(s,d)}
function karJointDistance(s){return krContact.jointDistance(s)}
function wetness(){return 0}
function serviceLift(){return 0}
function pitState(){
  return {practice:false,request:false,guiding:false,lane:false,limited:false,
          service:0,stops:0,done:false,exitAge:99,manual:false,visit:false,missed:false,box:true,from:null};
}

// Resolve low beams against a longitudinally offset, round-corner body.
// Work in the vehicle frame, including both polyline end caps. Check both
// sides of the lap seam and each endpoint of curved sections.
function krRailContact(p,offset,halfLength,halfWidth,radius){
  const sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
  const cx=p.x+offset*sn,cz=p.z-offset*cs;
  const list=krContact.index().railGrid.get(Math.floor(cx/8)+65536*Math.floor(cz/8));
  if(!list)return null;
  let result=null,depth=0;
  const r=radius+.045;
  const reach=halfLength+halfWidth+r+.4;
  for(const seg of list){
    const dx=cx-seg.x,dz=cz-seg.z;
    if(dx*dx+dz*dz>(reach+seg.span)**2)continue;
    // A nearby parallel section or another road level is not this wall.
    if(Math.abs(stationDelta(K.s[seg.i],p.s))>Math.max(30,seg.span+8))continue;
    // Closest separating axis among body sides, beam normal and the
    // rounded-corner-to-endpoint vector (if the endpoint is outside).
    const x=dx*sn-dz*cs,y=dx*cs+dz*sn;
    const u=seg.tx*sn-seg.tz*cs,v=seg.tx*cs+seg.tz*sn;
    let pen=halfLength+r+seg.span*Math.abs(u)-Math.abs(x);
    if(pen<=depth)continue;
    let nx=x<0?-1:1,ny=0;
    const py=halfWidth+r+seg.span*Math.abs(v)-Math.abs(y);
    if(py<=depth)continue;
    if(py<pen){pen=py;nx=0;ny=y<0?-1:1}
    const normal=v*x-u*y;
    const pn=halfLength*Math.abs(v)+halfWidth*Math.abs(u)+r-Math.abs(normal);
    if(pn<=depth)continue;
    if(pn<pen){pen=pn;nx=normal<0?-v:v;ny=normal<0?u:-u}
    for(let side=-1;side<=1;side+=2){
      const a=x+side*u*seg.span,b=y+side*v*seg.span;
      const hx=a-clamp(a,-halfLength,halfLength),hy=b-clamp(b,-halfWidth,halfWidth);
      const mag=hx*hx+hy*hy;
      if(mag<1e-10)continue;
      const inv=1/Math.sqrt(mag),rx=hx*inv,ry=hy*inv;
      const pr=halfLength*Math.abs(rx)+halfWidth*Math.abs(ry)+r+
        seg.span*Math.abs(u*rx+v*ry)-Math.abs(x*rx+y*ry);
      if(pr<pen){pen=pr;nx=rx;ny=ry}
      if(pen<=depth)break;
    }
    if(pen>depth){
      depth=pen;
      result={depth,nx:nx*sn+ny*cs,nz:-nx*cs+ny*sn,side:ny,name:seg.name};
    }
  }
  return result;
}
