// A common vertex table is shared by the road and four wheel contact.
// Coarser draws remove repetitions along low-curvature stretches, but
// preserve the centre groove, painted edges and both kerb transition rows.
function makeRingSite(){
 const T=THREE;
 exhibitionLight();
 const land=makeRingLand();
 const n=K.s.length,c=123,m=c-1,h=4096,pages=Math.ceil((n-1)/h);
 const u8=new Uint8Array(h*pages*m*4);
 for(let i=0;i<n-1;i++){
   const offset=((i%h)*pages+Math.floor(i/h))*m*4;
   u8.set(K.style.subarray(i*m*4,(i+1)*m*4),offset)
 }
 const style=new T.DataTexture(u8,pages*m,h,T.RGBAFormat);
 style.magFilter=style.minFilter=T.NearestFilter;style.generateMipmaps=false;style.needsUpdate=true;
 const surface=makePavingSurface(style),paving=surface.material(true);
 useTrackLight(paving,'road');
 const relief=addRoadsideRelief();
 const pos=K.road,metres=new Float32Array(n*c*2),cells=new Uint16Array(n*c*2);
 const normals=new Int16Array(n*c*3),phase=new Float32Array(n*c);
 const bowls=[K.joints,K.littleJoints];
 function cast(st){
    for(const j of bowls){
       if(st<j[0]-1.5||st>j[j.length-1]+1.5)continue;
       let i=0;
       while(i<j.length-2&&st>j[i+1])i++;
       return i+(st-j[i])/(j[i+1]-j[i])
    }
    return -3;
 }
 for(let i=0;i<n;i++){
    const before=i?i-1:n-2,after=i+1<n?i+1:1,st=K.s[i];
    phase.fill(cast(st),i*c,(i+1)*c);
    for(let j=0;j<c;j++){
       const k=i*c+j,index=3*k;
       cells[2*k]=j;cells[2*k+1]=i;
       metres[2*k]=st;metres[2*k+1]=K.d[k];
       const a=index-(j>0?3:0),b=index+(j+1===c?0:3);
       const l=3*(before*c+j),r=3*(after*c+j);
       const dx=pos[b]-pos[a],dy=pos[b+1]-pos[a+1],dz=pos[b+2]-pos[a+2];
       const tx=pos[r]-pos[l],ty=pos[r+1]-pos[l+1],tz=pos[r+2]-pos[l+2];
       const x=dy*tz-dz*ty,y=dz*tx-dx*tz,z=dx*ty-dy*tx;
       const scale=32766/Math.sqrt(Math.max(1.e-16,x*x+y*y+z*z));
       normals[index]=x*scale;normals[index+1]=y*scale;normals[index+2]=z*scale
    }
 }
 const attrs={position:new T.BufferAttribute(pos,3),normal:new T.BufferAttribute(normals,3,true),
    krMeter:new T.BufferAttribute(metres,2),uv:new T.BufferAttribute(cells,2),krJoint:new T.BufferAttribute(phase,1)};
 const required=new Set([0,2,4,6,8,9,12,13,14,22,38,54,109,110,111,113,115,117,119,120,122]);
 const columns=[1,4,12].map(inc=>Array.from({length:c},(_,i)=>i).filter(i=>required.has(i)||i%inc===0));
 const sections=[];
 function grid(first,last,level){
    const list=columns[level],step=[1,2,6][level];
    const strips=Math.ceil((last-first)/step);
    // Preserve both boundaries at all detail levels. Triangles fan from
    // the second column to every terrain vertex on the outside edge.
    const size=(strips*(list.length-1)+(last-first-strips))*6;
    const index=new Uint32Array(size);
    let k=0;
    for(let i=first;i<last;i+=step){
       const h=Math.min(last,i+step);
       for(let j=1;j<list.length;j++){
          const a=i*c+list[j-1],b=i*c+list[j],e=h*c+list[j-1],f=h*c+list[j];
          if(j===list.length-1){
             for(let v=b;v<f;v+=c){index[k++]=a;index[k++]=v;index[k++]=v+c}
          }else{index[k++]=a;index[k++]=b;index[k++]=f}
          if(j===1){
             for(let v=a;v<e;v+=c){index[k++]=v;index[k++]=f;index[k++]=v+c}
          }else{index[k++]=a;index[k++]=f;index[k++]=e}
       }
    }
    if(k!==size)throw Error("Incorrect verge index count");
    return new T.BufferAttribute(index,1)
 }
 // The level-zero indices for a sector are created only as it comes into
 // range. No duplicate world vertex arrays or normals are allocated.
 for(let i=0;i<n-1;){
    let last=i+1;
    while(last<n-1&&last-i<186&&K.s[last]-K.s[i]<76)last++;
    const geometry=new T.BufferGeometry();geometry.attributes={...attrs};
    const box=new T.Box3().setFromArray(pos.subarray(i*c*3,(last+1)*c*3));
    geometry.boundingSphere=box.getBoundingSphere(new T.Sphere());
    const mesh=new T.Mesh(geometry,paving);
    mesh.receiveShadow=true;mesh.matrixAutoUpdate=false;
    mesh.name='Nordschleife / '+Math.round(K.s[i])+' m';
    scene.add(mesh);sections.push({first:i,last,box,mesh,indices:[null,null,null]});i=last
 }
 return {update(cam,q,v){
   surface.update(v,q);relief(cam,q);land.update(cam,q,frame);
   for(const section of sections){
     const {mesh,indices,box,first,last}=section;
     const dist=box.distanceToPoint(cam.position);
     mesh.visible=dist<(q===2?1600:1150);
     if(!mesh.visible)continue;
     const level=dist<(q===2?100:q===1?58:30)?0:dist<(q===2?310:q===1?140:95)?1:2;
     if(!indices[level])indices[level]=grid(first,last,level);
     if(mesh.geometry.index!==indices[level])mesh.geometry.setIndex(indices[level]);
   }
 }};
}
