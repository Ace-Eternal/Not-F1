const pavementGroup=new THREE.Group(), mirrorCamera=new THREE.PerspectiveCamera(),mirrorMatrix=new THREE.Matrix4();
scene.add(pavementGroup);
const reflection=new THREE.WebGLRenderTarget(960,540,{type:hdr,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
const roadUniforms={rndMap:{value:grainAtlas},puddleMap:{value:reflection.texture},
 mirrorVP:{value:mirrorMatrix},trackLen:{value:trackLength},reflectStrength:{value:0}};
function drawTar(){
 const r=rng(5893),n=1024;
 let t=tex(n,n*2,(g,w,h)=>{
  let img=g.createImageData(w,h),a=img.data;
  for(let i=0;i<a.length;i+=4){
    let v=130+((r()+r()+r())-1.5)*62;
    if(r()<.082)v*=.6;
    a[i]=a[i+1]=a[i+2]=v;a[i+3]=255;
  }
  g.putImageData(img,0,0);g.lineCap='round';
  for(let j=0;j<41000;j++){
   let x=r()*w,y=r()*h,v=r(),rr=.4+r()*1.55;
   g.fillStyle=v<.5?'rgba(18,20,20,.32)':'rgba(238,234,223,.33)';
   g.beginPath();g.ellipse(x,y,rr,rr*(.44+r()*.43),r()*7,0,6.29);g.fill()
  }
  function crack(x,y,a,n,width){
   g.strokeStyle='rgba(8,7,6,.65)';g.lineWidth=width;
   let forks=[];g.beginPath();g.moveTo(x,y);
   for(let i=0;i<n;i++){
    a+=(r()-.5)*.73;let l=r()*9+3;
    x+=Math.sin(a)*l;y+=Math.cos(a)*l;g.lineTo(x+r()*2,y+r()*2);
    if(r()<.09&&width>.74)forks.push([x,y,a+(r()-.5)*3,Math.floor(n*.26),width*.58]);
   }
   g.stroke();for(let f of forks)crack(...f)
  }
  for(let i=0;i<11;i++)crack(42+r()*900,45+r()*1770,r()*6.28,12+r()*53,.65+r()*.94);
  for(let i=0;i<9;i++){
   let x=r()*915,y=r()*1690,w=30+r()*77,h=33+r()*228;
   g.fillStyle='rgba(8,9,13,.115)';g.fillRect(x,y,w,h);g.lineWidth=1.4;g.strokeStyle='rgba(12,12,12,.28)';g.strokeRect(x,y,w,h)
  }
  for(let i=0;i<75;i++){
   let x=r()*w,y=r()*h*.8,run=45+r()*430;
   g.strokeStyle='rgba(28,27,25,.08)';g.lineWidth=1+r()*12;
   g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x-13,y+run*.49,x+15,y+run);g.stroke()
  }
 });
 t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;
 t.colorSpace=THREE.NoColorSpace;return t;
}
// A non-tiling maintenance and tyre-deposit atlas. Resolution is 5.5 cm
// across the track and 9.6 cm along it. Two metres of overlap hide the
// seams where the unfolded closed circuit wraps into the eight panels.
function trackHistory(line){
 const r=rng(4305),period=trackLength/8,unit=256/14,step=4096/(period+4);
 function lineOffset(i){
   const p=line.at(i);
   return (p.x-p.road.x)*p.road.rx+(p.z-p.road.z)*p.road.rz
 }
 function center(t){
   const s=wrap(t)/line.step,i=Math.floor(s);
   return mix(lineOffset(i),lineOffset(i+1),s-i)
 }
 const repairs=[],prints=[],chips=[];
 for(let i=0;i<69;i++){
   const s=trackLength*r(),d=(r()<.5?1:-1)*(.72+5*r());
   repairs.push([d,s,.265+r()*1.76,1.32+r()*r()*15.8,r()])
 }
 function pass(t,len,d0,d1,turn,tone,w,grid=false){
   const k=2+7*r(),bend=r()*.47,one=r()>.59;
   for(let side of [-1,1]){
     const a=(one?mix(.09,.39,r()):.78)*tone;
     const v=side*(.747+r()*.095);
     for(let groove=0;groove<4;groove++){
       const dx=v+(groove-1.5)*.058;
       const points=[];
       let f=groove===0?-.011:.017*r();
       for(let m=0;m<=32;m++){
         const u=m/32,s=t+len*u;
         const d=(grid?0:center(s))+mix(d0,d1,u)+turn*u*(1-u)*4;
         const wiggle=.072*Math.sin(u*k+bend)+f;
         points.push([d+dx+wiggle+(r()-.5)*.012,s])
       }
       prints.push([points,w*(.66+r()*.42),a*(.38+.62*r())])
     }
   }
 }
 for(let i=0;i<line.n;i++){
   const k=Math.abs(line.at(i).k);
   if(k<.008)continue;
   let apex=true;
   for(let j=-8;j<=8;j++)if(Math.abs(line.at(i+j).k)>k){apex=false;break}
   if(!apex)continue;
   const t=i*line.step,inside=Math.sign(line.at(i).k);
   for(let j=0;j<3+Math.round(k*106);j++){
     const d=1.38*(r()-.5);
     pass(t-27-r()*69,7+40*r(),d,d+r()*.49-.18,.32*r()-.16,.195+.374*r(),.083)
   }
   pass(t-16-r()*41,14+r()*24,inside*.38,-inside*(1.4+r()*2.1),.34*inside,.75,.099);
   // Scrubbed fragments collect outside the racing line, downstream of the apex.
   for(let j=0;j<524;j++){
     const d=-inside*(3.46+2.92*Math.sqrt(r()));
     const s=t-11+r()*73;
     if(Math.abs(d-center(s))>1.82)chips.push([d,s,r()])
   }
 }
 for(let j=0;j<22;j++){
   const side=j%2?1:-1,t=-(side>0?8:3.5)-9*Math.floor(j/2);
   for(let i=0;i<3;i++){
     const d=2.57*side+(r()-.5)*.24;
     pass(t-3.8+.67*r(),2.6+6.7*r(),d,d+(r()-.5)*.47,r()*.13-.065,.17+r()*.39,.094,true)
   }
 }
 const texel=tex(2048,4096,g=>{
   g.fillStyle='black';g.fillRect(0,0,2048,4096);
   g.globalCompositeOperation='lighter';
   for(let tile=0;tile<8;tile++){
     const lo=tile*period-2,hi=lo+period+4;
     g.save();g.beginPath();g.rect(tile*256,0,256,4096);g.clip();
     g.translate(tile*256+128,4096);g.scale(unit,-step);g.translate(0,-lo);
     for(const shift of [-trackLength,0,trackLength]){
       g.save();g.translate(0,shift);
       for(const [d,s,w,h,n] of repairs){
         if(s+h+shift<lo||s+shift>hi)continue;
         g.fillStyle='rgba(0,0,255,'+(.25+.69*n)+')';g.fillRect(d-w/2,s,w,h);
         g.lineWidth=.074;g.strokeStyle='rgba(187,0,91,.41)';g.strokeRect(d-w/2,s,w,h)
       }
       for(const [points,w,tone] of prints){
         const start=points[0][1],end=points[points.length-1][1];
         if(start+shift>hi||end+shift<lo)continue;
         const grad=g.createLinearGradient(0,start,0,end);
         for(const [u,v] of [[0,0],[.15,.85],[.46,1],[.66,.63],[1,0]])grad.addColorStop(u,'rgba(255,0,0,'+(tone*v)+')');
         g.beginPath();g.lineWidth=w;g.strokeStyle=grad;
         for(let j=0;j<points.length;j++)j?g.lineTo(...points[j]):g.moveTo(...points[j]);
         g.stroke()
       }
       for(const [d,s,v] of chips){
         if(s+shift<lo||s+shift>hi)continue;
         g.fillStyle='rgb(0,238,0)';g.fillRect(d,s,.036+.091*v,.044+.164*v)
       }
       g.restore()
     }
     g.restore()
   }
 });
 texel.colorSpace=THREE.NoColorSpace;texel.anisotropy=8;
 return texel
}
// Surface-space wetness is shared with the tyre model using an arc-length lookup.
function makeRoadMaterial(){
 const cols=160, rows=4096, field=new Uint8Array(cols*rows);
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++) field[j*cols+i]=Math.round(255*wetness((j+.5)*trackLength/rows,-8+(i+.5)*24/cols));
 const wetMap=new THREE.DataTexture(field,cols,rows,THREE.RedFormat);wetMap.wrapT=THREE.RepeatWrapping;
 wetMap.magFilter=wetMap.minFilter=THREE.LinearFilter;wetMap.needsUpdate=true;
 roadUniforms.waterField={value:wetMap};roadUniforms.roadGrain={value:drawTar()};
 // Store the signed distance of the simulated racing line from the road
 // centre, as well as braking zones, in an arc-length texture.
 const line=racingLine??=buildLine(),offsets=new Uint8Array(line.n*4);
 for(let i=0;i<line.n;i++){
    const p=line.at(i),road=p.road;
    const offset=(p.x-road.x)*road.rx+(p.z-road.z)*road.rz;
    offsets[i*4]=Math.round((.5+offset*.1)*255);
    offsets[i*4+1]=Math.round(smooth(.004,.022,Math.abs(line.at(i+9).k))*255);
    offsets[i*4+2]=Math.round(clamp(.5+road.k*17,0,1)*255);
    offsets[i*4+3]=255;
 }
 const lineMap=new THREE.DataTexture(offsets,line.n,1);
 lineMap.wrapS=THREE.RepeatWrapping;lineMap.magFilter=lineMap.minFilter=THREE.LinearFilter;lineMap.needsUpdate=true;
 roadUniforms.lineMap={value:lineMap};roadUniforms.historyMap={value:trackHistory(line)};
 const mat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.78});
 mat.name='Race surface / wet aggregate, rubber, resin and paint';
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,roadUniforms);scanUniforms(sh,'asphalt','asphaltNR');
  sh.vertexShader='varying vec2 roadUV; varying vec3 surfacePoint;\n'+sh.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   roadUV=uv;surfacePoint=position;`);
  sh.fragmentShader=noiseGLSL+`
  varying vec2 roadUV;
  varying vec3 surfacePoint;
  uniform mat4 mirrorVP;
  uniform sampler2D puddleMap,roadGrain,waterField,lineMap,historyMap,asphaltTex,asphaltNRTex;
  uniform float reflectStrength,trackLen;
  float stripe(float q,float halfWidth){
    float aa=clamp(fwidth(q)*.62,.002,.13);return 1.-smoothstep(halfWidth-aa,halfWidth+aa,abs(q));
  }
  `+sh.fragmentShader.replace('#include <map_fragment>',`
   float d=roadUV.x,s=mod(roadUV.y+trackLen*.5,trackLen)-trackLen*.5;
   vec2 p=vec2(d,s);
   vec2 local=vec2(d,-s);
   float grit=texture2D(roadGrain,local*vec2(.084,.042)+vec2(.52,.25)).r;
   vec3 stones=texture2D(rndMap,local*.235).rgb-.5;
   float mottling=fractal(p*vec2(.68,.3)+31.);
   float moist=texture2D(waterField,vec2((d+8.)/24.,roadUV.y/trackLen)).r;
   float fine=fractal(p*vec2(4.3,3.32));
   float mask=moist*.62+fractal(p*vec2(.53,.29)+vec2(23.,19.))*.495+.165*(fine-.5);
   vec3 guide=texture2D(lineMap,vec2(roadUV.y/trackLen+.00065104,.5)).rgb;
   float so=mod(s+trackLen,trackLen)/(trackLen*.125);
   vec2 panel=vec2((floor(so)+.5+clamp(d,-6.61,6.61)/14.)*.125,(fract(so)*trackLen*.125+2.)/(trackLen*.125+4.));
   vec2 dd=vec2(d/112.,s/(trackLen*.125+4.));
   vec3 patina=textureGrad(historyMap,panel,dFdx(dd),dFdy(dd)).rgb*(1.-smoothstep(6.03,6.43,abs(d)));
   float line=(guide.r-.5)*10.+.036*sin(s*.17);
   float dist=d-line;
   float tracks=abs(abs(dist+.037*sin(.24*s)+.042*sin(.078*s))-.81);
   float lane=exp(-dist*dist*.327);
   float scrub=exp(-tracks*tracks*8.9);
   float rubber=lane*.185+(.124+.169*guide.g)*scrub*(.69+.66*valNoise(p*vec2(12.,.22)));
   float slip=valNoise(vec2(dist*14.,s*.088));
   rubber+=.197*guide.g*exp(-tracks*tracks*50.)*(.36+slip)*smoothstep(.29,.64,valNoise(p*vec2(.13,.12)));
   rubber=clamp(rubber+.547*patina.r*(.67+.56*slip),0.,.78);
   float drained=lane*.103+scrub*.103+smoothstep(5.58,6.46,abs(d))*.072;
   float crossfall=clamp((guide.b-.5)*.062*d,-.037,.037);
   float shoulderFlow=.033*smoothstep(3.,5.2,abs(d));
   float pool=smoothstep(.74,.928,mask-drained+.049*stones.y+crossfall+shoulderFlow);
   float wet=smoothstep(.221,.773,mask-lane*.062-scrub*.084);
   vec2 aggregateUV=local*vec2(.237,.238)+vec2(.47,.828);
   vec3 scan=texture2D(asphaltTex,aggregateUV).rgb;
   vec3 chip=texture2D(asphaltTex,mat2(.494,-.867,.867,.494)*aggregateUV*1.413).rgb;
   scan=mix(scan,chip,.12+.45*patina.b+.28*smoothstep(.28,.7,mottling));
   vec3 aggregate=texture2D(asphaltNRTex,aggregateUV).rgb;
   float tarBreak=1.-.39*exp(-abs(d+.74+.045*sin(s*.77))*82.);
   tarBreak*=1.-.28*exp(-abs(abs(d-.46)-3.61+.011*sin(s*2.6))*110.);
   float edge=smoothstep(5.42,6.17,abs(d))*(1.-smoothstep(6.42,7.61,d));
   float spill=smoothstep(.62,.73,texture2D(rndMap,p*.027).g);
   float outside=clamp(1.-lane,0.,1.)*smoothstep(1.58,5.62,abs(d));
   float marbles=outside*smoothstep(.23,.73,.87*spill+.26*valNoise(p*.94));
   float luminance=(.084-.039*wet-.015*pool)*(.54+grit*.902+.25*stones.b+.08*stones.r)*(.752+mottling*.517)*(1.-rubber)*tarBreak;
   luminance*=(1.-.199*edge-.32*marbles)*(1.-.311*patina.b-.67*patina.g);
   vec3 substrate=vec3(.904,.962,1.)*luminance*clamp(.445+scan*vec3(29.,34.,37.),vec3(.45),vec3(2.4));
   // The bright fringe at a seam is a different material, not painted lines.
   substrate+=vec3(.017,.014,.011)*stripe(abs(d+.74+.045*sin(s*.77))-.032,.008);
   float paint=stripe(abs(d)-5.86+.014*(2.*fine-1.),.078);
   float fade=1.-smoothstep(65.,118.,length(cameraPosition-surfacePoint));
   if(abs(s)<180.){
    // Double taper on pit approach, staggered starting boxes, two chequer rows.
    if(d>5.54 && ((s> -158.&&s< -119.)||(s>141.&&s<180.)))paint*=step(.47,fract(s*.329));
    if(d>6.0 && s>-125. && s<147.)paint=max(paint,stripe(d-6.43,.052));
    if(s<0.&&s>-110.&&abs(d)<4.8){
     float lateral=abs(abs(d)-2.57);
     float g=mod(-s-(d>0.?8.:3.5)+.5,9.)-.5;
     float marks=max(stripe(g,.065)*step(lateral,1.25),stripe(lateral-1.2,.058)*step(0.,g)*step(g,1.26));
     paint=max(paint,marks);
     if(abs(g-3.56)<.065&&lateral<.44)substrate=vec3(.7,.395,.059);
    }
    if(abs(s)<.56 && abs(d)<5.86){
      float checker=mod(floor(d/.49)+step(0.,s),2.);
      substrate=mix(vec3(.013),vec3(.64,.61,.53),checker);
    }
    paint=max(paint,stripe(abs(s)-.65,.042)*step(abs(d),5.9));
   }
   float erosion=clamp(.78+.56*(grit-.5)+stones.r*.23-2.2*max(0.,.385-grit)-.31*rubber+.18*(fine-.5),.063,1.);
   diffuseColor.rgb=mix(substrate,vec3(.73,.705,.625),paint*erosion);
   float cover=1.-smoothstep(7.,14.4,abs(roadUV.y-1406.));
   diffuseColor.rgb*=mix(vec3(1.),vec3(.522,.454,.362),cover);
   float grainSlope=(.29+.31*grit)*(1.-.93*pool);
   vec2 corrugation=texture2D(rndMap,local*.019).gb-.5;
   `).replace('#include <roughnessmap_fragment>',`
    float roughnessFactor=clamp(.934-wet*.411-pool*.356+.106*paint+.106*stones.x+.235*(aggregate.b-.82)+.032*scrub-.071*patina.b+.054*patina.r,.146,.956);
   `).replace('#include <normal_fragment_maps>',`
    vec3 granular=vec3(aggregate.r-.5,.0,aggregate.g-.5);
    vec3 roughNormal=(granular*.98+vec3(stones.r,.0,stones.g)*.24)*grainSlope+vec3(corrugation.x,0.,corrugation.y)*.011;
    normal=normalize(normal+mat3(viewMatrix)*roughNormal*fade);
   `).replace('#include <opaque_fragment>',`
    vec4 rc=mirrorVP*vec4(surfacePoint,1.);
    vec2 mu=.5+.5*rc.xy/max(rc.w,.001);
    float inView=smoothstep(.0,.035,min(min(mu.x,mu.y),min(1.-mu.x,1.-mu.y)));
    float planar=reflectStrength*(1.-smoothstep(19.,69.,length(cameraPosition-surfacePoint)))*inView*step(.0,rc.w);
    if(planar>.001) {
     float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
     float fres=.048+.94*pow(1.-nv,4.2);
     vec2 shift=(stones.gb*.048+corrugation*.019)*(1.-pool*.899)+.0025*corrugation;
     vec3 reflection=textureLod(puddleMap,mu+shift,max(0.,roughnessFactor*6.8-.87)).rgb;
     float film=mix(.026,.189,wet)*(.82+.41*grit);
     float opacityFilm=mix(film,.667,pool)*(.233+fres*.768)*(1.-.24*paint);
     reflection/=1.+.083*max(max(reflection.r,reflection.g),reflection.b);
     outgoingLight=mix(outgoingLight,reflection*vec3(.89,.945,1.),planar*opacityFilm);
    }
    float stripLight=exp(-.5*pow(abs(abs(d)-5.59),2.))*(.615+.385*cos(roadUV.y*1.571));
    outgoingLight+=vec3(.098,.057,.022)*cover*stripLight;
    #include <opaque_fragment>
   `);
 };
 return mat;
}
// A single contiguous index range per strip, including the wrap over
// start/finish. Keep the mesh and all normals intact for static views.
const courseStrips=[];
function registerStrip(mesh,begin,end,count,stride,reach){
 const g=mesh.geometry,original=g.index,rate=count/(end-begin);
 const extra=reach?Math.min(count,Math.ceil((2*reach+3)*rate)):0;
 const buffer=new original.array.constructor(original.count+stride*extra);
 buffer.set(original.array);buffer.set(original.array.subarray(0,stride*extra),original.count);
 const wrapped=new THREE.BufferAttribute(buffer,1);
 courseStrips.push({g,original,wrapped,begin,end,count,stride,rate,reach});
 // Both ends of the driving window can be outside the lens. The sun,
 // reflected eye and rear-facing lenses see different parts of the strip.
 const step=Math.ceil(rate*28),blocks=[],point=vec(),positions=g.attributes.position;
 const vp=new THREE.Matrix4(),frustum=new THREE.Frustum();
 for(let a=0;a<count+extra;a+=step){
   const box=new THREE.Box3(),b=Math.min(count+extra,a+step);
   for(let i=a*stride;i<b*stride;i++)box.expandByPoint(point.fromBufferAttribute(positions,buffer[i]));
   blocks.push(box)
 }
 let start,length;
 function clip(eye){
   if(g.index!==wrapped)return;
   start=g.drawRange.start;length=g.drawRange.count;
   if(!length)return;
   frustum.setFromProjectionMatrix(vp.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse));
   const size=stride*step;
   let a=Math.floor(start/size),b=Math.ceil((start+length)/size);
   while(a<b&&!frustum.intersectsBox(blocks[a]))a++;
   while(b>a&&!frustum.intersectsBox(blocks[b-1]))b--;
   const first=Math.max(start,a*size),last=Math.min(start+length,b*size);
   g.setDrawRange(first,Math.max(0,last-first))
 }
 function reset(){if(g.index===wrapped)g.setDrawRange(start,length)}
 mesh.onBeforeRender=(renderer,scene,eye)=>clip(eye);
 mesh.onBeforeShadow=(renderer,object,eye,light)=>clip(light);
 mesh.onAfterRender=mesh.onAfterShadow=reset
}
function trimStrips(s,enabled){
 for(const strip of courseStrips){
   const {g,original,wrapped,begin,end,count,stride,rate,reach}=strip;
   if(!enabled){
     if(g.index!==original){g.setIndex(original);g.setDrawRange(0,Infinity)}
     continue
   }
   if(g.index!==wrapped)g.setIndex(wrapped);
   if(!reach){g.setDrawRange(0,original.count);continue}
   const lo=s-reach,hi=s+reach;
   let a=Math.floor((lo-begin)*rate),b=Math.ceil((hi-begin)*rate);
   if(lo<begin)a=count+Math.min(0,Math.floor((lo+trackLength-end)*rate));
   if(lo<begin||hi>end)b=count+Math.max(0,Math.ceil(((lo<begin?hi:hi-trackLength)-begin)*rate));
   g.setDrawRange(a*stride,(b-a)*stride)
 }
}
function ribbon(start,end,count,shapeFn,material,parent=pavementGroup,shadow=false){
 let pos=[],uv=[],idx=[],width;
 for(let j=0;j<=count;j++){
   const s=mix(start,end,j/count),p=sample(s),strip=shapeFn(s,p);width=strip.length;
   for(let i=0;i<width;i++){
    let [d,h,u=d,v=s]=strip[i];pos.push(p.x+p.rx*d,p.y+Math.tan(p.bank)*d+h,p.z+p.rz*d);uv.push(u,v);
    if(j&&i){let n=j*width+i;idx.push(n-width-1,n-width,n,n-width-1,n,n-1)}
   }
 }
 let mesh=new THREE.Mesh(meshData(pos,idx,uv),material);mesh.castShadow=shadow;mesh.receiveShadow=true;parent.add(mesh);
 if(end-start>trackLength*.8&&count>2000){
   const curb=material.name.startsWith('Rolled rumble');
   const rail=material.name.startsWith('Armco');
   registerStrip(mesh,start,end,count,6*(width-1),curb?425:rail?665:0)
 }
 return mesh;
}
function makePavement(){
 const tar=makeRoadMaterial();
 ribbon(0,trackLength,N,s=>[[-6.42,0],[0,0],[6.42,0],[6.43+9.56*pitBlend(s),0]],tar);
 const bed=new THREE.MeshStandardMaterial({map:scans.ballast,normalMap:scans.ballastN,
    normalScale:new THREE.Vector2(.76,.76),color:new THREE.Color(1.22,1.089,.898),
    roughness:.938,side:THREE.DoubleSide});
 bed.name='Gravel trap / river rock';
 const curbstone=tex(256,512,(g,w,h)=>{
   let r=rng(11);g.fillStyle='#e3decc';g.fillRect(0,0,w,h);g.fillStyle='#ae2f24';g.fillRect(0,0,w,h/2);
   for(let j=0;j<7;j++){g.fillStyle='#302c2b31';g.fillRect(0,j*85.4,w,3);g.fillStyle='#f1ede42b';g.fillRect(0,j*85.4+4,w,2)}
   for(let i=0;i<11000;i++){g.fillStyle=r()>.5?'#20191239':'#f6ebdb2e';g.fillRect(r()*w,r()*h,r()*4,r()*3)}
   g.fillStyle='#21221e33';g.fillRect(0,0,27,h);g.fillRect(w-28,0,28,h)
 });
 curbstone.wrapT=THREE.RepeatWrapping;
 const curb=new THREE.MeshStandardMaterial({map:curbstone,side:THREE.DoubleSide,roughness:.62});
 curb.name='Rolled rumble strips / chipped red and white paint';
 curb.onBeforeCompile=sh=>{
   scanUniforms(sh,'cement','cementN');
   sh.fragmentShader='uniform sampler2D cementTex,cementNTex;\n'+sh.fragmentShader
     .replace('#include <map_fragment>',`
       #include <map_fragment>
       vec2 seamUV=vec2(vMapUv.x*.54,vMapUv.y*1.81);
       vec3 grit=texture2D(cementTex,seamUV).rgb;
       float wear=smoothstep(.68,.946,vMapUv.x)+.43*(1.-smoothstep(.0,.38,vMapUv.x));
       float chips=smoothstep(.22,.34,grit.r+wear*.129);
       diffuseColor.rgb*=.618+grit*1.34;
       diffuseColor.rgb=mix(diffuseColor.rgb,grit*.88,chips*.68);`)
     .replace('#include <normal_fragment_maps>',`
       vec2 seamN=texture2D(cementNTex,seamUV).rg-.5;
       normal=normalize(normal+mat3(viewMatrix)*vec3(seamN.x,0.,seamN.y)*.5);`);
 };
 const drainmap=tex(256,256,(g,w,h)=>{
  g.fillStyle='#565953';g.fillRect(0,0,w,h);
  for(let i=0;i<15;i++){g.fillStyle='#222423';g.fillRect(28,i*17,200,11);g.fillStyle='#adad98';g.fillRect(28,i*17+11,200,2)}
  g.strokeStyle='#282a29';g.lineWidth=8;g.strokeRect(2,2,w-4,h-4)
 });
 drainmap.wrapT=THREE.RepeatWrapping;
 const drain=new THREE.MeshStandardMaterial({map:drainmap,side:THREE.DoubleSide,roughness:.47,metalness:.45});
 for(let side of [-1,1]){
   ribbon(0,trackLength,N,(s,p)=>{
    const h=clamp((limit(s,side)-11.36)*6,0,1)*(1-pitBlend(s));
    return [[side*6.44,-.13+.12*h,0,s/2.86],[side*limit(s,side),-.13+.12*h,(limit(s,side)-6.44)/2.86,s/2.86]];
   },bed);
   ribbon(0,trackLength,Math.ceil(trackLength/3.2)*18,(s,p)=>{
    let r=smooth(.002,.0045,Math.abs(p.k))*(1-pitBlend(s)),h=.015+.046*r;
    const rib=(.5+.5*Math.cos(s*11.78))*.017*r;
    return [[side*6.04,-.1+.105*r,0,s/3.2],[side*6.31,-.1+h+.094*r+rib,.32,s/3.2],[side*6.81,-.1+.136*r+rib,.88,s/3.2],[side*6.96,-.1,1,s/3.2]]
   },curb);
   ribbon(-88,112,128,s=>[[side*6.04,.006,0,s/.64],[side*6.31,.006,1,s/.64]],drain);
 }
}
const mirrorTarget=vec(),mirrorUp=vec(),roadPlane=new THREE.Plane(),tangent=vec(),planeCentre=vec();
function capturePlane(){
 // Local tangent mirror. The normal contains both superelevation and grade.
 // Blend no previous frame into the projected texture: the matrix belongs to
 // the same eye pose that generated its render target.
 const c=mirrorCamera,base=sample(state.s),tx=Math.tan(base.slope),tz=Math.tan(base.bank);
 tangent.set(-base.tx*tx-base.rx*tz,1,-base.tz*tx-base.rz*tz).normalize();
 planeCentre.set(base.x,base.y-.004,base.z);
 roadPlane.setFromNormalAndCoplanarPoint(tangent,planeCentre);
 c.position.copy(camera.position).addScaledVector(tangent,-2*roadPlane.distanceToPoint(camera.position));
 camera.getWorldDirection(mirrorTarget).reflect(tangent).add(c.position);
 c.up.copy(mirrorUp.set(0,1,0).applyQuaternion(camera.quaternion)).reflect(tangent);
 c.lookAt(mirrorTarget);c.fov=camera.fov+3;c.near=.075;c.far=camera.far;c.aspect=camera.aspect;
 c.updateProjectionMatrix();c.updateMatrixWorld();
 mirrorMatrix.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);
 nature.prepareReflection?.(c);
 // A secondary lens must not consume the primary camera's sun update
 // while the terrain is hidden and the car uses its reflection mesh.
 const shadow=renderer.shadowMap.needsUpdate,old=renderer.getRenderTarget();
 const compact=state.started&&!options.inspect&&car.reflectionDetail;
 pavementGroup.visible=terrainGroup.visible=renderer.shadowMap.needsUpdate=false;
 try{
   if(compact)compact(true);
   renderer.setRenderTarget(reflection);renderer.render(scene,c)
 }finally{
   if(compact)compact(false);
   renderer.setRenderTarget(old);renderer.shadowMap.needsUpdate=shadow;
   pavementGroup.visible=terrainGroup.visible=true
 }
}
