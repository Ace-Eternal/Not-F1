// ENU metres on the official EPSG:25832 survey. The verge uses the same
// program on the lane and the ground, including different surface normals.
// One extinction curve for both the terrain and the plants it supports.
// A stronger default exponential fog on the hills makes the treetops float.
const ringHazeGLSL=`
  #ifdef USE_FOG
    #ifdef FOG_EXP2
      float airMass=max(0.,vFogDepth-28.)*fogDensity;
      float mist=1.-exp(-.48*airMass-.124*airMass*airMass);
      vec3 air=mix(vec3(.74,.80,.86),vec3(.964,.98,1.),smoothstep(300.,1030.,vFogDepth));
      gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor*air,mist);
    #else
      #include <fog_fragment>
    #endif
  #endif`;
const ringVergeGLSL=`
 vec3 ringVerge(vec2 xy) {
    vec3 grass=texture2D(krGrass,xy*.147).rgb;
    vec3 dry=texture2D(krGravel,xy*.253).rgb;
    vec3 small=texture2D(krGrass,mat2(.218,.329,-.329,.218)*xy).rgb;
    float wet=smoothstep(.025,.185,.64*small.g+.36*grass.g);
    vec3 turf=mix(vec3(.142,.120,.057),vec3(.057,.097,.029),wet);
    turf=mix(turf,grass*vec3(.51,.69,.63),.38);
    return mix(turf,dry*vec3(.83,.80,.71),.154+.157*(1.-wet));
 }`;
function bindRingVerge(shader){
 shader.uniforms.krGrass={value:maps.meadow};
 shader.uniforms.krGravel={value:maps.sand};
}

function makeRingLand(){
 const T=THREE, pos=K.terrain, index=K.terrainFaces, cuts=K.terrainCuts;
 if(!pos||!index||!cuts||index.length%3||cuts[cuts.length-1]*3!==index.length)
    throw Error('Incomplete Ring terrain');
 const axis=64;
 const sector=(x,z)=>Math.floor((x+4000)/axis)+160*Math.floor((3000-z)/axis);
 const patches=[],lookup=new Map();
 for(let id=0;id<cuts.length-1;id++){
   const first=cuts[id]*3,end=cuts[id+1]*3;
   let xmin=Infinity,ymin=Infinity,zmin=Infinity,xmax=-Infinity,ymax=-Infinity,zmax=-Infinity;
   for(let i=first;i<end;i++){
     const j=index[i]*3,x=pos[j],y=pos[j+1],z=pos[j+2];
     xmin=Math.min(x,xmin);ymin=Math.min(y,ymin);zmin=Math.min(z,zmin);
     xmax=Math.max(x,xmax);ymax=Math.max(y,ymax);zmax=Math.max(z,zmax);
   }
   const box=new T.Box3(new T.Vector3(xmin,ymin,zmin),new T.Vector3(xmax,ymax,zmax));
   const item={id,first,end,box,x:(xmin+xmax)*.5,z:(zmin+zmax)*.5,r:.5*Math.hypot(xmax-xmin,zmax-zmin)};
   patches.push(item);
   const left=Math.floor((xmin+4000)/axis),right=Math.floor((xmax+4000)/axis);
   const low=Math.floor((3000-zmax)/axis),high=Math.floor((3000-zmin)/axis);
   for(let j=low;j<=high;j++)for(let i=left;i<=right;i++){
      const key=i+160*j;
      if(!lookup.has(key))lookup.set(key,[]);
      lookup.get(key).push(item);
   }
 }
 K.ringPatches=patches;
 K.groundHeight=function groundHeight(x,z){
    const bucket=lookup.get(sector(x,z));
    if(bucket)for(const part of bucket){
      const {min,max}=part.box;
      if(x<min.x||x>max.x||z<min.z||z>max.z)continue;
      for(let i=part.first;i<part.end;i+=3){
        const a=3*index[i],b=3*index[i+1],c=3*index[i+2];
        const ax=pos[a],bx=pos[b],cx=pos[c];
        if((x<ax&&x<bx&&x<cx)||(x>ax&&x>bx&&x>cx))continue;
        const az=pos[a+2],bz=pos[b+2],cz=pos[c+2];
        if((z<az&&z<bz&&z<cz)||(z>az&&z>bz&&z>cz))continue;
        const dx=x-ax,dz=z-az,ux=bx-ax,uz=bz-az,vx=cx-ax,vz=cz-az;
        const det=ux*vz-vx*uz;
        if(Math.abs(det)<1.e-10)continue;
        const u=(dx*vz-dz*vx)/det,v=(dz*ux-dx*uz)/det;
        if(u>=-1.e-5&&v>=-1.e-5&&u+v<=1.00001)
          return pos[a+1]*(1-u-v)+pos[b+1]*u+pos[c+1]*v;
      }
    }
    // The constrained hole contains the drivable ribbon. Clamping the
    // transverse coordinate avoids recursion into the off-road contact path.
    if(typeof nearRoad==='function'&&typeof roadY==='function'){
       const q=nearRoad(x,z),i=q.i*123,f=q.f;
       const lo=K.d[i]*(1-f)+K.d[i+123]*f;
       const hi=K.d[i+122]*(1-f)+K.d[i+245]*f;
       return roadY(q.s,Math.max(lo+.0001,Math.min(hi-.0001,q.d)));
    }
    return 0;
 };
 const base=new T.BufferGeometry();
 base.setAttribute('position',new T.BufferAttribute(pos,3));
 base.setAttribute('ringPaint',new T.BufferAttribute(K.terrainPaint,4,true));
 base.setAttribute('ringTint',new T.BufferAttribute(K.terrainTint,3,true));
 base.setIndex(new T.BufferAttribute(index,1));
 base.computeVertexNormals();
 const material=new T.MeshStandardMaterial({color:0xffffff,roughness:.928});
 material.name='Eifel / grass, shaded humus and mineral paths';
 material.customProgramCacheKey=()=> 'ring-vegetation-surface-1';
 material.onBeforeCompile=sh=>{
    bindRingVerge(sh);
    sh.uniforms.ringFloor={value:scans.humus};
    sh.uniforms.ringRock={value:scans.cliff};
    sh.uniforms.ringBump={value:scans.turfN};
    sh.uniforms.ringStones={value:scans.ballast};
    sh.uniforms.ringStoneN={value:scans.ballastN};
    const both='varying vec4 rgControl; varying vec3 rgTone; varying vec2 rgENU;\n';
    sh.vertexShader=both+'attribute vec4 ringPaint; attribute vec3 ringTint;\n'+sh.vertexShader
        .replace('#include <begin_vertex>',`#include <begin_vertex>
          rgControl=ringPaint;
          rgTone=ringTint;
          rgENU=vec2(position.x,-position.z);`);
    sh.fragmentShader=both+'uniform sampler2D krGrass,krGravel,ringFloor,ringRock,ringBump,ringStones,ringStoneN;\n'+sh.fragmentShader
      .replace('#include <fog_fragment>',ringHazeGLSL)
      .replace('void main() {',ringVergeGLSL+'\nvoid main() {')
      .replace('#include <color_fragment>',`#include <color_fragment>
        vec3 verge=ringVerge(rgENU);
        vec3 mulch=texture2D(ringFloor,rgENU*.193).rgb;
        vec3 gravel=texture2D(krGravel,rgENU*.164).rgb;
        vec3 rock=texture2D(ringRock,rgENU*.067).rgb;
        float strand=clamp(.56+texture2D(krGrass,rgENU*.34).g*3.21,.59,1.52);
        float patches=clamp(.67+mulch.g*3.43,.64,1.32);
        vec3 sunny=mix(verge,rgTone*rgTone,.46)*mix(1.,strand*patches,.71);
        vec3 dormant=mix(mulch*vec3(.68,.64,.60),rgTone*rgTone*.59,.42);
        vec3 earthy=mix(sunny,dormant,rgControl.g);
        vec3 chips=texture2D(ringStones,rgENU*.422).rgb;
        vec3 hard=mix(gravel*.73,rock*.64,.36);
        vec3 fines=chips*vec3(1.36,1.236,1.11);
        float exposed=smoothstep(.34,.48,rgTone.r);
        hard=mix(hard,fines,.52+.24*exposed);
        earthy=mix(earthy,mix(hard,rgTone*rgTone,.31),rgControl.b*.97);
        diffuseColor.rgb*=mix(verge,earthy,rgControl.r);`)
      .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
         vec2 ringN=texture2D(ringBump,rgENU*.247).xy*2.-1.;
         vec2 grit=texture2D(ringStoneN,rgENU*.422).xy*2.-1.;
         vec2 slope=mix(ringN*.245,grit*.54,rgControl.b);
         vec3 ringT=mat3(viewMatrix)*vec3(slope.x,0.,-slope.y);
         normal=normalize(normal+ringT*rgControl.r);`);
 };
 if(typeof useTrackLight==='function')useTrackLight(material,'terrain');
 // One global set of GPU buffers. The draw range changes for each visible
 // sector, so surface normals and the physical triangles are never resampled.
 const root=new T.Group();
 root.name='Nordschleife / surveyed surroundings';scene.add(root);
 const pool=[],span={first:0,end:0,box:new T.Box3()},view=new T.Frustum(),clip=new T.Matrix4(),oldPos=new T.Vector3(1e6,0,0);
 const oldQ=new T.Quaternion();
 let previous=-1,fov=-1,aspect=-1;
 function draw(slot,part){
   if(!pool[slot]){
      const g=new T.BufferGeometry();
      g.attributes={...base.attributes};g.setIndex(base.index);
      const m=new T.Mesh(g,material);
      m.name='Eifel / visible terrain';
      m.receiveShadow=true;m.renderOrder=3;root.add(m);pool.push(m);
   }
   const m=pool[slot];
   m.visible=true;
   m.geometry.setDrawRange(part.first,part.end-part.first);
   if(!m.geometry.boundingBox)m.geometry.boundingBox=new T.Box3();
   m.geometry.boundingBox.copy(part.box);
   m.geometry.boundingSphere=part.box.getBoundingSphere(m.geometry.boundingSphere||new T.Sphere());
 }
 function update(cam,quality,frame){
   const eye=cam.position;
   if(previous===quality&&Math.abs(fov-cam.fov)<.23&&aspect===cam.aspect&&
      oldPos.distanceToSquared(eye)<1.7&&Math.abs(oldQ.dot(cam.quaternion))>.99995)return;
   previous=quality;fov=cam.fov;aspect=cam.aspect;oldPos.copy(eye);oldQ.copy(cam.quaternion);
   clip.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
   view.setFromProjectionMatrix(clip);
   const range=Math.max([790,1010,1350][quality],Math.abs(eye.y)*1.65);
   // Adjacent sectors are consecutive in the index buffer. Issue one
   // draw range per visible run, retaining a tight bound for other lenses.
   let n=0;span.first=span.end=0;
   for(const part of patches){
      const d2=(eye.x-part.x)**2+(eye.z-part.z)**2;
      if(d2>(range+part.r)**2)continue;
      // Rear and reflection cameras can see nearby ground behind the driver.
      if(d2>(190+part.r)**2&&!view.intersectsBox(part.box))continue;
      if(span.end===part.first && span.first!==span.end){
         span.end=part.end;span.box.union(part.box);
      }else{
         if(span.first!==span.end)draw(n++,span);
         span.first=part.first;span.end=part.end;span.box.copy(part.box);
      }
   }
   if(span.first!==span.end)draw(n++,span);
   for(let i=n;i<pool.length;i++)pool[i].visible=false;
 }
 return {root,update};
}
