// Aurora F97 • double wishbones, outboard brakes and directional wet-weather tyres
function makeF97Wheels(root,body){
  const T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),pi=Math.PI,tau=2*pi;
  const add=(parent,x=0,y=0,z=0)=>{
    const p=new T.Group();p.position.set(x,y,z);parent.add(p);return p
  };
  // Rolling direction occupies U. The shoulders, blocks and both bead seats share a continuous UV chart.
  function surface(height){
    const random=rng(271997);
    let map=tex(4096,1536,(c,W,H)=>{
      const w=W/2,h=H/2;c.scale(2,2);
      c.fillStyle=height?'#bcbcbc':'#222325';c.fillRect(0,0,w,h);
      const tread=c.createLinearGradient(0,155,0,613);
      if(!height){
        for(const [t,col] of [[0,'#171819'],[.084,'#29292a'],[.25,'#373738'],[.45,'#323233'],[.63,'#39393a'],[.84,'#303031'],[.945,'#252526'],[1,'#18191a']])tread.addColorStop(t,col);
        c.fillStyle=tread;c.fillRect(0,155,w,458)
      }
      for(let i=0;i<4200;i++){
        c.fillStyle=random()<.54?'#14151717':'#9a938b13';
        c.fillRect(random()*w,random()*h,8+random()*91,.4+random()*.69)
      }
      const ring=(y,d,col)=>{c.fillStyle=col;c.fillRect(0,y,w,d)};
      for(const side of [1,-1]){
        c.save();
        if(side<0){c.translate(w,h);c.rotate(pi)}
        for(let y of [4,13,18,28,120,126,143,151,158]){
          ring(y,2,height?'#606060':'#171819');ring(y+2,1.6,height?'#ececec':'#414042')
        }
        for(let i=0;i<2;i++){
          c.save();c.translate(512+i*1024,72);c.rotate(pi);
          let ink=height?'#cfcfcf':'#e9cc72';c.fillStyle=ink;c.textAlign='center';c.textBaseline='middle';
          c.save();c.transform(1.25,0,-.25,1,0,0);c.font='900 84px Arial';c.fillText('VENTO',0,0);c.restore();
          for(let k=0;k<3;k++){
            let a=-232-23*k;
            c.beginPath();c.moveTo(a,-28);c.lineTo(a+16,-28);c.lineTo(a-9,29);c.lineTo(a-25,29);c.fill()
          }
          c.font='italic 900 29px Arial';c.fillText('R97 W',276,-9);
          c.font='bold 15px Arial';c.fillText('RADIAL    13″',276,17);
          c.fillStyle=height?'#c6c6c6':'#515153';c.font='bold 20px monospace';c.fillText('CIRCUITO',-390,0);
          for(let t=0;t<14;t++)c.fillRect(385+t*6,-13,2,20);
          c.fillStyle=height?'#c6c6c6':'#a33421';c.beginPath();c.arc(485,1,10,0,tau);c.fill();c.restore()
        }
        for(let i=0;i<256;i++){c.fillStyle=height?'#cdcdcd':'#464647';c.fillRect(i*8,133,2,7)}
        c.restore()
      }
      c.lineJoin='round';c.lineCap='round';
      function cut(width){
        const stroke=(tone,size,y)=>{c.save();c.translate(0,y);c.strokeStyle=tone;c.lineWidth=size;c.stroke();c.restore()};
        stroke(height?'#cccccc':'#505052',width+2,1.25);
        stroke(height?'#555555':'#161619',width+1,0);stroke(height?'#111111':'#0c0d10',width*.69,0)
      }
      for(let d of [-1,1]){
        c.save();c.translate(w,h/2);c.scale(-1,d);
        for(let y of [41,118]){
          ring(y-8,16,height?'#5e5e5e':'#19191a');ring(y-6,12,height?'#111111':'#090a0c');ring(y+7,1.4,height?'#dddddd':'#555557')
        }
        // Long angled water channels interleave with short shoulder grooves and fine sipes.
        for(let i=-2;i<=54;i++){
          let x=i*w/52+(d<0?1:0);
          c.beginPath();c.moveTo(x,0);c.bezierCurveTo(x+12,32,x+28,64,x+40,117);c.lineTo(x+51,174);c.lineTo(x+53,225);cut(7);
          c.beginPath();c.moveTo(x+66,145);c.lineTo(x+72,188);c.lineTo(x+73,208);cut(4.2);
          c.beginPath();c.moveTo(x+38,55);c.lineTo(x+50,83);c.lineTo(x+58,106);cut(2);
          c.beginPath();c.moveTo(x+15,9);c.lineTo(x+21,23);c.lineTo(x+29,32);cut(1.1)
        }
        c.restore()
      }
      for(let j=0;j<64;j++){
        const t=(j+.3)*w/64;
        for(const k of [28,139,629,740]){
          c.fillStyle=height?'#e1e1e1':'#424449';
          c.beginPath();c.arc(t,k,1.43,0,tau);c.fill()
        }
      }
      // The contact bands are abraded along the direction of travel
      for(let i=0;i<49700;i++){
        const x=random()*w,y=random()*h;
        c.fillStyle=random()>.57?'#10101242':'#aaa8a321';c.fillRect(x,y,random()*4.2+.2,random()*.917+.18)
      }
    });
    map.wrapS=T.RepeatWrapping;map.anisotropy=8;if(height)map.colorSpace=T.NoColorSpace;return map
  }
  // Each V-shaped cut follows the same cubic as the tread artwork. Reparametrise
  // the angular rings so groove floors stay aligned without uniformly subdividing
  // the whole wheel into thousands of slices.
  const contour=[[0,.163,-.834],[7,.172,-.868],[12,.177,-.881],[16,.181,-.914],[19,.184,-.915],
    [22,.187,-.911],[28,.193,-.918],[36,.199,-.954],[46,.208,-.979],[63,.228,-.989],
    [76,.241,-.997],[91,.256,-1],[104,.269,-.998],[116,.28,-.99],[130,.291,-.979],[142,.299,-.959],
    [151,.305,-.947],[159,.31,-.931],[169,.315,-.917],[180,.318,-.897],[190,.3206,-.875],
    [199,.322,-.855],[213,.3234,-.81],[226,.324,-.745]];
  for(let y of [236,246,256,258,260,262,270,272,274,276,284,295,308,323,333,335,337,339,347,349,351,353,364,374,380,384]){
    const gap=Math.min(Math.abs(y-266),Math.abs(y-343));
    const drop=gap<=4?.00517:gap<=6?.00407:gap<=8?.00039:0;
    contour.push([y,.326-.00182*((384-y)/158)**2-drop,(y-384)/215,drop])
  }
  contour.push(...contour.slice(0,-1).reverse().map(([y,r,s,drop])=>[768-y,r,-s,drop]));
  function channel(v){
    if(v>=174)return 51+2*Math.min(1,(v-174)/51);
    if(v>=117)return 40+11*(v-117)/57;
    // y(u) = 96u + 21u^3 is monotone. Invert it at the profile stations.
    let u=v/117;
    for(let i=0;i<4;i++)u-=(u*(96+21*u*u)-v)/(96+63*u*u);
    return 36*u+12*u*u-8*u*u*u
  }
  function tyreMesh(half,side){
    const vertices=[],uv=[],indices=[],g=new T.BufferGeometry(),grooves=[];
    const span=2048/52;
    const samples=[0,2.18,3.37,4.66,span*.337,span*.64,span-4.66,span-3.37,span-2.18];
    const segments=52*samples.length;
    for(let j=0;j<contour.length;j++){
      const [y,r,t,drop=0]=contour[j],v=Math.abs(y-384);
      const delta=channel(v)+.5*(1-side*clamp((y-384)/5,-1,1));
      for(let i=0;i<=segments;i++){
        const phase=samples[i%samples.length];
        const s=(Math.floor(i/samples.length)*span+phase-delta)/2048;
        const d=Math.min(phase,span-phase);
        const channelDepth=(1-smooth(185,226,v))*(d<2.4?.00487:d<3.5?.00377:d<5?.00032:0);
        const sunk=Math.max(drop,channelDepth)-drop;
        const a=tau*s;
        vertices.push(t*half,(r-sunk)*Math.cos(a),-(r-sunk)*Math.sin(a));
        uv.push(s,side>0?1-y/768:y/768);
        grooves.push(sunk);
        if(i&&j){const n=j*(segments+1)+i;indices.push(n-segments-2,n-1,n,n-segments-2,n,n-segments-1)}
      }
    }
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
    g.setAttribute('crossCut',new T.Float32BufferAttribute(grooves,1));
    g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    g.setIndex(indices);g.computeVertexNormals();
    const ns=g.attributes.normal;
    for(let j=0;j<contour.length;j++){
      const a=j*(segments+1),b=a+segments,v=V().fromBufferAttribute(ns,a).add(V().fromBufferAttribute(ns,b)).normalize();
      ns.setXYZ(a,v.x,v.y,v.z);ns.setXYZ(b,v.x,v.y,v.z)
    }
    return g
  }
  const rubberMap=surface(false),mould=surface(true);
  function rainTyre(spinner,hw,side){
    const hub={value:new T.Vector4(1,0,0,0)};
    const mat=new T.MeshPhysicalMaterial({map:rubberMap,bumpMap:mould,bumpScale:.00172,roughness:.56,
      clearcoat:.128,clearcoatRoughness:.377,metalness:.011,side:T.DoubleSide});
    mat.name='Vento • directional rain tyre';
    const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
    function warp(sh){
      sh.uniforms.rolling=hub;
      sh.vertexShader=`
        uniform vec4 rolling;
        attribute float crossCut;
        vec3 footprint(vec3 p){
          vec2 cs=rolling.xy;
          vec2 yz=mat2(cs.x,cs.y,-cs.y,cs.x)*p.yz;
          float shutter=smoothstep(.025,.395,rolling.w);
          yz+=normalize(yz)*crossCut*shutter;
          float loaded=max(0.,rolling.z-.326-yz.x);
          float edge=1.-smoothstep(.04,.19,abs(yz.y));
          p.x+=sign(p.x)*rolling.z*.54*edge*(1.-smoothstep(-.268,-.196,yz.x));
          yz.x+=loaded;
          return vec3(p.x,mat2(cs.x,-cs.y,cs.y,cs.x)*yz);
        }
      `+sh.vertexShader.replace('#include <begin_vertex>','vec3 transformed=footprint(position);')
        .replace('#include <beginnormal_vertex>',`
          #include <beginnormal_vertex>
          float blend=smoothstep(.025,.395,rolling.w)*smoothstep(.296,.318,length(position.yz));
          // Average only the cross cuts. Circumferential grooves remain visible.
          objectNormal=normalize(mix(objectNormal,vec3(objectNormal.x,normalize(position.yz)),blend));
        `)
    }
    mat.onBeforeCompile=sh=>{
      warp(sh);
      sh.fragmentShader='uniform vec4 rolling;\n'+sh.fragmentShader
        .replace('#include <map_fragment>',`
          #include <map_fragment>
          float blur=smoothstep(.018,.296,rolling.w);
          if(blur>.0){
            vec3 trail=vec3(0.);
            for(int j=0;j<9;j++)trail+=texture2D(map,vMapUv+vec2((float(j)-4.)*.01768*rolling.w,0.),2.05*blur).rgb;
            diffuseColor.rgb=mix(diffuseColor.rgb,trail/9.,blur);
          }
        `)
        .replace('#include <normal_fragment_maps>',`
          vec3 smoothBelt=normal;
          #include <normal_fragment_maps>
          normal=normalize(mix(normal,smoothBelt,blur*.93));
        `)
        .replace('#include <roughnessmap_fragment>',`
          #include <roughnessmap_fragment>
          float shoulder=abs(vMapUv.y-.5);
          float relief=texture2D(bumpMap,vBumpMapUv).r;
          roughnessFactor=clamp(.585-.127*relief+.086*smoothstep(.21,.39,shoulder)+.071*blur,.296,.72);
        `)
    };
    depth.onBeforeCompile=warp;
    const mesh=new T.Mesh(tyreMesh(hw,side),mat);
    mesh.unloadedRubber=mat.clone();
    mesh.customDepthMaterial=depth;mesh.receiveShadow=mesh.castShadow=true;spinner.add(mesh);
    return hub
  }
  const Ti=new T.MeshStandardMaterial({vertexColors:true,metalness:.76,roughness:.272,envMapIntensity:1.29,side:T.DoubleSide}),
    graphite=new T.MeshStandardMaterial({vertexColors:true,metalness:.29,roughness:.441,side:T.DoubleSide}),
    carbon=new T.MeshStandardMaterial({vertexColors:true,metalness:.37,roughness:.63,emissive:0xf43608,emissiveIntensity:0,side:T.DoubleSide});
  const ink=0x12151b,brass=0xd9a543,bright=0xe4e3e0,gun=0x51535b,alloy=0xbdbab3;
  let batches=new Map();
  function bake(g,m,c,x=0,y=0,z=0,rx=0,ry=0,rz=0){
    if(g.index)g=g.toNonIndexed();
    g.rotateX(rx);g.rotateY(ry);g.rotateZ(rz);g.translate(x,y,z);
    let count=g.attributes.position.count,colors=new Float32Array(3*count),color=new T.Color(c);
    for(let i=0;i<count;i++)color.toArray(colors,3*i);
    g.setAttribute('color',new T.BufferAttribute(colors,3));
    if(!batches.has(m))batches.set(m,[]);batches.get(m).push(g)
  }
  function mount(parent,g,m){
    let mesh=new T.Mesh(g,m);mesh.receiveShadow=mesh.castShadow=true;parent.add(mesh)
  }
  function flush(parent){
    for(let [m,gs] of batches)mount(parent,mergeGeometries(gs,false),m);
    batches.clear()
  }
  const axle=(m,c,x,y,z,r,width,n=20)=>bake(new T.CylinderGeometry(r,r,width,n),m,c,x,y,z,0,0,pi/2);
  const box=(m,c,x,y,z,w,h,d,b=0,rx=0,ry=0,rz=0)=>bake(b?new RoundedBoxGeometry(w,h,d,1,b):new T.BoxGeometry(w,h,d),m,c,x,y,z,rx,ry,rz);
  const ring=(m,c,x,r,d,n=84)=>bake(new T.TorusGeometry(r,d,8,n),m,c,x,0,0,0,pi/2);
  const lathe=(m,c,pts,n=104)=>bake(new T.LatheGeometry(pts.map(([r,x])=>new T.Vector2(r,x)),n),m,c,0,0,0,0,0,-pi/2);
  function rim(hw,s){
    // Magnesium barrel, polished flanges and valve stem
    lathe(Ti,gun,[[.165,-.89*hw],[.168,-.68*hw],[.158,.61*hw],[.164,.86*hw],[.154,.81*hw],[.153,-.83*hw]]);
    for(let d of [-1,1]){
      let h=hw*d;
      lathe(Ti,alloy,[[.169,.79*h],[.173,.875*h],[.174,.918*h],[.17,.936*h],[.16,.908*h],[.153,.86*h],[.15,.77*h]]);
      ring(Ti,bright,.924*h,.169,.0019,124);
      ring(Ti,gun,.918*h,.164,.00096,106);
      ring(Ti,alloy,.888*h,.172,.00108,106)
    }
    axle(Ti,gun,.86*hw,.142,.034,.005,.041,10);axle(Ti,brass,.976*hw,.142,.034,.005,.013,8);
    // Ten tapered spokes, softly dished into a six-sided coloured centre lock
    let face=hw-.036;
    const spoke=new T.Shape();
    spoke.moveTo(-.017,.036);spoke.lineTo(-.009,.110);spoke.lineTo(-.012,.156);
    spoke.lineTo(.012,.156);spoke.lineTo(.009,.110);spoke.lineTo(.017,.036);spoke.closePath();
    const blank=new T.ExtrudeGeometry(spoke,{depth:.014,bevelSize:.0021,bevelThickness:.0022,bevelSegments:1});
    blank.rotateY(pi/2);const pos=blank.attributes.position;
    for(let i=0;i<pos.count;i++)pos.setX(i,pos.getX(i)+.024*(pos.getY(i)-.036));
    for(let i=0;i<10;i++){
      let a=tau*i/10;
      bake(blank.clone(),Ti,0xb5b3af,face,0,0,a);
      axle(Ti,0x363842,face+.016,.044*Math.cos(a),.044*Math.sin(a),.004,.004,7)
    }
    axle(Ti,gun,-.015,0,0,.038,2*(face+.015),24);
    lathe(Ti,alloy,[[.062,face-.012],[.059,face+.005],[.051,face+.016],[.043,face+.016],[.035,face+.019],[.021,face+.019]],30);
    axle(Ti,0x2b2c30,face+.018,0,0,.035,.008,24);
    axle(Ti,s===1?0x4275bd:0xbf3125,face+.027,0,0,.029,.015,6);
    axle(Ti,0x171920,face+.035,0,0,.016,.005,16);
    ring(Ti,alloy,face+.037,.015,.0018,42);
    ring(Ti,gun,face+.016,.047,.00167,72);
    for(let k=0;k<10;k++){
      const a=tau*(k+.5)/10;
      axle(Ti,gun,face+.016,.0448*Math.cos(a),.0448*Math.sin(a),.0036,.0027,12);
      axle(Ti,brass,face+.0176,.0448*Math.cos(a),.0448*Math.sin(a),.0026,.0021,6);
      axle(Ti,ink,face+.0189,.0448*Math.cos(a),.0448*Math.sin(a),.00145,.001,6)
    }
    box(Ti,brass,face+.039,0,0,.004,.004,.038,0,.68);
  }
  function brakeDisc(hw){
    // Carbon-carbon disc with ventilated edge and attachment bobbins.
    // It shares wheel rotation and stays on the upright during service.
    const px=-hw+.048;
    axle(carbon,0x444146,px,0,0,.136,.021,40);
    for(let d of [-1,1]){
      let x=px+d*.013;
      lathe(carbon,0x6c6761,[[.081,x],[.135,x],[.137,x-.003*d],[.132,x-.005*d],[.081,x-.005*d]],40);
      axle(Ti,0x615f60,px+d*.015,0,0,.082,.008,24);
      for(let j=0;j<8;j++)axle(Ti,brass,px+d*.019,.071*Math.cos(j*pi/4),.071*Math.sin(j*pi/4),.004,.005,7)
    }
    for(let j=0;j<44;j++){
      let a=tau*j/44;
      box(carbon,0x181617,px,.136*Math.cos(a),.136*Math.sin(a),.014,.002,.012,0,a)
    }
  }
  function knuckle(hw,front){
    const x=-hw+.048,d=front?1:-1;
    axle(Ti,gun,-hw-.013,0,0,.042,.087,20);
    axle(Ti,0x292930,-hw-.046,0,0,.031,.036,16);
    box(graphite,0x33353b,-hw-.009,0,0,.049,.237,.051,.011);
    for(let a of [-1,1]){
      axle(Ti,0x67696b,-hw-.014,.106*a,0,.022,.051,14);
      axle(Ti,bright,-hw-.042,.106*a,0,.011,.01,6)
    }
    // Brake caliper and carbon intake with louvres. These follow steering, never wheel spin.
    box(graphite,0x6d685a,x,0,d*.115,.068,.138,.041,.011);
    for(let j=-1;j<=1;j++){
      axle(Ti,0xa59670,x,.037*j,d*.115,.018,.079,12);
      axle(Ti,0x464443,x-.041,.037*j,d*.115,.011,.006,8)
    }
    const inlet=-hw-.056;
    box(graphite,ink,inlet,-.007,-.101,.093,.144,.131,.021);
    box(graphite,0x383a41,inlet,-.003,-.168,.098,.144,.032,.013);
    box(graphite,0x06070a,inlet,-.003,-.186,.085,.124,.011,.005);
    for(let i=-2;i<=2;i++)box(graphite,0x474950,inlet,-.003+.022*i,-.192,.081,.0026,.01,0,.24);
    for(let i of [-1,1])box(graphite,ink,inlet+i*.017,-.002,-.194,.003,.122,.004);
    box(graphite,ink,-hw-.004,-.007,-.061,.109,.089,.101,.012);
    box(graphite,0x272930,-hw-.029,.018,.046,.052,.045,.107,.011)
  }
  const wheels=[],links=[];
  for(let front of [true,false])for(let s of [-1,1]){
    const z=front?-1.6:1.36,center=front?.83:.795,hw=front?.145:.189;
    const pivot=add(root,s*center,.326,z),upright=add(pivot),spinner=add(upright);
    spinner.name='Spin'+(front?'F':'R')+(s<0?'L':'R');
    upright.scale.x=s;
    const rubber=rainTyre(spinner,hw,s);
    rim(hw,s);flush(spinner);
    const rotor=add(upright);rotor.name='Rotor'+spinner.name.slice(4);
    brakeDisc(hw);flush(rotor);
    knuckle(hw,front);flush(upright);
    wheels.push({pivot,spinner,rotor,s,front,center,rubber});
    const pin=center-hw-.035;
    function link(x,y,z1,rise,setback,w,d,material,colour){
      links.push({pivot,at:V(s*x,y,z1),to:V(s*(pin-center),rise,setback),w,d,material,colour});
    }
    const beam=0x1b1f25;
    if(front){
      link(.127,.396,-1.888,.106,0,.010,.022,0,beam);
      link(.19,.431,-1.122,.106,0,.011,.022,0,beam);
      link(.106,.265,-1.901,-.106,0,.013,.022,0,beam);
      link(.181,.231,-1.089,-.106,0,.013,.025,0,beam);
      link(.151,.329,-1.494,.018,.086,.009,.014,1,0x45484a);
      link(.135,.507,-1.351,-.099,.003,.014,.016,1,0x34383c);
    }else{
      link(.174,.428,1.021,.106,0,.013,.023,0,beam);
      link(.081,.354,1.717,.106,0,.013,.024,0,beam);
      link(.184,.159,1.008,-.106,0,.014,.027,0,beam);
      link(.085,.156,1.719,-.106,0,.014,.026,0,beam);
      link(.103,.30,1.665,.018,.086,.009,.013,1,0x44474b);
      link(.134,.484,1.015,-.099,.003,.014,.017,1,0x46494c);
      link(.13,.333,1.36,0,0,.024,.024,2,0x282729)
    }
  }
  // All links share three instance buffers. Their endpoints follow the chassis and uprights independently.
  const bundle=(geo,material,count)=>{
    let p=new T.InstancedMesh(geo,material,count);p.castShadow=p.receiveShadow=true;p.frustumCulled=false;
    p.instanceMatrix.setUsage(T.DynamicDrawUsage);root.add(p);return p
  };
  const composite=new T.MeshStandardMaterial({color:0xffffff,roughness:.389,metalness:.305}),
    plated=new T.MeshStandardMaterial({color:0xffffff,roughness:.316,metalness:.685});
  const bars=bundle(new T.CylinderGeometry(1,1,1,10),composite,links.length);
  let count=0;
  for(let rod of links){
    const r=rod.w;rod.bands=[];
    for(let d of [0,1]){
      const collar=(t,h,radius,colour)=>rod.bands.push({t:d?1-t:t,h,radius,colour,id:count++});
      if(rod.material===2){
        collar(.074,.081,.044,0x242529);collar(.16,.014,.042,alloy);
        for(let j=0;j<5;j++)collar(.19+.024*j,.008,.039-.0021*j,0x16171c);
        collar(.31,.009,.031,0x787679)
      }else{
        collar(.043,.051,r*1.26,0x71737b);
        collar(.094,.014,r*1.36,rod.material?brass:gun);
        if(rod.material)collar(.135,.019,r*1.04,alloy)
      }
    }
  }
  const bands=bundle(new T.CylinderGeometry(1,1,1,10),plated,count);
  const pins=bundle(new T.SphereGeometry(1,10,6),plated,2*links.length);
  const tmp=new T.Object3D(),unit=V(0,1,0),a=V(),b=V(),axis=V(),across=V(),third=V(),frame=new T.Matrix4();
  links.forEach((l,i)=>{
    bars.setColorAt(i,new T.Color(l.colour));
    for(const c of l.bands)bands.setColorAt(c.id,new T.Color(c.colour));
    pins.setColorAt(i*2,new T.Color(gun));pins.setColorAt(i*2+1,new T.Color(0x9fa0a1))
  });
  function poseLinks(){
    body.updateMatrix();
    for(let i=0;i<links.length;i++){
      let l=links[i];
      a.copy(l.at).applyMatrix4(body.matrix);
      b.copy(l.to).applyQuaternion(l.pivot.quaternion).add(l.pivot.position);
      axis.subVectors(b,a);let length=axis.length();axis.normalize();
      across.crossVectors(axis,unit).normalize();third.crossVectors(across,axis);
      frame.makeBasis(across,axis,third);tmp.quaternion.setFromRotationMatrix(frame);
      tmp.position.lerpVectors(a,b,.5);tmp.scale.set(l.d,length,l.w);tmp.updateMatrix();bars.setMatrixAt(i,tmp.matrix);
      for(const band of l.bands){
        tmp.position.lerpVectors(a,b,band.t);
        tmp.scale.set(band.radius,band.h,band.radius);tmp.updateMatrix();bands.setMatrixAt(band.id,tmp.matrix)
      }
      tmp.scale.setScalar(l.w*1.74);
      tmp.position.copy(a);tmp.updateMatrix();pins.setMatrixAt(i*2,tmp.matrix);
      tmp.position.copy(b);tmp.updateMatrix();pins.setMatrixAt(i*2+1,tmp.matrix)
    }
    bars.instanceMatrix.needsUpdate=bands.instanceMatrix.needsUpdate=pins.instanceMatrix.needsUpdate=true
  }
  poseLinks();
  let heat=0;
  return function runF97Wheels(dt,state,time){
    const angle=Math.tan(state.steer),k=angle/2.96;
    for(let wheel of wheels){
      let steer=wheel.front?Math.atan(angle/(1-k*wheel.s*wheel.center)):0;
      wheel.pivot.rotation.y=-steer;
      let rolling=(state.speed-(state.yawRate||0)*wheel.center*wheel.s)/Math.cos(steer);
      if(!wheel.front)rolling*=1-(state.handbrake||0);
      else if(state.lockup)rolling=0;
      wheel.spinner.rotation.x=(wheel.spinner.rotation.x-dt*rolling/.326)%tau;
      wheel.rotor.rotation.x=wheel.spinner.rotation.x;
      const a=wheel.spinner.rotation.x,sw=options.inspect?0:Math.min(2.1,Math.abs(rolling)*.0078/.326);
      const load=.0081+.002*clamp(-wheel.s*state.roll*52,-1,1)+.0013*(wheel.front?-1:1)*clamp(state.pitch*61,-1,1);
      const compression=load*(1-smooth(0,.012,serviceLift(state)));
      wheel.pivot.position.y=.326-compression;
      wheel.rubber.value.set(Math.cos(a),Math.sin(a),compression,sw)
    }
    heat=clamp(heat+dt*(Math.abs(state.speed)*(state.brake||0)*.012-heat*.45),0,1);
    carbon.emissiveIntensity=Math.max(0,heat-.33)**2*.78;
    poseLinks()
  }
}
