// Galvanised Armco with separate folded ribs, recessed mounting posts and a swept catch fence.
function makeBarriers(){
 let seed=rng(374);
 const texture=tex(1024,256,(g,w,h)=>{
   let grad=g.createLinearGradient(0,0,0,h);
   grad.addColorStop(0,'#f0ecda');grad.addColorStop(.14,'#b7b7ad');grad.addColorStop(.76,'#a6a699');grad.addColorStop(1,'#696c64');
   g.fillStyle=grad;g.fillRect(0,0,w,h);
   for(let i=0;i<83000;i++){g.fillStyle=seed()>.45?'#44403333':'#eeeee233';g.fillRect(w*seed(),h*seed(),seed()*5,seed()*2.5)}
   for(let i=0;i<60;i++){g.fillStyle='#323a3414';g.fillRect(w*seed(),0,seed()*14,h*seed()*.76)}
   g.fillStyle='#272d2c';g.fillRect(0,0,3,h);
   for(let j=0;j<4;j++){g.fillStyle='#fff3de';g.fillRect(3,0,2,h);g.fillStyle='#59594d';g.beginPath();g.arc(35+j%2*945,48+Math.floor(j/2)*142,5,0,7);g.fill()}
   g.fillStyle='#34413a';g.fillRect(0,10,w,24);g.fillStyle='#a74129';g.fillRect(0,37,w,7);
 });
 texture.wrapS=texture.wrapT=THREE.RepeatWrapping;
 const cast=new THREE.MeshStandardMaterial({map:texture,side:THREE.DoubleSide,roughness:.86});
 cast.name='Pit wall / weather seal';
 const grain=scans.cementN.clone();
 grain.repeat.set(1.46,.452);grain.needsUpdate=true;
 cast.normalMap=grain;cast.normalScale=new THREE.Vector2(.62,.62);
 cast.onBeforeCompile=sh=>{
   scanUniforms(sh,'cement');
   sh.fragmentShader='uniform sampler2D cementTex;\n'+sh.fragmentShader.replace('#include <map_fragment>',`
    #include <map_fragment>
    vec3 dry=texture2D(cementTex,vNormalMapUv).rgb;
    vec3 stain=texture2D(cementTex,vNormalMapUv*vec2(3.7,.49)).rgb;
    diffuseColor.rgb*=.569+dry*1.465+stain*.259;
    diffuseColor.rgb*=mix(.628,1.,smoothstep(.04,.44,vMapUv.y+stain.r*.175));
   `);
 };
 const meshTex=tex(256,256,(g,w,h)=>{
  g.lineWidth=3;g.strokeStyle='#504f4b';g.beginPath();
  for(let i=-256;i<=512;i+=32){g.moveTo(i,0);g.lineTo(i+256,256);g.moveTo(i,0);g.lineTo(i-256,256)}
  g.stroke();g.fillStyle='#323936';g.fillRect(0,0,w,4);g.fillRect(0,h-3,w,3);
 });
 meshTex.wrapS=meshTex.wrapT=THREE.RepeatWrapping;
 let safety=new THREE.MeshStandardMaterial({map:meshTex,transparent:true,depthWrite:false,opacity:.69,side:THREE.DoubleSide,roughness:.7});
 safety.forceSinglePass=true;safety.name='Catch fence / twisted wire';
 const zinc=tex(2048,256,(g,w,h)=>{
   let r=rng(9080);
   const stops=[[0,'#656255'],[.078,'#adb3b0'],[.181,'#d8d6cc'],[.294,'#959591'],[.36,'#726e62'],[.431,'#bfbbb4'],[.517,'#d4d3cb'],[.59,'#aba99e'],[.708,'#79776b'],[.79,'#bdbfb6'],[.9,'#d5d4ce'],[1,'#7e7e78']];
   let g0=g.createLinearGradient(0,0,0,h);for(let [x,c] of stops)g0.addColorStop(x,c);
   g.fillStyle=g0;g.fillRect(0,0,w,h);
   for(let j=0;j<58000;j++){
     g.fillStyle=r()<.55?'#2f2a231c':'#fffff922';
     g.fillRect(w*r(),h*r(),r()*13,r()*2.2)
   }
   for(let j=0;j<130;j++){
     g.fillStyle=r()<.72?'#60453126':'#ffffff4d';g.fillRect(w*r(),h*r(),r()*231,.63+.78*r())
   }
   for(let j=0;j<38;j++){
     let x=w*r(),y=h*r();g.fillStyle='#76543c50';g.fillRect(x,y,r()*4,r()*41);
     for(let i=0;i<9;i++)g.fillRect(x+18*(r()-.5),y+24*r(),r()*4,1.8*r())
   }
   g.fillStyle='#574f47';g.fillRect(2,0,4,h);g.fillStyle='#e4e3de';g.fillRect(6,0,4,h);
   for(let x of [35,91,w/2,w-27])for(let y of [50,125,204]){
     g.fillStyle='#5a5047';g.beginPath();g.arc(x-1,y+2,8,0,Math.PI*2);g.fill();
     g.fillStyle='#b8b8b3';g.beginPath();g.arc(x,y,6,0,Math.PI*2);g.fill();
     g.fillStyle='#e0ded3';g.fillRect(x-4,y-4,8,2)
   }
 });
 zinc.wrapS=THREE.RepeatWrapping;zinc.anisotropy=8;
 let metal=new THREE.MeshStandardMaterial({map:zinc,metalness:.52,roughness:.429,side:THREE.DoubleSide});
 metal.name='Armco / rolled galvanised steel';
 const posts=Array.from({length:32},()=>[]),shape=new THREE.BoxGeometry(1,1,1),dummy=new THREE.Object3D();
 function pole(s,d,y,w,h,b,c,lean=0){
   let p=sample(s);dummy.position.set(p.x+p.rx*d,roadY(s,d)+y,p.z+p.rz*d);
   dummy.scale.set(w,h,b);dummy.rotation.set(0,-Math.atan2(p.tx,-p.tz),lean,'YXZ');dummy.updateMatrix();
   posts[Math.floor(wrap(s)*posts.length/trackLength)].push([dummy.matrix.clone(),new THREE.Color(c)]);
 }
 const wall=(s,side)=>side===1&&s<=110&&s>=-80?7.5:side*limit(s,side);
 for(let side of [-1,1]){
   let lo=side>0?-80:-95,hi=side>0?110:123;
   for(let outer of [true,false]){
    let start=outer?hi:lo,stop=outer?lo+trackLength:hi;
    if(outer){
     // The outer right hand run ends behind the pit garages.
     if(side===1){start=111;stop=trackLength-81}
     const period=(stop-start)/Math.floor((stop-start)/3.15)*2;
     ribbon(start,stop,Math.ceil(stop-start),(s,p)=>{
       let d=limit(s,side)*side;
       return [[.115,.29],[0,.34],[0,.42],[.092,.5],[0,.565],[0,.64],[.092,.705],[0,.774],[0,.85],[.11,.89]].map(([dx,h])=>[d+side*dx,h,s/period,(h-.29)/.6]);
     },metal,scene,true)
    } else {
     ribbon(start,stop,127,s=>{
       let d=wall(s,side),a=d-side*.24,b=d+side*.24;
       return [[a,-.16,0],[a,.26,.25],[a+side*.08,.64,.6],[a+side*.08,1.1,1],[b,1.1,1],[b,-.16,0]].map(([d,h,v])=>[d,h,side*s/4,v])
     },cast,scene,true);
    }
    if(side===1&&!outer){
     for(let t of [start,stop])pole(t,7.5,.49,.49,1.22,.085,0xffab34);
    }
    if(outer){
     let count=Math.floor((stop-start)/3.15);
     for(let i=0;i<count;i++){
      let s=mix(start,stop,i/count),d=(limit(s,side)+.19)*side;
      pole(s,d,.34,.156,1.13,.15,0x868980);
      pole(s,d-side*.057,.585,.228,.237,.213,0x69675e);
      if(i%2===0){
        pole(s,d-side*.199,.604,.043,.047,.049,0x726f65);
        pole(s,d-side*.199,.386,.043,.048,.049,0x6f6a60);
      }
      if(i%6===0)pole(s,d-side*.23,.64,.08,.134,.228,0xf8d7a8)
     }
    }
   }
   const sections=side===1?[[-79,109],[190,370],[537,772],[962,1160],[1489,1720],[2130,2330],[2670,2934]]:[[-96,123],[280,590],[765,1139],[1499,1750],[1880,2031],[2270,2510],[2772,2995]];
   for(let [a,b] of sections){
     const n=Math.ceil((b-a)/4),raised=a<0,foot=raised?1.03:.73,head=raised?3.34:2.72;
     const offset=s=>wall(s,side)+(raised?.054:.42)*side;
     ribbon(a,b,n*3,s=>[[offset(s),foot,s/1.38,0],[offset(s),head,s/1.38,1.7],[offset(s)-side*.405,head+.425,s/1.38,2.1]],safety,scene);
     for(let j=0;j<=n;j++){
      let s=mix(a,b,j/n),d=offset(s);
      pole(s,d,(foot+head)/2,.068,head-foot+.23,.072,0x575d59);
      pole(s,d-side*.204,head+.216,.068,.619,.068,0x5f6562,side*.763);
     }
   }
 }
 // A single course-wide batch included every post and bolt in every local
 // shadow, even when almost the whole circuit was behind the camera.
 const steel=new THREE.MeshStandardMaterial({metalness:.39,roughness:.5});
 for(const section of posts){
   if(!section.length)continue;
   const m=new THREE.InstancedMesh(shape,steel,section.length);
   m.name='Rail stanchions and amber reflectors';
   section.forEach(([m4,c],i)=>{m.setMatrixAt(i,m4);m.setColorAt(i,c)});
   m.receiveShadow=m.castShadow=true;scene.add(m)
 }
 // A sealed strip under the pit building and another under the spectator stand.
 let platform=new THREE.MeshStandardMaterial({color:0x706c61,roughness:.83});
 for(let [x,w] of [[-16.3,19.8],[23,14.4]]){
  let base=new THREE.Mesh(new THREE.BoxGeometry(w,.26,212),platform);base.position.set(x,-.165,-12);base.receiveShadow=true;scene.add(base);
 }
}
