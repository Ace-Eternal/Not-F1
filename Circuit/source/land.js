function makeLandscape(){
 let sky=new THREE.Mesh(new THREE.SphereGeometry(3600,48,24),new THREE.ShaderMaterial({
  side:THREE.BackSide,depthWrite:false,
  uniforms:{horizonTex:{value:scans.horizon},solar:{value:sunDir}},
  vertexShader:`varying vec3 skyDir;
  void main(){skyDir=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.0);gl_Position.z=gl_Position.w;}`,
  fragmentShader:panoramaGLSL+`
  varying vec3 skyDir;
  void main(){
   gl_FragColor=vec4(dome(normalize(skyDir)),1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 }));
 sky.name="Evening sky";sky.renderOrder=300;sky.frustumCulled=false;scene.add(sky);
 // Four ridges beyond the playable valley. No vertical curtain at the shore.
 // Triplanar projections keep the exposed rock in scale on cliff faces.
 const rangeShader=new THREE.ShaderMaterial({
   side:THREE.DoubleSide,
   uniforms:{solar:{value:sunDir},rndMap:{value:grainAtlas},shaleTex:{value:scans.shale},cliffTex:{value:scans.cliff}},
   vertexShader:`
    varying vec3 world,dir;
    void main(){
      world=position;dir=normal;
      gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`,
   fragmentShader:noiseGLSL+`
    varying vec3 world,dir;
    uniform vec3 solar;
    uniform sampler2D cliffTex,shaleTex;
    void main(){
      vec3 n=normalize(dir);
      if(n.y<0.)n=-n;
      vec3 q=world*.0124;
      float height=world.y*.005;
      float r=clamp(1.-n.y,0.,1.);
      float trees=fractal(q.xz*2.5+q.y);
      float lit=max(0.,dot(n,solar));
      float face=smoothstep(.21,.86,r+height*.115+trees*.27);
      vec3 brush=texture2D(shaleTex,q.xz+q.y*.35).rgb*vec3(.382,.692,.917);
      vec3 stone=mix(texture2D(cliffTex,q.xy*.43).rgb,texture2D(cliffTex,q.zy*.43).rgb,abs(n.x));
      vec3 albedo=mix(brush,stone*vec3(.57,.682,.754),face);
      float forest=fractal(world.xz*.113+world.y*.037);
      vec3 c=albedo*(.51+lit*1.26)*(.53+.91*trees)*mix(.54+.943*forest,1.,face);
      float z=length(cameraPosition-world);
      float haze=1.-exp(-z*.00087*(1.36-.56*smoothstep(-4.,177.,world.y)));
      float warm=pow(max(0.,dot(normalize(world-cameraPosition),solar)),6.);
      vec3 sky=mix(vec3(.356,.481,.608),vec3(.683,.764,.859),smoothstep(400.,2900.,z));
      c=mix(c,sky+vec3(.44,.237,.106)*warm,haze);
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`});
 for(let layer=0;layer<4;layer++){
  let pos=[],ix=[],cols=943,rows=layer<2?28:15,R=[1206,1655,2250,2890][layer];
  for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
   let a=i*2*Math.PI/cols,c=Math.cos(a),s=Math.sin(a),t=j/rows;
   let f=(n,y=0)=>noise2(c*n+layer*29+y,s*n+30+y*.25);
   // Reserve a broad saddle for the eastern approach, and keep the
   // closest ridge behind all waterfront gardens at the southern end.
   const gap=smooth(.106,.468,s)*(1-smooth(.04,.76,-c));
   const plateau=layer===0?gap*263:layer===1?gap*37:0;
   // The radial coordinate stays monotone. Sweep broad watersheds
   // into the lower slopes, then cut terraces and finer tributaries across
   // the gradient. High-frequency erosion fades into a rounded skyline.
   const warp=.58*Math.sin(4*a+layer*2.44)-.411+t*.46;
   const broad=f(3.45,warp)*.32+f(7.14,warp*1.14)*.194;
   const ridge=(n,k)=>1-Math.abs(2*f(n,warp+k*t)-1);
   const crest=.148+broad+.081*f(14,t*.381)+.032*ridge(26,1.5)+.013*ridge(77,3.8)+.007*f(176,4*t);
   const yTop=(R+plateau*.37)*(crest*.25-.03+layer*.0328);
   const r=R+plateau-412+458*t+109*(f(9,warp*.55)-.5)+26*(f(21,t*.51)-.5);
   const crease=(f(12,warp+t*1.36)-.44)*81+(ridge(21,3.6)-.47)*23+(ridge(64,5.83)-.46)*8;
   const rise=t*t*(2.42-1.42*t);
   const y=mix(-55,yTop,rise)+crease*Math.sin(t*Math.PI)+4*(f(112,6*t)-.5);
   pos.push(310+c*r,y,s*r-30);
   if(i&&j){let n=j*(cols+1)+i;ix.push(n-cols-2,n-1,n,n-cols-2,n,n-cols-1)}
  }
  const m=new THREE.Mesh(meshData(pos,ix),rangeShader);m.name='Serra / ridge '+layer;
  cullRidge(m,cols,rows);scene.add(m)
 }
}
// The valley sits inside four rings. A single bounding sphere for a ring
// intersects every lens, even a 256 px rear-view mirror. Keep all samples
// and normals but submit only the arc intersecting this particular lens.
function cullRidge(mesh,cols,rows){
 const g=mesh.geometry,original=g.index,positions=g.attributes.position;
 const stride=rows*6,indices=new original.array.constructor(original.count*2);
 const sectors=[],point=vec(),vp=new THREE.Matrix4(),frustum=new THREE.Frustum();
 for(let x=0;x<cols;x+=24){
   const end=Math.min(cols,x+24),box=new THREE.Box3();
   for(let i=x;i<=end;i++)for(let j=0;j<=rows;j++){
     box.expandByPoint(point.fromBufferAttribute(positions,j*(cols+1)+i));
     if(i<end&&j<rows){
       const src=6*(j*cols+i),dst=6*(i*rows+j);
       for(let k=0;k<6;k++)indices[dst+k]=original.array[src+k]
     }
   }
   sectors.push({x,end,box})
 }
 indices.set(indices.subarray(0,original.count),original.count);
 const ring=new THREE.BufferAttribute(indices,1);
 mesh.onBeforeRender=(renderer,scene,eye)=>{
   frustum.setFromProjectionMatrix(vp.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse));
   let first=-1,last=0,start=0,gap=0;
   for(const s of sectors)if(frustum.intersectsBox(s.box)){
     if(first<0)first=s.x;
     else if(s.x-last>gap){gap=s.x-last;start=s.x}
     last=s.end
   }
   if(first<0){g.setDrawRange(0,0);return}
   if(cols-last+first>=gap){start=first;gap=cols-last+first}
   g.setIndex(ring);g.setDrawRange(start*stride,(cols-gap)*stride)
 };
 mesh.onAfterRender=()=>{g.setIndex(original);g.setDrawRange(0,Infinity)}
}
function meshData(pos,idx,uv){
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
 g.setIndex(idx);if(uv)g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.computeVertexNormals();return g;
}
// A coarser apron joins the detailed valley to the first mountain ridge.
// Its inner border has the exact same two-metre samples as the central tiles.
const valleyGrid={west:-5,east:9,north:-7,south:8,tile:168};
const terrainBounds=[valleyGrid.west*168,valleyGrid.north*168,
  (valleyGrid.east-valleyGrid.west)*168,(valleyGrid.south-valleyGrid.north)*168];
const terrainGroup=new THREE.Group();scene.add(terrainGroup);
function makeHills(){
 terrainGroup.renderOrder=2;
 const m=terrainFinish();
 const dark=new THREE.Color(0x45542c),leaf=new THREE.Color(0x909449),earth=new THREE.Color(0x796142);
 const {west,east,north,south,tile}=valleyGrid;
 const outer=[[],[],[],[]],layouts=[[],[],[],[]];
 function add(g,name){
   const hill=new THREE.Mesh(g,m);hill.name=name;hill.receiveShadow=true;
   terrainGroup.add(hill)
 }
 for(let j=north;j<south;j++)for(let i=west;i<east;i++){
  const side=i< -3||i>6,end=j< -5||j>5;
  const nx=side?21:84,nz=end?21:84;
  let pos=[],idx=[],col=[];
  for(let v=0;v<=nz;v++)for(let u=0;u<=nx;u++){
   let x=(i+u/nx)*tile,z=(j+v/nz)*tile,y=ground(x,z);
   const outerDistance=Math.max(0,-504-x,x-1176,-840-z,z-1008);
   if(outerDistance>0)y-=smooth(0,225,outerDistance)*84;
   pos.push(x,y,z);let a=noise2(x*.026,z*.026),b=noise2(x*.013,z*.013);
   let c=dark.clone().lerp(leaf,a*.8).lerp(earth,smooth(.42,.97,b));
   col.push(c.r,c.g,c.b);
   if(v&&u){let n=v*(nx+1)+u;idx.push(n-nx-2,n-1,n,n-nx-2,n,n-nx-1)}
  }
  let g=meshData(pos,idx);g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
  if(side||end){
    const section=end?(j<0?0:2):i>0?1:3;
    outer[section].push(g);layouts[section].push(nx,nz)
  }else{
    registerGround(g,[nx,nz],false);
    add(g,"Terrain "+i+" / "+j)
  }
 }
 for(let sector=0;sector<4;sector++){
   const patches=outer[sector],g=mergeGeometries(patches,false);
   registerGround(g,layouts[sector],true);
   add(g,'Foothills / '+['north','east','south','west'][sector]);
   for(const g of patches)g.dispose()
 }
}

// Distant ground shares the same positions, colours and normals. A fan along
// each outside edge keeps every original boundary vertex, even when neighbours
// use different grid spacings. All indices are immutable and shared by layout.
const valleyDetail=[],valleyIndices=new Map();
function reliefIndices(layout,step){
 const key=layout.join('/')+'@'+step;
 if(valleyIndices.has(key))return valleyIndices.get(key);
 const indices=[];let base=0;
 for(let k=0;k<layout.length;k+=2){
   const w=layout[k],h=layout[k+1],stride=w+1;
   const at=(x,y)=>base+x+stride*y;
   for(let y=0;y<h;y+=step)for(let x=0;x<w;x+=step){
     const a=at(x,y),b=a+step,c=b+stride*step,d=a+stride*step;
     if(x&&y&&x+step<w&&y+step<h){indices.push(a,d,c,a,c,b);continue}
     const mid=at(x+(step>>1),y+(step>>1));
     function edge(i,j,delta,outer){
       if(!outer){indices.push(mid,i,j);return}
       for(;i!==j;i+=delta)indices.push(mid,i,i+delta)
     }
     edge(a,d,stride,!x);edge(d,c,1,y+step===h);
     edge(c,b,-stride,x+step===w);edge(b,a,-1,!y)
   }
   base+=stride*(h+1)
 }
 const Index=base>65535?Uint32Array:Uint16Array;
 const result=new THREE.BufferAttribute(new Index(indices),1);
 valleyIndices.set(key,result);return result
}
function registerGround(g,layout,outer){
 g.computeBoundingBox();
 const {min,max}=g.boundingBox;
 valleyDetail.push({g,min,max,outer,full:g.index,medium:reliefIndices(layout,3),
   far:reliefIndices(layout,outer?7:6),level:0})
}
function streamGround(eye,drive){
 for(const tile of valleyDetail){
   const {g,min,max,level}=tile;
   const x=Math.max(min.x-eye.x,0,eye.x-max.x),z=Math.max(min.z-eye.z,0,eye.z-max.z);
   const d=x*x+z*z;
   const near=level===0?194:169,far=level===2?424:461;
   const next=!drive?0:tile.outer?2:d<near*near?0:d<far*far?1:2;
   if(next!==level){g.setIndex(next===0?tile.full:next===1?tile.medium:tile.far);tile.level=next}
 }
}
