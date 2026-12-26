// The cuts are continuous layers of weathered earth. They follow the fence in
// plan, but joint position, inclination, block depth and bedding are independent.
function buildStonework(kit){
 const {track,site,whole,pick,range,pi,iron,al,linen,black,sand,red,green,ochre,metal,enamel,cement,pane,lamp,damper}=kit;
 const cliff=new THREE.MeshStandardMaterial({map:scans.cliff,normalMap:scans.cliffN,
    vertexColors:true,normalScale:new THREE.Vector2(1.24,1.24),side:THREE.DoubleSide,roughness:.893});
 cliff.name='Stratified road cut / sandstone and moss';
 cliff.onBeforeCompile=sh=>{
   scanUniforms(sh,'shale','lichen');sh.uniforms.rndMap={value:grainAtlas};
   sh.vertexShader='varying vec3 facePos,rockN;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfacePos=position;rockN=normal;');
   sh.fragmentShader=noiseGLSL+`
    varying vec3 facePos,rockN;
    uniform sampler2D shaleTex,lichenTex;
   `+sh.fragmentShader.replace('#include <map_fragment>',`
     // A cutting can turn from near-vertical to horizontal in one metre.
     // Project each face in metres rather than stretching the last UV row.
     vec3 axisWeights=pow(abs(normalize(rockN)),vec3(4.));
     axisWeights/=max(.0001,dot(axisWeights,vec3(1.)));
     float grain=valNoise(facePos.xz*.19+.17*facePos.y);
     vec3 layer=facePos*vec3(.159,.173,.159);
     layer.y+=dot(facePos.xz,vec2(.012,.016))+.022*grain;
     vec2 A=layer.zy,B=layer.xz,C=vec2(-layer.x,layer.y);
     diffuseColor.rgb*=axisWeights.x*texture2D(map,A).rgb+
       axisWeights.y*texture2D(map,B).rgb+axisWeights.z*texture2D(map,C).rgb;
   `).replace('#include <color_fragment>',`
     #include <color_fragment>
     vec2 beds=vec2(dot(facePos.xz,vec2(.91,.79)),facePos.y);
     float patchy=fractal(beds*.226);
     float staining=valNoise(beds*vec2(1.58,.125));
     float moss=smoothstep(.49,.889,abs(rockN.y)+patchy*.36);
     float flow=smoothstep(.58,.914,staining*.85+patchy*.29);
     vec3 faces=diffuseColor.rgb*(.788+.48*patchy)*(1.-.234*flow);
     vec3 cover=texture2D(lichenTex,A*1.74).rgb*axisWeights.x+
        texture2D(lichenTex,B*1.74).rgb*axisWeights.y+texture2D(lichenTex,C*1.74).rgb*axisWeights.z;
     vec3 scree=texture2D(shaleTex,A*1.09).rgb*axisWeights.x+
        texture2D(shaleTex,B*1.09).rgb*axisWeights.y+texture2D(shaleTex,C*1.09).rgb*axisWeights.z;
     vec3 plants=mix(scree*vec3(.714,1.25,.968),cover*vec3(.53,.937,.54),.49+.41*grain);
     diffuseColor.rgb=mix(faces,plants,.68*moss);
   `).replace('#include <normal_fragment_maps>',`
     vec2 na=texture2D(normalMap,A).rg-.5,nb=texture2D(normalMap,B).rg-.5,nc=texture2D(normalMap,C).rg-.5;
     vec3 detail=axisWeights.x*vec3(0.,na.y,na.x)+axisWeights.y*vec3(nb.x,0.,nb.y)+axisWeights.z*vec3(-nc.x,nc.y,0.);
     normal=normalize(normal+mat3(viewMatrix)*detail*1.26);
   `);
 };
 const small=new THREE.DodecahedronGeometry(1,0);
 const boulder=new THREE.MeshStandardMaterial({map:scans.cliff,normalMap:scans.cliffN,vertexColors:true,roughness:.9});
 boulder.name='Talus at road cut';
 for(const [from,to,side,H,rough,buffer] of [
  [479,659,-1,14.6,1,3.1],[699,802,1,6.1,.72,3.8],[1143,1191,1,5.1,.72,3.3],
  [1252,1403,-1,13.7,1.21,4.48],[1269,1406,1,12.6,1,4.6],
  [1411,1510,1,10.8,.98,5.5],[1412,1532,-1,14.2,1.2,3.48],
  [1761,1875,-1,5.39,.77,5.4],[2317,2493,1,9.32,.83,4.43],[2888,2968,-1,8.7,.98,3.68]
 ]){
   const pos=[],ix=[],colors=[],uv=[],heightSteps=22,cols=Math.ceil((to-from)*1.66),guide=[];
   for(let i=0;i<=cols;i++){
     const u=i/cols,s=mix(from,to,u),p=sample(s);
     let taper=smooth(0,.153,u)*(1-smooth(.792,1,u));
     if(Math.abs(s-1406)<30)taper=Math.max(taper,1-smooth(12,30,Math.abs(s-1406)));
     const base=limit(s,side)+buffer+noise2(s*.113,side*5);
     const h=H*taper*(.65+.37*noise2(s*.064,77)+.263*noise2(s*.288,side));
     guide.push([s,p,base,h]);
     for(let j=0;j<=heightSteps;j++){
       const v=j/heightSteps,t=clamp(v*1.26,0,1),top=smooth(.791,1,v),step=noise2(s*.11+.13*t,t*6);
       let inset=1.18*t+3.78*t*t+rough*(step*2.3+noise2(s*.42,t*12)-1.);
       const row=v*h,fissure=Math.pow(Math.abs(Math.sin(row*1.72-.133*s+noise2(.2*s,row*.21))),.34);
       const lip=.357*fissure*rough;
       const d=(base+inset+top*9.6-lip)*side;
       const x=p.x+p.rx*d,z=p.z+p.rz*d;
       let y=roadY(s,base*side)-.85+t*h+.724*noise2(s*.388,j)-.19;
       if(!j)y=Math.min(y,ground(x,z)-2.1);
       y=mix(y,Math.min(y-1.5,ground(x,z)-2.1),top);
       pos.push(x,y,z);uv.push(s*.124+.059*step,y*.13+top*1.99+.015*s);
       const shade=(.452+.54*smooth(0,.335,v))*(.54+.47*fissure)*(.914+.212*step);
       colors.push(shade,shade*(.88+.176*noise2(.114*s,v)),shade*.905);
       if(i&&j){
         let n=i*(heightSteps+1)+j,a=n-heightSteps-2,b=a+1,c=n-1;
         if(side>0)ix.push(a,b,n,a,n,c);else ix.push(a,n,b,a,c,n);
       }
     }
   }
   const g=meshData(pos,ix,uv);g.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
   const o=new THREE.Mesh(g,cliff);o.castShadow=o.receiveShadow=true;o.name='Talude '+from;whole.add(o);
   const fragments=site('Pedra / '+from,0,0,0,0,1900);
   for(let i=4;i<cols-5;i+=1+Math.floor(range(0,2))){
     const [s,p,d,h]=guide[i];
     if(h<1.17||Math.abs(s-1406)<16)continue;
     const t=(d+range(-.73,.68))*side,x=p.x+p.rx*t,z=p.z+p.rz*t;
     const w=range(.24,1.21),l=range(.57,1.51);
     fragments.place(small,boulder,pick([0xbfb2a5,0x887f71,0xd2cfba,0xb0ac92]),x,ground(x,z)+w*.13,z,
       w*l,w*.87,w,range(-pi,pi),range(-1,1),range(-1,1))
   }
   fragments.finish()
 }
}
