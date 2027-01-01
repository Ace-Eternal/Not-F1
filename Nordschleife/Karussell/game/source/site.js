// The saved mesh is shared by collision and drawing. Blender corners retain face material codes.
function makeKarussellSite(){
 const T=THREE;
 exhibitionLight();
 const N=K.s.length,C=K.d.length/N;
 const style=new T.DataTexture(K.style,C-1,N-1,T.RGBAFormat);
 style.magFilter=style.minFilter=T.NearestFilter;style.generateMipmaps=false;style.needsUpdate=true;
 const surface=makePavingSurface(style),finish=surface.material;
 const roadside=addRoadsideRelief();
 const g=new T.BufferGeometry();
 const p=K.road;
 const meters=new Float32Array(N*C*2),cell=new Float32Array(N*C*2),phases=new Float32Array(N*C);
 let slab=0;
 for(let i=0;i<N;i++){
    while(slab+2<K.joints.length&&K.s[i]>K.joints[slab+1])slab++;
    const phase=slab+(K.s[i]-K.joints[slab])/(K.joints[slab+1]-K.joints[slab]);
    phases.fill(phase,i*C,(i+1)*C);
 }
 g.setAttribute('krJoint',new T.BufferAttribute(phases,1));
 for(let i=0;i<N;i++)for(let j=0;j<C;j++){
   const k=i*C+j;cell[k*2]=j/(C-1);cell[k*2+1]=i/(N-1);
   meters[k*2]=K.s[i];meters[k*2+1]=K.d[k]
 }
 g.setAttribute('position',new T.BufferAttribute(p,3));
 g.setAttribute('krMeter',new T.BufferAttribute(meters,2));g.setAttribute('uv',new T.BufferAttribute(cell,2));
 function grid(from,last,inc=1){
   let indices=[];
   // Always preserve paint, joint and shoulder rows when thinning the distant surface.
   const keep=new Set([0,5,8,10,12,14,22,54,107,109,111,113,122]);
   const cols=Array.from({length:C},(_,k)=>k).filter(k=>keep.has(k)||k%inc===0);
   for(let i=from;i<last;){
     let m=Math.min(last,i+inc);
     for(let c=1;c<cols.length;c++){
       const a=i*C+cols[c-1],b=i*C+cols[c],e=m*C+cols[c-1],f=m*C+cols[c];
       indices.push(a,b,f,a,f,e);
     }
     i=m;
   }
   return new T.BufferAttribute(new Uint32Array(indices),1)
 }
 g.setIndex(grid(0,N-1));g.computeVertexNormals();
 const ribbon=finish(true),sections=[];
 useTrackLight(ribbon,"road");
 // Each draw has a tight bounding sphere. Distant sections use a lower density index buffer.
 for(let i=0;i<N-1;i+=120){
    const last=Math.min(i+120,N-1);
    const sub=new T.BufferGeometry();
    sub.attributes={...g.attributes};
    const box=new T.Box3().setFromArray(p.subarray(i*C*3,(last+1)*C*3));
    sub.boundingSphere=box.getBoundingSphere(new T.Sphere());
    const indices=[grid(i,last),grid(i,last,2),grid(i,last,4)];
    sub.setIndex(indices[0]);
    const mesh=new T.Mesh(sub,ribbon);
    mesh.receiveShadow=true;mesh.name='Track • '+Math.round(K.s[i])+' m';
    scene.add(mesh);sections.push({mesh,indices,box});
 }
 const grounds=finish(false),all=new T.BufferGeometry();
 useTrackLight(grounds,"road");
 all.setAttribute('position',new T.BufferAttribute(K.land,3));
 all.setIndex(new T.BufferAttribute(K.landIndex,1));all.computeVertexNormals();
 // Divide the surrounding terrain into frustum-cullable sectors.
 const chunks=new Map();
 for(let j=0;j<K.landIndex.length;j+=3){
    const vertex=K.landIndex[j]*3;
    const id=Math.floor(K.land[vertex]/50)+64*Math.floor(K.land[vertex+2]/50);
    if(!chunks.has(id))chunks.set(id,[]);
    chunks.get(id).push(K.landIndex[j],K.landIndex[j+1],K.landIndex[j+2]);
 }
 for(const idx of chunks.values()){
   const geom=new T.BufferGeometry();geom.attributes={...all.attributes};geom.setIndex(idx);
   const box=new T.Box3(),temp=vec();
   for(const v of idx)box.expandByPoint(temp.fromArray(K.land,3*v));
   geom.boundingSphere=box.getBoundingSphere(new T.Sphere());
   const tile=new T.Mesh(geom,grounds);tile.name='Eifel terrain';tile.receiveShadow=true;scene.add(tile)
 }
 return {update(cam,q,v){
   surface.update(v,q);roadside(cam,q);
   for(const {mesh,indices,box} of sections){
     const dist=box.distanceToPoint(cam.position);
     const level=dist<(q===0?19:q===1?36:75)?0:dist<(q===0?46:q===1?85:150)?1:2;
     if(mesh.geometry.index!==indices[level])mesh.geometry.setIndex(indices[level]);
   }
 }};
}
