/* Export the same course that is running in the browser, including the complete
   vegetation distribution and all high detail crowds. No hand-copied layout.
   Usage: node Circuit/source/export.cjs /path/to/workdir
   Also needs sharp, Playwright, Chromium with WebGL 2 and 8192 px textures. */
'use strict';
const {edit,withGame}=require('./browser.cjs');
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
if(!process.argv[2])throw new Error('Specify an empty working directory.');
const out=path.resolve(process.argv[2]);
fs.mkdirSync(out,{recursive:true});
function survey(){
 const T=THREE,geometry={},mats={},objects=[],images={},chunks=[],data=[];
 const core=new Map([[pavementGroup,'Road'],[terrainGroup,'Earth'],[paddock.group,'Pits'],[districts.group,'Districts'],[scene,'Verge']]);
 const layout=nature.layout(),blacklist=new Set(layout.buffers);
 const site=(s,d,y)=>{const p=sample(s);return [p.x+p.rx*d,roadY(s,d)+y,p.z+p.rz*d]};
 const directory=()=>({objects,geometry,mats,images:Object.keys(images),bytes:nBytes,
    path:pathData.map(({x,y,z})=>[x,y+.052,z]),box:PIT,staged:serviceWheelSites(w11Contact),
    servicePath:Array.from({length:2*(PIT.merge-PIT.preview)+1},(_,j)=>{
       const t=PIT.preview+j*.5,d=pitPath(t),p=sample(t);
       return [p.x+d*p.rx,roadY(t,d)+.056,p.z+d*p.rz]
    }),
    sun:sunDir.toArray(),trackLength,grid:[state.x,state.y,state.z],
    forestCameras:[[site(666,2,1.12),site(706,1.3,2.18),23.6],[site(1213,-6.84,1.64),site(1221.5,-15,3.46),29.3],[site(1222,10.57,1.25),site(1227.11,16,1.22),26.9],
      ...woodlandStations().slice(4,6).map(q=>[q.at.toArray(),q.target.toArray(),18*9/16/Math.tan(q.fov*Math.PI/360)])],
    terrainBounds,stationCount:N,wood:layout.woods.length,plants:layout.grasses.length,rocks:layout.rocks.length,
    ferns:layout.understory.filter(v=>v.id===7).length,stumps:layout.understory.filter(v=>v.id===8).length,
    tufts:layout.grasses.filter(v=>v.slot!==2).length,litter:layout.debris.length});
 let nBytes=0;
 function block(buf){
    if(!buf)return null;
    const ofs=nBytes;
    const u8=new Uint8Array(buf.buffer,buf.byteOffset,buf.byteLength);
    nBytes+=u8.length;chunks.push({ofs,u8});
    return [ofs,buf.length]
 }
 function encode(bytes){
    if(bytes.toBase64)return bytes.toBase64();
    let s='';
    for(let i=0;i<bytes.length;i+=32768)s+=String.fromCharCode(...bytes.subarray(i,i+32768));
    return btoa(s)
 }
 function binary(offset,size){
    const end=Math.min(nBytes,offset+size),tmp=new Uint8Array(end-offset);
    for(const {ofs,u8} of chunks){
      if(ofs+u8.length<=offset||ofs>=end)continue;
      tmp.set(u8.subarray(Math.max(0,offset-ofs),Math.min(u8.length,end-ofs)),Math.max(0,ofs-offset));
    }
    return encode(tmp)
 }
 function texture(map){
    if(!map)return null;
    if(map.name.startsWith('Vale Dourado / '))return map.name.slice('Vale Dourado / '.length);
    if(!map.image.toDataURL)throw Error('Unknown map '+map.name);
    const tag='signage-'+map.id;
    images[tag]=map.image;
    return tag
 }
 function material(m,crowd=false){
    if(!m.isMaterial)throw Error('Unresolved material');
    const key=crowd?'Uniforms':String(m.id);
    mats[key]??={name:crowd?key:m.name||m.map?.name||('Finish '+m.id),
       tint:m.color?.toArray()||[1,1,1],matte:m.roughness??.838,steel:m.metalness||0,
       decal:texture(m.map),normal:texture(m.normalMap),amount:m.normalScale?.x||.6,
       alpha:m.alphaTest||0,opacity:m.opacity,transparent:m.transparent,
       lit:m.isMeshBasicMaterial||false,litDecal:!!m.map&&m.emissiveMap===m.map,
       emission:m.emissive?.toArray().map(q=>q*m.emissiveIntensity)};
    return key
 }
 function mesh(g){
    if(geometry[g.id])return g.id;
    const a=g.attributes;
    function vector(name){
      const attr=a[name];
      if(!attr)return null;
      if(!attr.isInterleavedBufferAttribute&&!attr.normalized&&attr.array instanceof Float32Array)return block(attr.array);
      const dst=new Float32Array(attr.count*attr.itemSize);
      for(let i=0;i<attr.count;i++)for(let j=0;j<attr.itemSize;j++)dst[i*attr.itemSize+j]=attr.getComponent(i,j);
      return block(dst)
    }
    geometry[g.id]={
      position:vector('position'),normal:vector('normal'),color:vector('color'),uv:vector('uv'),
      tri:g.index?block(Uint32Array.from(g.index.array)):null,
      shirts:vector('jersey'),skin:vector('faceTone'),jeans:vector('denim')
    };
    return g.id
 }
 function item(o){
   if(!o.isMesh||blacklist.has(o)||o.name==='Evening sky'||o.name==='Fresh rubber'||o.name.startsWith('Spray and'))return;
   if(o.parent.isLOD&&o!==o.parent.levels[0].object)return;
   let owner=o.parent;
   while(owner.parent&&!core.has(owner)){
     // The saved circuit instantiates the native, full-detail W11 parts.
     if(owner.userData.serviceDisplay)return;
     owner=owner.parent
   }
   const type=core.get(owner),g=o.geometry,crowd=!!g.attributes.jersey,name=o.name||o.material.name||o.material.map?.name||type+' '+o.id;
   if(!type)throw Error(name);
   objects.push({name,type,parentName:o.parent.name||'',geom:mesh(g),mat:material(o.material,crowd),transform:o.matrixWorld.toArray(),
       n:o.isInstancedMesh?o.count:0,items:o.isInstancedMesh?block(o.instanceMatrix.array.subarray(0,o.count*16)):null,
       tint:o.instanceColor?block(o.instanceColor.array.subarray(0,o.count*3)):null});
 }
 function vegetation(name,o,points){
   if(!points.length)return;
   const xfm=new Float32Array(points.length*16),tint=new Float32Array(points.length*3);
   for(let i=0;i<points.length;i++){
      xfm.set(points[i].m.elements,16*i);points[i].colour.toArray(tint,i*3)
   }
   const branch=Array.isArray(o.material),mat=material(branch?o.material[0]:o.material);
   const info={name,type:'Nature',geom:mesh(o.geometry),mat,n:points.length,items:block(xfm),tint:block(tint)};
   if(branch){
     info.crown=material(o.material[1]);info.split=o.geometry.groups[1].start/3;
     mats[info.crown].normal='spraysN';mats[info.crown].amount=.553
   }
   objects.push(info)
 }
 paint(1/60);scene.remove(car.root);scene.updateMatrixWorld(true);
 for(let v of paddock.layout())v.mesh.geometry=v.geom;
 scene.traverse(item);
 layout.trunkMeshes.forEach((o,j)=>{
   const model=layout.plants[j],source=model.kind>6?layout.understory:layout.woods;
   vegetation(model.name,o,source.filter(p=>p.model===j))
 });
 vegetation('Forest litter',layout.fall,layout.debris);
 vegetation('Tufts',layout.tufts,layout.grasses.filter(p=>p.slot!==2).map(p=>({m:p.tuftM,colour:p.colour})));
 [...layout.fineGrass,layout.wayside].forEach((o,j)=>vegetation(['Meadow','Wildflowers','Shingle'][j],o,layout.grasses.filter(p=>p.slot===j)));
 vegetation('Granite',layout.boulders,layout.rocks);
 const sign=tag=>images[tag].toDataURL('image/png').split(',')[1];
 // Re-use game GLSL to bake the livery of the track and colour of the relief
 // in material space. Do not bake Fresnel, sunshine, or planar reflections.
 let pixels;
 function bake(mode){
   const w=mode==='tar'?3072:mode==='terrain'?5488:4096,h=mode==='tar'?8192:mode==='terrain'?5880:2048;
   const view=new T.OrthographicCamera(-1,1,1,-1,.01,160);
   const rt=new T.WebGLRenderTarget(w,h,{depthBuffer:false});
   const simple='varying vec2 st; void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}';
   const gamma='vec3 rgb(vec3 a){return mix(12.92*a,1.055*pow(max(vec3(.0),a),vec3(1./2.4))-.055,step(vec3(.0031308),a));}';
   const spec={side:T.DoubleSide,depthTest:false,depthWrite:false,uniforms:{},vertexShader:simple};
   const overlay=new T.Group();
   if(mode==='tar'){
      const original=pavementGroup.children[0].material;
      spec.vertexShader=`varying vec2 roadUV;
        varying vec3 surfacePoint;
        void main(){roadUV=uv;surfacePoint=position;gl_Position=vec4(position.xy,0.,1.);}`;
      spec.fragmentShader=gamma+`
      void main(){
        vec4 diffuseColor=vec4(1.);
        #include <map_fragment>
        #include <roughnessmap_fragment>
        gl_FragColor=vec4(rgb(diffuseColor.rgb),roughnessFactor);
      }`;
      original.onBeforeCompile(spec);
      spec.vertexShader=spec.vertexShader.replace('varying vec2 roadUV; varying vec3 surfacePoint;','');
      spec.fragmentShader=spec.fragmentShader.replace('float d=roadUV.x,s=mod(roadUV.y+trackLen*.5,trackLen)-trackLen*.5;',
        'vec2 station=vec2(fract(roadUV.x*6.)*23.-6.6,(roadUV.y+floor(roadUV.x*6.))*trackLen/6.);float d=station.x,s=mod(station.y+trackLen*.5,trackLen)-trackLen*.5;')
        .replaceAll('roadUV.y/trackLen','station.y/trackLen').replace('abs(roadUV.y-1406.)','abs(station.y-1406.)');
   }else if(mode==='terrain'){
      const original=terrainGroup.children[0].material;
      spec.uniforms.zone={value:new T.Vector4(...terrainBounds)};
      spec.vertexShader=`uniform vec4 zone;
      attribute vec3 color;
      varying vec3 vColor;
      void main(){
        soilPos=position;soilNormal=normal;vColor=color;
        gl_Position=vec4((position.xz-zone.xy)/zone.zw*2.-1.,0.,1.);
      }`;
      spec.fragmentShader=gamma+`varying vec3 vColor;
        void main(){
          vec4 diffuseColor=vec4(1.);
          #include <color_fragment>
          gl_FragColor=vec4(rgb(diffuseColor.rgb),.5+.5*duff);
        }`;
      original.onBeforeCompile(spec);
      spec.fragmentShader=spec.fragmentShader.replace('1.-smoothstep(9.,78.,distance(soilPos,cameraPosition))','.126');
   }else{
      spec.uniforms={solar:{value:sunDir},horizonTex:{value:scans.horizon}};
      spec.fragmentShader=panoramaGLSL+`
        varying vec2 st;
        void main(){
          float a=6.28318530718*(.5-st.x),b=3.14159265359*(st.y-.5);
          vec3 v=vec3(cos(a)*cos(b),sin(b),-sin(a)*cos(b));
          vec3 sky=mix(vec3(.169,.154,.115),dome(v),smoothstep(-.12,.04,v.y));
          float e=ceil(log2(max(max(sky.r,sky.g),sky.b)));
          gl_FragColor=vec4(sky*exp2(-e),(e+128.)/255.);
        }`;
   }
   const mat=new T.ShaderMaterial(spec);
   const geos=mode==='terrain'?terrainGroup.children.map(c=>c.geometry):[new T.PlaneGeometry(2,2)];
   for(const g of geos){
     const m=new T.Mesh(g,mat);m.frustumCulled=false;overlay.add(m)
   }
   pixels=new Uint8Array(w*h*4);
   renderer.setRenderTarget(rt);renderer.render(overlay,view);
   renderer.readRenderTargetPixels(rt,0,0,w,h,pixels);
   renderer.setRenderTarget(null);rt.dispose();mat.dispose();
   return {w,h,bytes:pixels.length}
 }
 return {directory,binary,sign,bake,tile:(offset,size)=>encode(pixels.subarray(offset,offset+size))};
}
// The file is stored as Radiance RGBE with literal scanline packets.
function saveDome(pixels,w,h){
 const header=Buffer.from('#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y '+h+' +X '+w+'\n');
 const row=4*(1+w+Math.ceil(w/127)),buf=Buffer.allocUnsafe(row*h);let j=0;
 for(let y=h-1;y>=0;y--){
   buf[j++]=2;buf[j++]=2;buf[j++]=w>>8;buf[j++]=w&255;
   for(let c=0;c<4;c++)for(let x=0;x<w;x+=127){
     const n=Math.min(w-x,127);buf[j++]=n;
     for(let dx=0;dx<n;dx++)buf[j++]=pixels[4*(y*w+x+dx)+c]
   }
 }
 if(j!==buf.length)throw Error('Bad radiance stream');
 fs.writeFileSync(path.join(out,'dome.hdr'),Buffer.concat([header,buf]));
}
withGame({modify:src=>edit(src,'tick(0);','window.vdTool=('+survey.toString()+')();')},async page=>{
 const manifest=await page.evaluate(()=>vdTool.directory());
 const get=async(type,len)=>{
   const buf=Buffer.allocUnsafe(len);
   const batch=384*1024*4;
   for(let pos=0;pos<len;pos+=batch){
     const chunk=await page.evaluate(([fn,offset,size])=>vdTool[fn](offset,size),[type,pos,batch]);
     const bytes=Buffer.from(chunk,'base64');
     if(bytes.length!==Math.min(batch,len-pos))throw Error('Short read');
     bytes.copy(buf,pos)
   }
   return buf
 };
 if(!process.env.BAKE_ONLY){
   console.log(manifest.objects.length,'batches, with',manifest.wood,'trees and',manifest.plants,'verge groups,',manifest.ferns,'ferns,',manifest.stumps,'stumps');
   fs.writeFileSync(path.join(out,'scene.json'),JSON.stringify(manifest));
   fs.writeFileSync(path.join(out,'scene.dat'),await get('binary',manifest.bytes));
   console.log('Geometry',manifest.bytes);
   for(const k of manifest.images){
     const blob=await page.evaluate(key=>vdTool.sign(key),k);
     fs.writeFileSync(path.join(out,k+'.png'),Buffer.from(blob,'base64'))
   }
   console.log('Canvas atlases',manifest.images.length)
 }
 for(const name of (process.env.BAKE_ONLY||'tar,terrain,dome').split(',')){
   const {w,h,bytes}=await page.evaluate(mode=>vdTool.bake(mode),name);
   const pixels=await get('tile',bytes);
   if(name==='dome')saveDome(pixels,w,h);
   else{
     let image=sharp(pixels,{raw:{width:w,height:h,channels:4}}).flip();
     // The terrain alpha carries the understory mask for the editable material.
     const info=await image.webp({quality:name==='tar'?94:91,alphaQuality:96,effort:4}).toFile(path.join(out,name+'.webp'));
     console.log(name,info.size)
   }
   console.log('Baked',name,w,h)
 }
}).catch(err=>{console.error(err);process.exitCode=1});
