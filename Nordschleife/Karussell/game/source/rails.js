// Survey coordinates are already in the game's (east, elevation, south) frame.
// A single steel draw per sector includes the three runs, posts and bolt heads.
function makeKarussellRails(scene){
  const T=THREE, up=new T.Vector3(0,1,0), TAU=2*Math.PI;
  const root=new T.Group(), sectors=[];
  root.name='Karussell / measured safety barriers';
  scene.add(root);

  // Distances follow the horizontal survey, as in the Blender construction.
  // Sample the entire run before partitioning to give both ends of any seam
  // identical positions, derivatives and rolled-steel UVs at all detail levels.
  function stations(path,pitch,subdivisions,side){
    const length=path.length/3, s=new Float64Array(length);
    for(let i=1;i<length;i++){
      const j=3*i;
      s[i]=s[i-1]+Math.hypot(path[j]-path[j-3],path[j+2]-path[j-1]);
    }
    const total=s[length-1], count=Math.max(1,Math.round(total/pitch))*subdivisions;
    const rows=[];
    for(let i=0,j=1;i<=count;i++){
      const at=i*total/count;
      while(j<length-1&&s[j]<at)j++;
      const a=new T.Vector3().fromArray(path,(j-1)*3);
      const b=new T.Vector3().fromArray(path,j*3);
      rows.push({p:a.lerp(b,(at-s[j-1])/(s[j]-s[j-1])),s:at});
    }
    for(let i=0;i<=count;i++){
      const t=rows[Math.min(i+1,count)].p.clone().sub(rows[Math.max(0,i-1)].p);
      const len=Math.hypot(t.x,t.z);
      rows[i].slope=t.y/len;
      t.set(t.x/len,0,t.z/len);
      rows[i].t=t;
      rows[i].n=new T.Vector3(-t.z*side,0,t.x*side);
    }
    return rows;
  }
  function point(row,offset,height,along=0){
    return row.p.clone().addScaledVector(row.n,offset).addScaledVector(up,height).addScaledVector(row.t,along);
  }

  // Four 4 m panels across, one texture lane for each of the three courses.
  // R: dulled zinc, G: dirt/oxide, B: surface roughness, A: paint abrasion.
  // Packing keeps all of this in the material's existing texture lookup.
  function zincMap(){
    const W=2048,H=96,r=rng(421790),data=new Uint8Array(W*H*3*4);
    const byte=v=>Math.round(255*Math.min(1,Math.max(0,v)));
    for(let course=0;course<3;course++){
      const runoff=new Float32Array(W), scuffs=new Float32Array(W*H);
      for(let j=0;j<150;j++){
        const x=(r()*W)|0,w=1+Math.floor(14*r()),a=.1+.65*r();
        for(let i=-w;i<=w;i++)runoff[(x+i+W)%W]+=a*(1-Math.abs(i)/w);
      }
      for(let j=0;j<94;j++){
        const x=(r()*W)|0,y=12+r()*(H-24),length=5+Math.floor(123*r());
        const strength=(r()-.66)*1.62, slope=r()*.11-.055;
        for(let i=0;i<length;i++){
          const row=Math.round(y+i*slope+Math.sin(i*.09)*.47);
          const a=strength*Math.min(1,i/6,(length-i)/13);
          scuffs[row*W+(i+x)%W]+=a;
        }
      }
      for(let y=0;y<H;y++){
        const stripe=(r()-.5)*.067, h=y/(H-1);
        // Sheltered corners, water at the bottom return, and the recessed
        // mounting trough are darker than the open faces.
        const trough=Math.exp(-((h-.50)**2)/.006);
        const edge=Math.exp(-h*19)+.56*Math.exp((h-1)*26);
        const flute=Math.exp(-((h-.255)**2)/.003)+Math.exp(-((h-.754)**2)/.003);
        for(let x=0;x<W;x++){
          const j=x*4+(y+course*H)*W*4, u=x%512;
          const dent=scuffs[y*W+x], vario=Math.sin(.056*x+.45*course)+.6*Math.sin(.13*x-.06*y);
          // Pressed overlaps, washers and short downward rain streaks. The same
          // pattern reads at distance after the small bolt meshes are culled.
          const end=Math.min(u,512-u), a=Math.min(end,Math.abs(u-256));
          const washer=Math.max(0,1-Math.hypot(a*.0078125,(h-.51)*.314)/.064);
          const lap= Math.max(0,1-Math.abs(end-6)/2.55);
          const drip=Math.min(.58,.21*runoff[x]*(1-h)+.33*edge+.06*course+washer*.17);
          let lum=.855+stripe+.053*vario+.124*(r()-.5)+.075*flute-.34*trough-.21*edge;
          lum+=dent*.36-.34*washer-.37*lap-.24*drip;
          if(end===7)lum+=.17;
          data[j]=byte(lum);
          data[j+1]=byte(.79*drip+.24*washer+Math.max(0,-dent)*.45);
          data[j+2]=byte(.386+.119*trough+.34*drip+.053*course+.055*(r()-.5)-dent*.14);
          data[j+3]=byte(.64*r()+.26*runoff[x]+.39*edge+.11*vario+Math.max(0,-dent)*.67);
        }
      }
    }
    const tex=new T.DataTexture(data,W,3*H,T.RGBAFormat);
    tex.name='Karussell / zinc and abrasion';
    tex.wrapS=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;
    tex.generateMipmaps=true;tex.anisotropy=4;tex.needsUpdate=true;
    return tex;
  }
  const zinc=new T.MeshStandardMaterial({map:zincMap(),bumpMap:maps.zinc,bumpScale:.00097,vertexColors:true,metalness:.68,roughness:.51,side:T.DoubleSide});
  zinc.name='Karussell / hot-dip zinc';
  zinc.customProgramCacheKey=()=>'Karussell zinc 2';
  zinc.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace('#include <bumpmap_pars_fragment>',
      T.ShaderChunk.bumpmap_pars_fragment.replaceAll(').x',').a'));
    // Vertex colour stores illumination, off-white overpaint and amber ends.
    shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
      vec4 krMetal=texture2D(map,vMapUv);
      vec3 krWear=texture2D(bumpMap,vMapUv).rgb;
      krMetal.r*=mix(.13,1.4,smoothstep(.04,.87,krWear.r));
      krMetal.g=clamp(krMetal.g+.68*krWear.g,0.,1.);
      krMetal.b+=.29*krWear.b-.109;
      float krWhite=smoothstep(.34,.396,vColor.g)*(.78+.14*smoothstep(.79,.89,vColor.g));
      float krAmber=smoothstep(.453,.496,vColor.b)*.96;
      float krCoat=(krWhite+krAmber)*(1.-.77*smoothstep(.66,.91,krMetal.a));
      vec3 krPaint=mix(vec3(.765,.765,.684),vec3(.96,.397,.016),krAmber);
      vec3 krZinc=mix(vec3(.91,.966,1.)*vColor.r,krPaint,krCoat);
      diffuseColor.rgb=krZinc*krMetal.r*mix(vec3(1.),vec3(.69,.554,.34),krMetal.g);
    `).replace('#include <color_fragment>','')
      .replace('#include <metalnessmap_fragment>',`
        float metalnessFactor=metalness*(1.-krCoat*.96)*(1.-krMetal.g*.56);
      `).replace('#include <roughnessmap_fragment>',`
        float roughnessFactor=clamp(krMetal.b+.185*krCoat,.3,.86);
      `);
  };
  const dark=new T.MeshStandardMaterial({color:0x596464,metalness:.54,roughness:.57,side:T.DoubleSide});
  dark.name='Karussell / fence supports';

  // Paint locations are estimates from the 2020 aerial views. All distances
  // follow the rail itself, independently of track station. The 16 m white
  // section on the outer rail begins at the end of the concrete banking.
  function overpaint(name,s){
    if(name!=='Outside')return 0;
    if(s>=368&&s<384)return .92;
    if(s>=196&&s<204||s>=232&&s<236||s>=260&&s<264||s>=292&&s<300||s>=324&&s<328)return .73;
    return 0;
  }
  // Millimetre relief only behind the surveyed face, never into the car lane.
  function pressing(name,s,course){
    if(name!=='Outside')return 0;
    const x=s-[223.36,301.73,357.23][course];
    return .009*Math.exp(-x*x/.27)+.005*Math.exp(-((x+23.46)**2)/.58);
  }

  // Zinc sheets and fence supports have real thickness at their returns.
  // Detail levels share buffers and differ only in their index lists.
  function batch(){
    const vertices=[],normals=[],uv=[],colors=[],near=[],middle=[],far=[];
    function vertex(p,n,c=.5,u=.37,v=.56,white=0,amber=0){
      const id=vertices.length/3;
      vertices.push(p.x,p.y,p.z);normals.push(n.x,n.y,n.z);
      uv.push(u,v);colors.push(Math.round(255*c),Math.round(255*white),Math.round(255*amber));
      return id;
    }
    function face(out,a,b,c,d,flip=false){
      if(flip)out.push(a,d,c,a,c,b);
      else out.push(a,b,c,a,c,d);
    }
    function common(a,b,c,d){
      face(near,a,b,c,d);face(middle,a,b,c,d);face(far,a,b,c,d);
    }
    function box(center,t,n,w,d,h,shade,level=2,white=0,amber=0){
      const a=t.clone().multiplyScalar(w*.5), b=n.clone().multiplyScalar(d*.5), c=up.clone().multiplyScalar(h*.5);
      for(const [u,v,e] of [[a,b,c],[b,c,a],[c,a,b]]){
        const cross=u.clone().cross(v);
        for(const dir of [-1,1]){
          const norm=e.clone().normalize().multiplyScalar(dir);
          const o=center.clone().addScaledVector(e,dir), first=vertices.length/3;
          for(const [du,dv] of [[-1,-1],[1,-1],[1,1],[-1,1]])
            vertex(o.clone().addScaledVector(u,du).addScaledVector(v,dv),norm,shade,.37,.56,white,amber);
          const flip=cross.dot(norm)<0;
          for(let j=0;j<=level;j++)face([near,middle,far][j],first,first+1,first+2,first+3,flip);
        }
      }
    }
    function bolt(row,offset,height,along,sign,scale=1){
      const p=point(row,offset,height,along),head=vertex(p.clone().addScaledVector(row.n,-.018*scale),row.n.clone().negate(),.64);
      // Separate dark washer and bright six-sided head. Distances from the
      // beam never exceed the original 19 mm fastener allowance.
      for(let j=0;j<6;j++){
        const phase=TAU*j/6;
        const radial=row.t.clone().multiplyScalar(Math.cos(phase)).addScaledVector(up,Math.sin(phase));
        vertex(p.clone().addScaledVector(radial,.026*scale),radial.clone().addScaledVector(row.n,-.35).normalize(),.15);
        vertex(p.clone().addScaledVector(radial,.015*scale).addScaledVector(row.n,-.013*scale),radial.addScaledVector(row.n,-.9).normalize(),.48);
      }
      for(let j=0;j<6;j++){
        const a=head+1+2*j,b=head+1+2*((j+1)%6);
        face(near,a,b,b+1,a+1,sign>0);
        if(sign>0)near.push(head,b+1,a+1);
        else near.push(head,a+1,b+1);
      }
    }
    function tube(p,q,r,sides=6){
      const axis=q.clone().sub(p).normalize();
      const u=new T.Vector3().crossVectors(Math.abs(axis.y)>.95?new T.Vector3(1,0,0):up,axis).normalize();
      const v=axis.clone().cross(u), start=vertices.length/3;
      for(let i=0;i<sides;i++){
        const a=TAU*i/sides, n=u.clone().multiplyScalar(Math.cos(a)).addScaledVector(v,Math.sin(a));
        vertex(p.clone().addScaledVector(n,r),n);
        vertex(q.clone().addScaledVector(n,r),n);
      }
      for(let i=0;i<sides;i++){
        const a=start+2*i,b=start+2*((i+1)%sides);
        common(a,b,b+1,a+1);
      }
    }
    function finish(name,material,lod=true){
      const g=new T.BufferGeometry();
      g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
      g.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
      if(material.vertexColors){
        g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
        g.setAttribute('color',new T.Uint8BufferAttribute(colors,3,true));
      }
      const indices=(lod?[near,middle,far]:[near]).map(a=>new T.Uint16BufferAttribute(a,1));
      g.setIndex(indices[0]);
      g.computeBoundingBox();g.computeBoundingSphere();
      const mesh=new T.Mesh(g,material);
      mesh.name=name;mesh.receiveShadow=true;mesh.castShadow=true;
      mesh.matrixAutoUpdate=false;
      root.add(mesh);
      if(lod)sectors.push({g,indices,box:g.boundingBox});
      return mesh;
    }
    return {vertex,box,bolt,tube,face,finish,near,middle,far};
  }

  useTrackLight(zinc,'steel');useTrackLight(dark,'steel');
  // Offset from the measured cap and elevation below it in metres. These are
  // the same two flutes and return folds as source/hardware.py.
  const profile=[
    [.052,-.314],[.033,-.314],[.020,-.301],[-.029,-.250],[-.033,-.237],
    [-.033,-.215],[-.028,-.206],[.036,-.170],[.042,-.163],[.042,-.145],
    [.036,-.138],[-.028,-.097],[-.033,-.088],[-.033,-.063],[-.029,-.054],
    [.029,-.008],[.040,0],[.061,0],[.061,-.005]
  ];
  const N=profile.length;
  const profileNormals=profile.map((a,j)=>{
    let out=0,vertical=0;
    for(const k of [j-1,j])if(k>=0&&k<N-1){
      const du=profile[k+1][0]-profile[k][0],dy=profile[k+1][1]-profile[k][1];
      const length=Math.hypot(du,dy);
      out-=dy/length;vertical+=du/length;
    }
    return [out,vertical];
  });
  function run(name,path,side){
    const rows=stations(path,2,4,side);
    // 48 m sectors. Every detail level retains the same transverse sections
    // at each boundary, including the back of all three courses.
    for(let start=0;start<rows.length-1;start+=96){
      const end=Math.min(start+96,rows.length-1);
      const buf=batch();
      for(let i=start;i<=end;i++){
        const row=rows[i];
        for(let course=0;course<3;course++){
          const white=overpaint(name,row.s);
          const amber=name==='Entry'&&rows[rows.length-1].s-row.s<=4.01?.96:0;
          const bend=pressing(name,row.s,course);
          const bay=.94+.075*Math.sin(Math.floor(i/8)*35.77+course*1.8);
          const grime=name==='Outside'&&((row.s>239&&row.s<251)||(row.s>304&&row.s<317))
            ?1-.23*(.52+.48*Math.sin(row.s*3.25+course*2.7)):1;
          for(let j=0;j<N;j++){
            const [u,y]=profile[j], [n,h]=profileNormals[j];
            const normal=row.n.clone().multiplyScalar(n).addScaledVector(up,h).addScaledVector(row.t,-row.slope*h).normalize();
            const color=(.423-course*.018)*bay*grime*(j===8||j===9?.78:j<3?.83:1);
            const pushed=bend*Math.sin(Math.PI*(-y/.314));
            buf.vertex(point(row,u+pushed,y-.339*course),normal,color,i/32,(course+.014+.972*(1+y/.314))/3,white,amber);
          }
        }
      }
      for(const [index,stride] of [[buf.near,1],[buf.middle,2],[buf.far,4]]){
        // The short turn at the opening departs by 10 cm from a 2 m chord.
        // Keep its first 12 m at survey-detail spacing even in the far pass.
        for(let i=start;i<end;){
          const step=name==='Exit'&&i<24?1:stride;
          const delta=step*3*N;
          for(let k=0;k<3;k++){
            const a=((i-start)*3+k)*N;
            for(let j=a;j<a+N-1;j++)buf.face(index,j,j+1,j+1+delta,j+delta,side<0);
          }
          i+=step;
        }
      }
      for(let i=start;i<=end;i+=4){
        if(i===end&&end<rows.length-1)continue;
        const row=rows[i], at=(u,y)=>point(row,u,y);
        buf.box(at(.162,-.652),row.t,row.n,.016,.153,1.29,.31);
        for(const u of [.091,.233])buf.box(at(u,-.652),row.t,row.n,.105,.008,1.29,.365);
        for(let level=0;level<3;level++){
          const y=-.339*level;
          buf.box(at(.065,y-.154),row.t,row.n,.18,.044,.14,.23,1);
          const deflection=pressing(name,row.s,level);
          buf.bolt(row,.042+deflection,y-.154,0,side);
          if(i%8===0)for(const x of [-.037,.037])for(const z of [-.078,-.228])
            buf.bolt(row,-.032+.73*deflection,y+z,x,side,.78);
        }
        if((name==='Entry'&&i===rows.length-1)||(name==='Exit'&&i===0)){
          buf.box(at(.025,-.5),row.t,row.n,.065,.12,.995,.38,2,0,name==='Entry'?.94:0);
        }
      }
      buf.finish('Karussell / '+name+' / '+Math.round(rows[start].s)+' m',zinc);
    }
  }

  // Two bays beside the service path have dense upright returns. Gate framing,
  // hinge proportions and the electrical enclosure are visual approximations.
  function gateFittings(rows){
    const buf=batch();
    for(const i of [61,87]){
      const a=rows[i],b=rows[i+1];
      const A=point(a,-.065,.10),B=point(b,-.065,.10);
      const C=point(a,-.065,2.33),D=point(b,-.065,2.33);
      buf.tube(A,B,.032);buf.tube(A,C,.034);buf.tube(B,D,.034);buf.tube(C,D,.032);
      buf.tube(A,D,.025);buf.tube(A.clone().addScaledVector(up,1),B.clone().addScaledVector(up,1),.021);
      for(const y of [.28,1.89]){
        buf.box(point(a,-.046,y),a.t,a.n,.187,.099,.079,.32);
        buf.tube(point(a,-.08,y-.074),point(a,-.08,y+.074),.038,8);
      }
      buf.box(point(b,-.081,1.1,-.054),b.t,b.n,.19,.072,.12,.21);
      buf.box(point(b,-.102,1.19,-.145),b.t,b.n,.049,.05,.245,.35);
    }
    const base=rows[63], cabinet=(x,y,z,w,h,d,c)=>{
      buf.box(point(base,x,y,z),base.t,base.n,w,d,h,c);
    };
    cabinet(-.65,.035,0,.83,.29,.67,.39);
    cabinet(-.65,.613,0,.71,.89,.433,.57);
    cabinet(-.65,1.08,0,.765,.058,.505,.63);
    cabinet(-.88,.619,0,.646,.807,.039,.54);
    cabinet(-.913,.639,.244,.026,.132,.022,.16);
    for(let i=0;i<5;i++)cabinet(-.906,.369+.031*i,-.12,.25,.013,.017,.19);
    for(const z of [-.16,.16])buf.tube(point(base,-.54,-.09,z),point(base,-.54,.23,z),.018);
    buf.finish('Karussell / gated access and equipment',zinc,false);
  }

  function catchFence(){
    const rows=stations(K.wire,2.45,1,1);
    gateFittings(rows);
    const feet=rows.map(r=>point(r,0,-.13)), tops=rows.map(r=>point(r,0,2.42));
    const arms=rows.map(r=>point(r,.49,2.87)), bottom=rows.map(r=>point(r,0,.13));
    // A soft alpha coverage map avoids the distant solid black wall produced
    // by binary alpha testing. Only the physical supports write shadow depth.
    const size=256, texels=new Uint8Array(size*size*4);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const a=Math.abs(((x+y+32)%64)-32);
      const b=Math.abs(((x-y+288)%64)-32);
      const offset=4*(y*size+x);
      texels[offset]=texels[offset+1]=texels[offset+2]=255;
      texels[offset+3]=Math.round(255*Math.max(0,Math.min(1,1.9-Math.min(a,b))));
    }
    const map=new T.DataTexture(texels,size,size,T.RGBAFormat);
    map.name='Karussell / chain-link coverage';
    map.wrapS=map.wrapT=T.RepeatWrapping;map.generateMipmaps=true;
    map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;map.anisotropy=4;map.needsUpdate=true;
    const net=new T.MeshLambertMaterial({map,color:0x464d4c,transparent:true,side:T.DoubleSide,depthWrite:false,opacity:.91});
    net.name='Karussell / infield mesh';net.forceSinglePass=true;
    for(let k=0;k<rows.length-1;k+=24){
      const end=Math.min(k+24,rows.length-1);
      const buf=batch(),p=[],uv=[],indices=[];
      for(let i=k;i<=end;i++){
        const a=feet[i],b=tops[i],c=arms[i];
        p.push(a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y,c.z);
        for(const h of [-.13,2.42,3.08])uv.push(rows[i].s*2.5,h*2.5);
        if(i<end){
          const j=(i-k)*3;
          buf.face(indices,j,j+1,j+4,j+3);
          buf.face(indices,j+1,j+2,j+5,j+4);
          buf.tube(bottom[i],bottom[i+1],.014);
          buf.tube(b,tops[i+1],.024);
          buf.tube(point(rows[i],0,1.17),point(rows[i+1],0,1.17),.009,4);
          buf.tube(c,arms[i+1],.014);
          if(i%5===0)buf.tube(a,tops[i+1],.028);
        }
        if(i<end||end===rows.length-1){
          buf.tube(a,b,.042,8);buf.tube(b,c,.038,8);
          const low=point(rows[i],0,.036),high=point(rows[i],0,.223);
          buf.tube(low,high,.064,8);
          buf.tube(b.clone().addScaledVector(up,-.086),b,.052,8);
        }
      }
      buf.finish('Karussell / infield fence / stays '+k,dark,false);
      const g=new T.BufferGeometry();
      g.setAttribute('position',new T.Float32BufferAttribute(p,3));
      g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
      g.setIndex(indices);g.computeVertexNormals();g.computeBoundingSphere();
      const mesh=new T.Mesh(g,net);
      mesh.name='Karussell / diamond weave '+k;
      mesh.matrixAutoUpdate=false;mesh.receiveShadow=true;
      root.add(mesh);
    }
  }

  run('Outside',K.outer,1);
  run('Entry',K.entry,-1);
  run('Exit',K.exit,-1);
  catchFence();

  return {root,update(cam,quality){
    const close=quality===2?57:quality===1?38:23;
    for(let i=0;i<sectors.length;i++){
      const r=sectors[i],d=r.box.distanceToPoint(cam.position);
      const slot=d<close?0:d<close*2.4?1:2;
      if(r.g.index!==r.indices[slot])r.g.setIndex(r.indices[slot]);
    }
  }};
}
