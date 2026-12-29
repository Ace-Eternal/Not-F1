// Station is the original nonuniform metre coordinate of Karussell.blend.
// The additional rows on each side of a slab joint are only millimetres apart.
const trackLength=516;
const krContact=(()=>{
  let survey;
  function index(){
    if(survey)return survey;
    const n=K.s.length,cols=K.d.length/n;
    if(cols!==123||K.road.length!==3*n*cols||K.s[0]!==10||K.s[n-1]!==trackLength)
      throw Error('Karussell: unexpected survey grid');
    const x=new Float64Array(n),z=new Float64Array(n);
    const rx=new Float64Array(n),rz=new Float64Array(n);
    const railGrid=new Map();
    // Use the measured cross section to recover d=0. It is not halfway
    // across the pavement: in the bowl this line is close to the concrete.
    for(let i=0;i<n;i++){
      const a=i*cols,b=a+cols-1;
      const dx=K.road[3*b]-K.road[3*a],dz=K.road[3*b+2]-K.road[3*a+2];
      const r=1/Math.hypot(dx,dz);
      rx[i]=dx*r;rz[i]=dz*r;
      x[i]=K.road[3*a]-rx[i]*K.d[a];
      z[i]=K.road[3*a+2]-rz[i]*K.d[a];
    }
    const coarse=[];
    let next=-Infinity;
    for(let i=0;i<n;i++)if(K.s[i]>=next||i===n-1){
      coarse.push(i);next=K.s[i]+4;
    }
    // Each 4 m cell stores the segments within one chassis half-diagonal.
    for(const name of ['outer','entry','exit']){
      const vertices=K[name];
      for(let j=0;j<vertices.length-3;j+=3){
        const ax=vertices[j],az=vertices[j+2],bx=vertices[j+3],bz=vertices[j+5];
        const length=Math.hypot(bx-ax,bz-az);
        if(length<1e-5)continue;
        const seg={name,x:(ax+bx)*.5,z:(az+bz)*.5,tx:(bx-ax)/length,tz:(bz-az)/length,span:length*.5};
        for(let u=Math.floor((Math.min(ax,bx)-4)/4);u<=Math.floor((Math.max(ax,bx)+4)/4);u++)
          for(let v=Math.floor((Math.min(az,bz)-4)/4);v<=Math.floor((Math.max(az,bz)+4)/4);v++){
            const key=u+v*65536;
            if(!railGrid.has(key))railGrid.set(key,[]);
            railGrid.get(key).push(seg);
          }
      }
    }
    return survey={x,z,rx,rz,n,cols,coarse,railGrid};
  }
  function lower(A,v,i,j){
    while(i+1<j){const t=(i+j)>>>1;if(A[t]<=v)i=t;else j=t}
    return i;
  }
  function offset(s,name){
    const i=lower(K.s,s,0,K.s.length-1),a=K[name];
    return mix(a[i],a[i+1],clamp((s-K.s[i])/(K.s[i+1]-K.s[i]),0,1));
  }
  function frame(st){
    const a=index(),s=clamp(st,10,trackLength),i=lower(K.s,s,0,a.n-1);
    const f=(s-K.s[i])/(K.s[i+1]-K.s[i]);
    const ux=mix(a.rx[i],a.rx[i+1],f),uz=mix(a.rz[i],a.rz[i+1],f);
    const inv=1/Math.sqrt(ux*ux+uz*uz);
    return {s,i,f,x:mix(a.x[i],a.x[i+1],f),z:mix(a.z[i],a.z[i+1],f),
            tx:uz*inv,tz:-ux*inv,rx:ux*inv,rz:uz*inv};
  }
  function nearest(x,z,seed){
    const a=index();
    let s=seed;
    if(s==null){
      let best=Infinity;
      for(let j=0;j<a.coarse.length;j++){
        const i=a.coarse[j],dx=x-a.x[i],dz=z-a.z[i],r=dx*dx+dz*dz;
        if(r<best){best=r;s=K.s[i]}
      }
    }
    let q;
    // Newton projection using the derivative of the local station frame.
    // This accounts for the different arc lengths of the near and far edges.
    for(let t=0;t<=4;t++){
      q=frame(s);
      const dx=x-q.x,dz=z-q.z,i=q.i;
      const d=dx*q.rx+dz*q.rz,error=dx*q.tx+dz*q.tz;
      q.d=d;q.along=error;
      if(Math.abs(error)<.000025||t===4)break;
      const du=(a.x[i+1]-a.x[i])*q.tx+(a.z[i+1]-a.z[i])*q.tz;
      const dr=(a.rx[i+1]-a.rx[i])*q.tx+(a.rz[i+1]-a.rz[i])*q.tz;
      const step=error*(K.s[i+1]-K.s[i])/Math.max(.0001,du+d*dr);
      s=clamp(s+clamp(step,-7,7),10,trackLength);
      if(s===q.s)break;
    }
    return q;
  }
  function terrain(x,z){
    // H has +north along the row axis. The render frame uses south-positive Z.
    const u=clamp((x+140)*4-.5,0,1279),v=clamp((140-z)*4-.5,0,1279);
    const i=Math.min(1278,Math.floor(u)),j=Math.min(1278,Math.floor(v)),k=j*1280+i,H=K.ground;
    return mix(mix(H[k],H[k+1],u-i),mix(H[k+1280],H[k+1281],u-i),v-j);
  }
  function height(q,d){
    const {cols}=index(),i=q.i*cols,last=i+cols-1;
    const D=K.d,R=K.road;
    // Locate the cell using the interpolated offsets for the two bounding
    // sections, so the wheel follows the actual strip even as its width changes.
    const lo=mix(D[i],D[i+cols],q.f),hi=mix(D[last],D[last+cols],q.f);
    const margin=Math.max(lo-d,d-hi,0);
    if(margin>.33)return terrain(q.x+q.rx*d,q.z+q.rz*d);
    let a=i,b=last,da=lo,db=hi;
    while(a+1<b){
      const m=(a+b)>>>1,v=mix(D[m],D[m+cols],q.f);
      if(v<=d){a=m;da=v}else{b=m;db=v}
    }
    const w=clamp((d-da)/(db-da),0,1),l=3*a+1,r=l+3,c=3*cols;
    const y=mix(mix(R[l],R[r],w),mix(R[l+c],R[r+c],w),q.f);
    if(!margin)return y;
    return mix(y,terrain(q.x+q.rx*d,q.z+q.rz*d),smooth(0,.33,margin));
  }
  function sample(s){
    const q=frame(s),a=frame(q.s-.85),b=frame(q.s+.85);
    q.y=height(q,0);
    q.k=(a.tx*b.tz-a.tz*b.tx)/(b.s-a.s);
    q.slope=Math.atan2(height(b,0)-height(a,0),b.s-a.s);
    q.bank=Math.atan2(height(q,.75)-height(q,-.75),1.5);
    return q;
  }
  function slab(s,d){
    const J=K.joints;
    return s>=J[0]&&s<=J[J.length-1]&&d>=offset(s,'ci')&&d<=offset(s,'co');
  }
  function material(s,d){
    if(K.style){
      // Use the packed material ID of the very cell rendered by Three.js.
      // The dark expansion joints count as concrete, the painted edge line as road.
      const cols=index().cols,i=lower(K.s,s,0,K.s.length-1),base=i*cols;
      const f=clamp((s-K.s[i])/(K.s[i+1]-K.s[i]),0,1),D=K.d;
      let a=base,b=base+cols-1;
      if(d<mix(D[a],D[a+cols],f)||d>mix(D[b],D[b+cols],f))return 'grass';
      while(a+1<b){
        const m=(a+b)>>>1;
        if(mix(D[m],D[m+cols],f)<=d)a=m;else b=m;
      }
      const id=K.style[(a-i)*4+3];
      return id===1||id===4?'concrete':id===6?'grass':id===2||id===3?'kerb':'asphalt';
    }
    const left=offset(s,'left'),right=offset(s,'right');
    if(d<left-.076||d>right+.076){
      if(d<left){
        const verge=(s>=207&&s<340)?.61:1.08;
        return left-d<=verge?'kerb':'grass';
      }
      return d<=right+1.08?'kerb':'grass';
    }
    return slab(s,d)?'concrete':'asphalt';
  }
  function jointDistance(s){
    const J=K.joints,i=lower(J,s,0,J.length-1);
    return Math.min(Math.abs(s-J[i]),Math.abs(s-J[i+1]));
  }
  return {index,offset,frame,nearest,height,terrain,sample,slab,material,jointDistance};
})();
function sample(s){return krContact.sample(s)}
function nearRoad(x,z){return krContact.nearest(x,z)}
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
// Work in the vehicle frame, including both polyline end caps. No virtual
// wall spans the real gap between the infield access barriers.
function krRailContact(p,offset,halfLength,halfWidth,radius){
  const sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);
  const cx=p.x+offset*sn,cz=p.z-offset*cs;
  const list=krContact.index().railGrid.get(Math.floor(cx/4)+65536*Math.floor(cz/4));
  if(!list)return null;
  let result=null,depth=0;
  const r=radius+.045;
  const reach=halfLength+halfWidth+r+.4;
  for(const seg of list){
    const dx=cx-seg.x,dz=cz-seg.z;
    if(dx*dx+dz*dz>reach*reach)continue;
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
