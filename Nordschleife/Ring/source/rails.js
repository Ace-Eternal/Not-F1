// Armco paths, road bridges, timing station and building geometry. The shared
// survey tables are ENU, the two capsule paths in K are already (E, up, -N).
function makeKarussellRails(scene) {
  const T=THREE, up=new T.Vector3(0,1,0), root=new T.Group();
  const data=K.structFloat||[], records=K.structIndex||[];
  const steel=new Map(), solids=new Map(), fences=new Map(), labels=[];
  const vec=(x,y,z)=>new T.Vector3(x,y,z);
  const survey=j=>vec(data[j],data[j+2],-data[j+1]);
  const index=(p,step=112)=>Math.floor(p.x/step)+Math.floor(p.z/step)*32768;
  const lit=m=>{if(typeof useTrackLight==='function')useTrackLight(m,'steel');return m};
  root.name='Nordschleife / barriers and architecture';
  scene.add(root);
  const material=(roughness,metalness)=>lit(new T.MeshStandardMaterial({
    vertexColors:true,side:T.DoubleSide,roughness,metalness,flatShading:true
  }));
  const structure=material(.79,.12), detail=material(.52,.51);
  const tarmac=material(.896,.015);
  tarmac.polygonOffset=true;tarmac.polygonOffsetFactor=-1;tarmac.polygonOffsetUnits=-2;

  // The concrete rain tracks use the panel's own longitudinal coordinates.
  // Fine aggregate and runoff stay in the same phase through sector changes.
  function rainMarks(){
    const W=768,H=128,d=new Uint8Array(W*H*4),r=rng(74129),drips=new Float32Array(W);
    for(let j=0;j<176;j++){
      const p=Math.floor(W*r()),w=1+Math.floor(16*r()**3),v=.08+.7*r();
      for(let x=-w;x<=w;x++)drips[(p+x+W)%W]+=v*(1-Math.abs(x)/w);
    }
    const byte=v=>Math.round(255*Math.min(1,Math.max(0,v)));
    for(let y=0;y<H;y++){
      const h=y/H;
      for(let x=0;x<W;x++){
        const i=(y*W+x)*4;
        let shade=.49+.11*Math.sin(x*.056+h*2.3)+.08*Math.sin(.23*x-.05*y)+.14*(r()-.5);
        d[i]=byte(.5+(r()-.5)*.95);
        d[i+1]=byte(shade);
        d[i+2]=byte(drips[x]*Math.pow(h,.875)*(.7+.3*r()));
        d[i+3]=byte(Math.pow(1-h,3.6)*(.61+shade*.39)+Math.pow(h,16)*.31);
      }
    }
    const map=new T.DataTexture(d,W,H,T.RGBAFormat);
    map.wrapS=T.RepeatWrapping;map.magFilter=T.LinearFilter;
    map.minFilter=T.LinearMipmapLinearFilter;map.generateMipmaps=true;map.anisotropy=8;map.needsUpdate=true;
    return map;
  }
  const marks=rainMarks();
  const concrete=new T.MeshStandardMaterial({vertexColors:true,map:marks,roughness:.845,side:T.DoubleSide,flatShading:true});
  concrete.name='T13 / cast concrete';
  concrete.customProgramCacheKey=()=>'Ring separator concrete 1';
  concrete.onBeforeCompile=s=>{
    s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
      vec4 rgWall=texture2D(map,vMapUv);
      vec4 rgAggregate=texture2D(map,vec2(vMapUv.x*2.35,fract(vMapUv.y*1.85)));
      float rgDamp=clamp(rgWall.b*.72+rgWall.a*.85,0.,1.);
      diffuseColor.rgb*=.6+rgWall.g*.68+.25*(rgAggregate.r-.5);
      diffuseColor.rgb*=mix(vec3(1.),vec3(.41,.39,.33),rgDamp);
    `);
  };
  lit(concrete);
  for(const mat of [structure,tarmac]){
    const old=mat.onBeforeCompile,key=mat.customProgramCacheKey();
    mat.customProgramCacheKey=()=>key+' / Ring stipple';
    mat.onBeforeCompile=function(s,...args){
      old.call(this,s,...args);s.uniforms.rgStone={value:marks};
      s.fragmentShader='uniform sampler2D rgStone;\n'+s.fragmentShader.replace('#include <color_fragment>',`
        #include <color_fragment>
        vec3 rgStoneP=cameraPosition-vViewPosition*mat3(viewMatrix);
        vec2 rgPatch=vec2(rgStoneP.x*.116+rgStoneP.z*.08,rgStoneP.y*.55+rgStoneP.z*.163);
        vec4 rgDust=texture2D(rgStone,vec2(rgPatch.x,.17+.68*abs(fract(.5*rgPatch.y)*2.-1.)));
        diffuseColor.rgb*=.796+rgDust.g*.346+.089*(rgDust.r-.5)-rgDust.b*.082;
      `);
    };
  }

  function defineGeometry(g,p,tri,uv,normal,col){
    g.setAttribute('position',new T.Float32BufferAttribute(p,3));
    g.setIndex(tri);
    if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    if(col)g.setAttribute('color',new T.Uint8BufferAttribute(col,3,true));
    if(normal)g.setAttribute('normal',new T.Float32BufferAttribute(normal,3));
    else g.computeVertexNormals();
    g.computeBoundingBox();g.computeBoundingSphere();
    return g;
  }
  function add(group,g,mat,name,shadow=true){
    const mesh=new T.Mesh(g,mat);
    mesh.name=name;mesh.castShadow=shadow;mesh.receiveShadow=true;
    mesh.matrixAutoUpdate=false;group.add(mesh);
    return mesh;
  }
  // Soft-coverage alpha rather than a solid distant wall. Shadows belong to
  // the physical standards, the mesh itself has a 10 cm repeat.
  function weave(){
    const n=256,a=new Uint8Array(n*n*4);
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){
      const d=Math.min(Math.abs((x+y+32)%64-32),Math.abs((x-y+288)%64-32));
      const i=(y*n+x)*4;
      a[i]=a[i+1]=a[i+2]=255;a[i+3]=Math.round(255*Math.min(1,Math.max(0,1.84-d)));
    }
    const map=new T.DataTexture(a,n,n,T.RGBAFormat);
    map.wrapS=map.wrapT=T.RepeatWrapping;map.generateMipmaps=true;
    map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;
    map.anisotropy=4;map.needsUpdate=true;
    const net=new T.MeshLambertMaterial({map,color:0x464d4c,transparent:true,
      side:T.DoubleSide,depthWrite:false,opacity:.89});
    net.forceSinglePass=true;net.name='Rhombic safety net';
    return net;
  }
  const net=weave();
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
    tex.name='Nordschleife / zinc and abrasion';
    tex.wrapS=T.RepeatWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;
    tex.generateMipmaps=true;tex.anisotropy=4;tex.needsUpdate=true;
    return tex;
  }
  const zinc=new T.MeshStandardMaterial({map:zincMap(),bumpMap:maps.zinc,bumpScale:.00097,vertexColors:true,metalness:.68,roughness:.51,side:T.DoubleSide});
  zinc.name='Nordschleife / hot-dip zinc';
  zinc.customProgramCacheKey=()=>'Nordschleife zinc 3';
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
  lit(zinc);
  // Offset from the measured cap and elevation below it in metres. These are
  // the same two flutes and return folds as furniture.py.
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

  const colorCache=new Map();
  function rgb(code){
    let c=colorCache.get(code);
    if(!c){
      const t=new T.Color(code&0xffffff);
      c=[Math.round(255*t.r),Math.round(255*t.g),Math.round(255*t.b)];
      colorCache.set(code,c);
    }
    return c;
  }
  const cubeFaces=[[0,2,3,1],[4,5,7,6],[0,1,5,4],[1,3,7,5],[3,2,6,7],[2,0,4,6]];
  function quad(index,a,b,c,d,reverse=false){
    if(reverse)index.push(a,d,c,a,c,b);else index.push(a,b,c,a,c,d);
  }
  function batch(){return {p:[],tri:[],col:[],uv:[]}}
  function solid(c,code){
    const mode=code>>>24&3,key=index(c,148)+mode*16777216;
    if(!solids.has(key))solids.set(key,{...batch(),mat:mode===1?detail:mode===2?tarmac:mode===3?concrete:structure});
    return solids.get(key);
  }
  function cuboid(out,c,u,v,w,code){
    const offset=out.p.length/3,col=rgb(code),negative=u.clone().cross(v).dot(w)<0;
    for(const z of [-.5,.5])for(const y of [-.5,.5])for(const x of [-.5,.5]){
      out.p.push(c.x+u.x*x+v.x*y+w.x*z,c.y+u.y*x+v.y*y+w.y*z,c.z+u.z*x+v.z*y+w.z*z);
      out.col.push(...col);
      if(out.mat===concrete)out.uv.push((out.chain+x*out.pitch)/7.5,
        Math.min(.994,Math.max(.006,(out.above+z*w.y)/1.18)));
    }
    for(const [a,b,c,d] of cubeFaces)quad(out.tri,offset+a,offset+b,offset+c,offset+d,negative);
  }
  function bar(out,a,b,r,code){
    const w=b.clone().sub(a),u=vec(0,0,0).crossVectors(w,Math.abs(w.y)>.98*w.length()?vec(1,0,0):up).setLength(r);
    const v=w.clone().cross(u).setLength(r);
    cuboid(out,a.clone().lerp(b,.5),u,v,w,code);
  }
  function surface(out,j,size,code){
    const cols=data[j],rows=(size-1)/(cols*3),base=out.p.length/3,col=rgb(code);
    for(let row=0;row<rows;row++)for(let x=0;x<cols;x++){
      const k=row*cols+x,p=survey(j+1+3*k);
      out.p.push(p.x,p.y,p.z);
      const variation=.985+.024*Math.sin(row*1.33+x*5.31);
      out.col.push(Math.round(col[0]*variation),Math.round(col[1]*variation),Math.round(col[2]*variation));
      if(x&&row)quad(out.tri,base+k-cols-1,base+k-cols,base+k,base+k-1);
    }
  }
  // A reusable pair of posts. Joint bolts and the backing washer are true
  // geometry here; their texture silhouettes remain in the far representation.
  function support(join){
    const out=batch();
    const box=(x,y,z,w,h,d,c)=>cuboid(out,vec(x,y,z),vec(w,0,0),vec(0,h,0),vec(0,0,d),c);
    box(0,-.696,.162,.016,1.382,.153,0x7a8183);
    for(const z of [.091,.233])box(0,-.696,z,.105,1.382,.008,0x909599);
    function bolt(x,y,z,k){
      const start=out.p.length/3;
      for(const [radius,depth,tint] of [[.026,0,0x5d6160],[.015,-.013,0xb2b6b5]]){
        for(let j=0;j<6;j++){
          const a=j*Math.PI/3;
          out.p.push(x+Math.cos(a)*radius*k,y+Math.sin(a)*radius*k,z+depth*k);
          out.col.push(...rgb(tint));
        }
      }
      for(let j=0;j<6;j++)quad(out.tri,start+j,start+(j+1)%6,start+(j+1)%6+6,start+j+6,true);
      for(let j=1;j<5;j++)out.tri.push(start+6,start+j+7,start+j+6);
    }
    for(let k=0;k<3;k++){
      const y=-k*.339;
      box(0,y-.154,.065,.18,.14,.044,0x65696b);
      bolt(0,y-.154,.041,1);
      if(join)for(const x of [-.037,.037])for(const dy of [-.078,-.228])bolt(x,y+dy,-.033,.78);
    }
    return defineGeometry(new T.BufferGeometry(),out.p,out.tri,null,null,out.col);
  }
  const supports=[support(false),support(true)];
  function path(points,side,flags,main=false){
    const last=points.length-1,rows=[];
    let arc=0;
    for(let i=0;i<=last;i++){
      const a=points[i],l=points[i?i-1:(main?last-1:0)],r=points[i===last?(main?1:last):i+1];
      if(i)arc+=Math.hypot(a.x-l.x,a.z-l.z);
      const t=r.clone().sub(l),length=Math.max(.0001,Math.hypot(t.x,t.z)),slope=t.y/length;
      t.set(t.x/length,0,t.z/length);
      const mask=main?flags[i]:(arc<3.92?flags:flags&~4);
      rows.push({p:a,s:arc,t,slope,n:vec(-t.z*side,0,t.x*side),side,flags:mask});
    }
    // Partition only after deriving endpoint tangents and texture coordinates.
    // Preserve every discontinuity and group nearby short returns together.
    const mode=i=>rows[i].flags&1?(rows[i].flags&32?2:1):0;
    for(let start=0;start<last;){
      const type=mode(start);
      if(!type){start++;continue}
      let end=start+1;
      while(end<last&&mode(end)===type&&rows[end].s-rows[start].s<89)end++;
      const center=rows[(start+end)>>1].p;
      if(type===2)wall(rows,start,end);
      else{
        const key=index(center,105);
        if(!steel.has(key))steel.set(key,{parts:[],bound:new T.Box3(),near:null});
        const group=steel.get(key);
        group.parts.push({rows,start,end});
        for(let i=start;i<=end;i++)group.bound.expandByPoint(rows[i].p);
      }
      start=end;
    }
  }
  function wall(rows,start,end){
    // The pit wall has parallel concrete caps and dark horizontal stand-offs.
    for(let i=start;i<end;i++){
      const a=rows[i],b=rows[i+1],v=b.p.clone().sub(a.p).multiplyScalar(1.008);
      const c=a.p.clone().lerp(b.p,.5).addScaledVector(a.n,.116);
      const out=solid(c,3<<24);
      out.chain=(a.s+b.s)*.5;out.pitch=b.s-a.s;out.above=.574;
      cuboid(out,c.clone().addScaledVector(up,-.573),v,a.n.clone().multiplyScalar(.33),vec(0,1.22,0),i%11?0x99978e:0x868680);
      out.above=1.128;
      cuboid(out,c,v,a.n.clone().multiplyScalar(.392),vec(0,.113,0),0xb4b5ae);
      out.above=.238;
      cuboid(out,c.clone().addScaledVector(up,-.897).addScaledVector(a.n,-.163),v,a.n.clone().multiplyScalar(.018),vec(0,.268,0),0x605f57);
      out.above=.605;
      if(i%3===0)cuboid(out,c.clone().addScaledVector(up,-.51).addScaledVector(a.n,-.168),
        a.t.clone().multiplyScalar(.028),a.n.clone().multiplyScalar(.017),vec(0,.974,0),0x595a54);
    }
  }
  // Full sections at BOTH ends of every sector prevent pinholes between
  // different LODs. Interior distant sections retain only the two flutes.
  const fullProfile=profile.map((_,i)=>i), liteProfile=[0,4,5,8,10,12,14,16,18];
  function railGeometry(parts,close){
    let vertexCount=0,indexCount=0;
    const selected=[];
    for(const {rows,start,end} of parts){
      let lastS=-Infinity,previous=0;
      const run=[];
      for(let i=start;i<=end;i++){
        const boundary=i===start||i===end;
        if(!close&&!boundary&&rows[i].s-lastS<2.94&&rows[i].flags===rows[i+1].flags)continue;
        const levels=(close||boundary)?fullProfile:liteProfile;
        run.push(rows[i],levels);
        vertexCount+=3*levels.length;
        if(previous)indexCount+=9*(previous+levels.length-2);
        previous=levels.length;
        lastS=rows[i].s;
      }
      selected.push(run);
    }
    const p=new Float32Array(vertexCount*3),normal=new Float32Array(vertexCount*3);
    const uv=new Float32Array(vertexCount*2),color=new Uint8Array(vertexCount*3);
    const tri=vertexCount>65534?new Uint32Array(indexCount):new Uint16Array(indexCount);
    let vertex=0,face=0;
    function triangle(a,b,c,reverse){
      tri[face++]=a;
      tri[face++]=reverse?c:b;
      tri[face++]=reverse?b:c;
    }
    for(const run of selected){
      let previous=null,last=0;
      for(let k=0;k<run.length;k+=2){
        const row=run[k],levels=run[k+1],offset=vertex;
        const white=(row.flags&8)?222:0,amber=(row.flags&4)?246:0;
        for(let course=0;course<3;course++){
          const fade=.94+.075*Math.sin(Math.floor(row.s/4)*35.77+course*1.8);
          const base=vertex;
          for(let j=0;j<levels.length;j++){
            const i=levels[j],d=profile[i][0],y=profile[i][1];
            const out=profileNormals[i][0],h=profileNormals[i][1];
            const nx=row.n.x*out-row.t.x*row.slope*h,nz=row.n.z*out-row.t.z*row.slope*h;
            const inv=1/Math.sqrt(nx*nx+h*h+nz*nz);
            const b=vertex*3;
            p[b]=row.p.x+row.n.x*d;p[b+1]=row.p.y+y-.339*course;p[b+2]=row.p.z+row.n.z*d;
            normal[b]=nx*inv;normal[b+1]=h*inv;normal[b+2]=nz*inv;
            uv[vertex*2]=row.s/16;uv[vertex*2+1]=(course+.014+.972*(1+y/.314))/3;
            const value=(.423-course*.018)*fade*(i===8||i===9?.78:i<3?.83:1);
            color[b]=Math.round(value*255);color[b+1]=white;color[b+2]=amber;
            vertex++;
          }
          if(previous){
            const prev=last+course*previous.length,reverse=row.side<0;
            let i=0,j=0;
            while(i<previous.length-1||j<levels.length-1){
              if(j===levels.length-1||i<previous.length-1&&previous[i+1]<=levels[j+1]){
                triangle(prev+i,prev+i+1,base+j,reverse);i++;
              }else{
                triangle(prev+i,base+j+1,base+j,reverse);j++;
              }
            }
          }
        }
        previous=levels;
        last=offset;
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(p,3));
    g.setAttribute('normal',new T.BufferAttribute(normal,3));
    g.setAttribute('uv',new T.BufferAttribute(uv,2));
    g.setAttribute('color',new T.BufferAttribute(color,3,true));
    g.setIndex(new T.BufferAttribute(tri,1));
    g.computeBoundingSphere();
    return g;
  }
  function closeSteel(cell){
    const g=new T.Group(),positions=[[],[]],m=new T.Matrix4();
    g.name='Pressed steel and fixings';root.add(g);
    add(g,railGeometry(cell.parts,true),zinc,'Rolled W profiles');
    for(const {rows,start,end} of cell.parts){
      let j=2*Math.ceil(rows[start].s/2),i=start;
      for(;j<rows[end].s-.0001;j+=2){
        while(i<end-1&&rows[i+1].s<j)i++;
        const a=rows[i],b=rows[i+1],f=(j-a.s)/Math.max(.00001,b.s-a.s);
        const p=a.p.clone().lerp(b.p,f),n=a.n.clone().lerp(b.n,f).normalize();
        const u=up.clone().cross(n);
        positions[(j%4)===0?1:0].push(m.makeBasis(u,up,n).setPosition(p).clone());
      }
    }
    for(let k=0;k<2;k++){
      const loc=positions[k];
      if(!loc.length)continue;
      const posts=new T.InstancedMesh(supports[k],detail,loc.length);
      for(let i=0;i<loc.length;i++)posts.setMatrixAt(i,loc[i]);
      posts.name='Galvanised standards';posts.castShadow=true;posts.receiveShadow=true;
      posts.computeBoundingSphere();g.add(posts);
    }
    cell.near=g;
  }
  function release(cell){
    cell.near.removeFromParent();
    for(const obj of cell.near.children){
      if(obj.isInstancedMesh)obj.dispose();
      else obj.geometry.dispose();
    }
    cell.near=null;
  }
  function fence(points,side){
    let length=0;
    const count=points.length,top=[],foot=[],arm=[],distance=[];
    for(let i=0;i<count;i++){
      if(i)length+=points[i].distanceTo(points[i-1]);
      distance.push(length);
      const t=points[Math.min(count-1,i+1)].clone().sub(points[Math.max(0,i-1)]);
      const n=vec(t.z*side,0,-t.x*side).setLength(.49);
      const p=points[i];
      foot.push(p.clone().addScaledVector(up,-.145));
      top.push(p.clone().addScaledVector(up,2.42));
      arm.push(p.clone().addScaledVector(up,2.87).add(n));
    }
    for(let start=0;start<count-1;start+=42){
      const end=Math.min(start+42,count-1),key=index(points[(start+end)>>1],111);
      if(!fences.has(key))fences.set(key,{skin:batch(),frame:batch()});
      const {skin,frame}=fences.get(key),base=skin.p.length/3;
      for(let i=start;i<=end;i++){
        const j=base+3*(i-start);
        for(const p of [foot[i],top[i],arm[i]])skin.p.push(p.x,p.y,p.z);
        for(const h of [-.145,2.42,3.08])skin.uv.push(distance[i]*2.5,h*2.5);
        if(i<end){
          quad(skin.tri,j,j+1,j+4,j+3);quad(skin.tri,j+1,j+2,j+5,j+4);
          bar(frame,top[i],top[i+1],.044,0x656d6a);
          bar(frame,arm[i],arm[i+1],.026,0x454e4c);
          if(i%5===0)bar(frame,foot[i],top[i+1],.049,0x555e5c);
        }
        if(i<end||i===count-1){
          bar(frame,foot[i],top[i],.079,0x676f6d);
          bar(frame,top[i],arm[i],.069,0x737977);
        }
      }
    }
  }
  function lettering(){
    if(!labels.length||typeof document==='undefined')return;
    const canvas=document.createElement('canvas');
    canvas.width=2048;canvas.height=2048;
    const ctx=canvas.getContext('2d'),slots=new Map();
    ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.font='700 90px "Arial Narrow", "Arial", sans-serif';ctx.fillStyle='#fff';
    let x=4,y=4;
    const groups=new Map();
    for(const [c,u,v,title,code] of labels){
      if(!slots.has(title)){
        const width=Math.min(1000,Math.ceil(ctx.measureText(title).width)+8);
        if(x+width+4>canvas.width){x=4;y+=112}
        if(y+100>canvas.height)throw new Error('Ring sign atlas is full');
        ctx.fillText(title,x+width*.5,y+55,width-6);
        slots.set(title,[x/canvas.width,1-(y+100)/canvas.height,(x+width)/canvas.width,1-y/canvas.height]);
        x+=width+8;
      }
      const [u0,v0,u1,v1]=slots.get(title),key=index(c,205);
      if(!groups.has(key))groups.set(key,batch());
      const out=groups.get(key),i=out.p.length/3;
      for(const [a,b] of [[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]]){
        const p=c.clone().addScaledVector(u,a).addScaledVector(v,b);
        out.p.push(p.x,p.y,p.z);out.col.push(...rgb(code));
      }
      out.uv.push(u0,v0,u1,v0,u1,v1,u0,v1);
      quad(out.tri,i,i+1,i+2,i+3);
    }
    const map=new T.CanvasTexture(canvas);
    map.anisotropy=8;map.colorSpace=T.SRGBColorSpace;
    const mat=lit(new T.MeshLambertMaterial({map,alphaTest:.255,vertexColors:true,side:T.FrontSide}));
    mat.polygonOffset=true;mat.polygonOffsetFactor=-1;mat.polygonOffsetUnits=-1;
    for(const out of groups.values())add(root,defineGeometry(new T.BufferGeometry(),out.p,out.tri,out.uv,null,out.col),
      mat,'Enamel lettering',false);
  }
  for(const [key,side] of [['inner',-1],['outer',1]]){
    const source=K[key],flags=K[key+'Flags'];
    if(!source||source.length<6)continue;
    const points=[];
    for(let j=0;j<source.length;j+=3)points.push(vec(source[j],source[j+1],source[j+2]));
    path(points,side,flags||new Uint8Array(points.length).fill(1),true);
  }
  for(let i=0;i<records.length;i+=4){
    const kind=records[i],j=records[i+1],size=records[i+2],code=records[i+3];
    if(kind===1){
      const c=survey(j);
      cuboid(solid(c,code),c,survey(j+3),survey(j+6),survey(j+9),code);
    }else if(kind===2){
      const out=solid(survey(j),code),k=out.p.length/3;
      for(const a of [j,j+3,j+6]){
        out.p.push(data[a],data[a+2],-data[a+1]);out.col.push(...rgb(code));
      }
      out.tri.push(k,k+1,k+2);
    }else if(kind===3){
      labels.push([survey(j),survey(j+3),survey(j+6),
        String.fromCharCode(...data.subarray(j+9,j+size)),code]);
    }else if(kind===4||kind===5){
      const points=[],side=code&1?-1:1;
      for(let k=j;k<j+size;k+=3)points.push(survey(k));
      if(kind===4)fence(points,side);
      else path(points,side,1|(code>>1&63));
    }else if(kind===7)surface(solid(survey(j+1),code),j,size,code);
  }
  lettering();
  for(const out of solids.values()){
    const g=defineGeometry(new T.BufferGeometry(),out.p,out.tri,out.uv.length?out.uv:null,null,out.col);
    add(root,g,out.mat,out.mat===tarmac?'Pit apron':'Architecture',out.mat!==tarmac);
  }
  solids.clear();
  const screens=[];
  for(const {skin,frame} of fences.values()){
    const g=defineGeometry(new T.BufferGeometry(),skin.p,skin.tri,skin.uv);
    const mesh=add(root,g,net,'Catch net',false);
    const posts=add(root,defineGeometry(new T.BufferGeometry(),frame.p,frame.tri,null,null,frame.col),detail,'Fence frames');
    screens.push({box:g.boundingBox,mesh,posts});
  }
  fences.clear();
  const cells=[...steel.values()];
  for(const cell of cells){
    cell.far=add(root,railGeometry(cell.parts,false),zinc,'Armco');
    cell.far.castShadow=false;
  }
  // Coarse sheets always exist for a long straight or a camera jump. Only
  // nearby sectors get the full 19-point W and instanced fixing geometry.
  let last=vec(1e8,0,0),active=[];
  function update(camera,quality=2,frame=0){
    const pos=camera.position;
    const change=last.distanceToSquared(pos)>36;
    if(change||frame%6===0){
      last.copy(pos);
      const reach=quality>=2?1110:quality===1?795:556;
      for(const f of screens){
        const d=f.box.distanceToPoint(pos);
        f.mesh.visible=d<reach*.57;f.posts.visible=d<reach*.63;
        f.posts.castShadow=d<120;
      }
      active=[];
      for(const c of cells){
        const d=c.bound.distanceToPoint(pos);
        if(c.near&&d>380)release(c);
        c.far.visible=d<reach;
        if(d<380)active.push([d,c]);
      }
      active.sort((a,b)=>a[0]-b[0]);
    }
    const radius=quality>=2?145:quality===1?91:66;
    let allowance=frame===0?6:1;
    for(const [d,c] of active){
      if(!c.near&&d<radius+55&&allowance>0){closeSteel(c);allowance--}
      if(c.near){
        c.near.visible=d<radius;
        c.far.visible=!c.near.visible;
      }
    }
  }
  return {root,update};
}
