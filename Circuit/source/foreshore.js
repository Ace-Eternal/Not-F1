// Survey each short radial transect against the final terrain. The waterline
// departs markedly from an ellipse at the two banked turns and the harbour.
function lakeshore(kit,plots){
 const {site,pi,tau,al,iron,cement,metal,linen,green,blue,ochre,sand,red,damper,lamp,pane}=kit;
 const r=rng(293878),range=(a,b)=>a+(b-a)*r(),pick=a=>a[Math.floor(r()*a.length)];
 const shore=site('Orla / faixa de pedra',0,0,0,0,1475,124);
 const rock=new THREE.MeshStandardMaterial({vertexColors:true,map:scans.cliff,normalMap:scans.cliffN,roughness:.86});
 rock.name='Shore / alluvial stone';
 const stone=new THREE.IcosahedronGeometry(1,1);
 const shade=[0xd4beb1,0xd2c6b9,0xf2ede0,0xa9988d,0xe7ccaa];
 const row=site('Orla / Rua da Praia',0,0,0,0,1460);
 function exclusion(x,z,pad=0){
   if(!avenue.clear(x,z,pad))return true;
   if(x>666&&z<315){
     const [u,v]=pierCoords(x,z);
     if(u>-26&&u<221&&Math.abs(v-rampAt(u)[0])<6+pad)return true
   }
   if(plots.some(o=>Math.abs(x-o.x)<pad+o.w*.5&&Math.abs(z-o.z)<pad+o.d*.5))return true;
   if(Math.abs((x-613)*.1217+(z-495)*.99257)<11+pad)return true;
   if(Math.abs(x-695)<pad+39&&Math.abs(z-277)<pad+31)return true;
   return Math.abs(nearRoad(x,z).d)<23+pad;
 }
 const point=(a,d)=>[621+367*Math.cos(a)*d,520+296*Math.sin(a)*d];
 for(let j=0;j<628;j++){
   const a=(j+r()*.47)*tau/628;
   let lo=.498,hi=1.161;
   for(let k=0;k<10;k++){
     const q=(lo+hi)*.5;
     if(ground(...point(a,q))<lakeLevel)lo=q;else hi=q;
   }
   let [x,z]=point(a,hi);
   if(Math.abs(ground(x,z)-lakeLevel)>.66)continue;
   const open=a>3.369&&a<4.61,clear=r()>.5&&a>4.68&&a<5.39;
   if(!(Math.abs(x-695)<36&&z<312)&&noise2(x*.046,z*.043)>.343){
     for(let k=0;k<3;k++){
       let l=range(.28,1.45),xx=x+range(-1.13,1.12),zz=z+range(-1.22,1.19),y=ground(xx,zz);
       shore.place(stone,rock,pick(shade),xx,y-l*.027,zz,l,l*range(.45,.815),l*1.119,r()*tau,range(-.7,.7),range(-.4,.44))
     }
   }
   for(let k=0;k<5;k++){
     const [px,pz]=point(a+r()*.018,hi+.005+k*.027);
     if(exclusion(px,pz,2.7)||clear||r()>.665)continue;
     if(open){
       const q=nearRoad(px,pz),gap=roadY(q.s,-10)-ground(px,pz);
       if(gap<3||r()<.43)continue;
       orchards.push([px,pz,5,Math.min(gap-1,range(1.53,5.33)),range(.8,1.27)])
     }else{
       const shrub=k===0||r()<.274;
       const h=shrub?range(1.32,4):range(5.33,14.77);
       orchards.push([px,pz,shrub?5:pick([0,0,1,1,2,3,4,6]),h,range(.73,1.135)])
     }
   }
   if(!(a>.21&&a<2.5)||j%2)continue;
   const [ux,uz]=point(a,hi+range(.148,.315));
   if(exclusion(ux,uz,7))continue;
   const y=ground(ux,uz),w=range(5.26,9.55),h=range(2.89,6.21),d=range(5.15,9.09);
   plots.push({x:ux,z:uz,w,d});
   let paint=pick([0xcbb8a1,0xdeb996,0xe3dbb8,0xb6c2bd,0xd6c4ad]);
   row.box(ux,y+h*.5-2.7,uz,w,h+5.4,d,paint);
   row.box(ux,y+h-.982,uz,w+.12,.96,d+.096,0x556264,pane);
   const tile=pick([0xad573a,0xaf644a,0x855d4b,0x924831,0xc1b6a0]);
   for(let side of [-1,1]){
     row.box(ux,y+h+.425,uz+d*.25*side,w+.86,.232,d*.58,tile,undefined,0,.263*side);
     row.box(ux+side*w*.27,y+h-.96,uz,.274,1.132,d+.244,paint)
   }
   if(r()>.47)row.hoop(ux+w*.277,y+h+.955,uz-1.717,1.357,1.706,blue);
 }
 shore.finish();row.finish();
 // A tiny lakeside clubhouse shelters a picnic deck and a rack of dinghies.
 const [x,z]=pierPoint(0,port.origin),base=port.level;
 const cabin=site('Clube / sede',x,base,z,port.angle,1050);
 const {box,hoop,beam,sign,flag,oval,wire}=cabin;
 box(0,-2.956,0,24.6,6,14.7,0xa4937e,cement);
 box(0,.109,0,25.07,.19,15.34,sand,cement);
 box(-3.27,2.032,-1.89,14.68,3.84,7.19,linen,cement);
 box(-3.27,2.41,-1.89,14.94,1.654,7.39,0x354956,pane);
 for(let side of [-1,1]){
   box(-3.27,4.334,-1.89+side*2.199,16.55,.282,4.51,0xb2472d,undefined,0,.247*side);
   for(let j=0;j<9;j++)box(-10.52+1.801*j,2.53,-1.89+3.764*side,.141,2.98,.091,green)
 }
 sign('lago',-3.27,3.98,2.54,7.08,1.69);
 for(let j=0;j<8;j++)box(-10.218+j*1.988,.694,1.996,1.821,.98,.438,green);
 for(const j of [0,1,2,3]){
   const x=5.51+j*1.84;
   oval(x,.496,-1.069,.951,.52,5.294,pick([linen,red,ochre,blue]));
   oval(x,.708,-1.069,.587,.167,2.362,iron)
 }
 for(let j=0;j<5;j++){
   const xx=j<3?-10.5+3.23*j:j*3.298-3;
   hoop(xx,.69,4.016,.185,1.11,iron);
   hoop(xx,1.311,4.016,1.76,.082,linen,metal,0,true);
   hoop(xx,1.835,4.016,.047,3.26,al);
   const cover=new THREE.ConeGeometry(.5,1,10);
   cabin.place(cover,damper,j%2?0xdba349:green,xx,3.157,4.016,3.73,.916,3.73)
 }
 const start=7.61,dz=9.3/port.steps,step=(base+.2045-(lakeLevel+.96+.034*47))/port.steps;
 for(let j=0;j<port.steps;j++){
   const top=.2045-(j+1)*step;
   box(0,top-.37,start+(j+.5)*dz,2.914,.74,dz+.006,0xb9ac91,cement);
 }
 for(let s of [-1,1]){
   beam([s*1.388,1.279,start],[s*1.388,1.279-port.steps*step,start+9.3],.078,al);
   for(let j=0;j<=8;j++)
     hoop(s*1.388,.69-j*step*port.steps/8,start+j*9.3/8,.074,1.27,iron);
   box(s*7.19,1.22,7.42,11.3,.083,.081,linen);
   for(let j=0;j<9;j++)hoop(s*(1.68+1.353*j),.695,7.42,.073,1.09,iron)
 }
 // Service road up to the ridge, with the same centre and crossfall as the earthworks.
 for(let j=0;j<64;j++){
   const u=12+j*2.75,v=u+2.75;
   const [a,ya]=rampAt(u),[b,yb]=rampAt(v);
   const rz=Math.atan2(yb-ya,Math.hypot(2.75,b-a)),ry=Math.atan2(a-b,2.75);
   const zz=.5*(a+b)-port.origin;
   const len=Math.hypot(2.75,b-a,yb-ya);
   box(u+1.375,.5*(ya+yb)-base-.057,zz,len+.087,.227,5.313,0x887d68,damper,ry,0,rz);
   for(let s of [-1,1]){
     box(u+1.375,.5*(ya+yb)-base+.027,zz+s*2.59,len+.115,.16,.212,sand,cement,ry,0,rz);
     if(!(j%3))hoop(u+1.375,.5*(ya+yb)-base+.376,zz+s*2.56,.105,.694,linen)
   }
 }
 flag(11.4,.21,5.96,8.2,3.12,-.82);
 cabin.finish();
}

// Avenue along the far bank. Its line and elevation are also used to grade
// the terrain, keep the hotel foundations clear and lay out the cross streets.
function waterfrontDrive(kit,plots){
 const {whole,site,al,iron,linen,ochre,metal,pane,damper,cement,pi}=kit;
 const row=site('Orla / Avenida da Represa',0,0,0,0,1750,286);
 const {east,west}=avenue,macadam=0x4b5051,walk=0xc1bba5;
 const coords=[],tris=[],pigments=[],uv=[];
 const T=THREE,swatch=new T.Color(),r=rng(7311009);
 const R=(a,b)=>a+r()*(b-a);
 function strip(a0,a1,d0,d1,paint,up=.019){
   swatch.set(paint);
   const i=coords.length/3;
   for(const [a,d] of [[a0,d0],[a0,d1],[a1,d1],[a1,d0]]){
     const [x,h,z]=avenue.deck(a,d);
     coords.push(x,h+up-.019,z);
     pigments.push(swatch.r,swatch.g,swatch.b);uv.push(x*.18,z*.18)
   }
   tris.push(i,i+2,i+1,i,i+3,i+2);
 }
 const n=avenue.divisions,span=(west-east)/n;
 for(let i=0;i<n;i++){
   const a=east+i*span,b=a+span,intersection=avenue.blocks.some(q=>Math.abs((a+b)/2-q)*326<6.5);
   strip(a,b,-5.2,0,macadam);strip(a,b,0,5.2,macadam);
   if(!intersection){
     for(const side of [-1,1]){
       strip(a,b,side<0?-7.68:5.07,side<0?-5.07:7.68,walk,.091);
       strip(a,b,side*4.78-.064,side*4.78+.064,linen,.047)
     }
     if(i%2===0||i<11||i>n-12)strip(a,b,-.093,.093,ochre,.046)
   }
   if(i>10&&i<n-11&&!intersection&&i%7===0){
     const [x,y,z]=avenue.deck(a,6.55);
     row.box(x,y+3.672,z,.191,7.61,.191,iron,metal);
     row.beam([x,y+7.433,z],[x-Math.cos(a)*2.1,y+7.91,z-Math.sin(a)*2.1],.135,iron,metal,true);
     row.box(x-Math.cos(a)*2.22,y+7.858,z-Math.sin(a)*2.22,.946,.236,.452,al,metal,-a);
   }
   if(!intersection&&i>28&&i<n-26&&i%4===2){
     const [x,y,z]=avenue.sample(a,-9.177);
     orchards.push([x,z,i%8===2?4:2,R(6.9,10.3),R(.74,1.179)]);
     if(r()>.46){
       const [cx,cy,cz]=avenue.sample(a,3.36),[px,py,pz]=avenue.sample(b,3.36);
       const turn=Math.atan2(px-cx,pz-cz);
       const col=[0xa34434,0xdfd9c8,0x3f6586,0x393c42,0xa7956c][Math.floor(r()*5)];
       row.box(cx,cy+.626,cz,1.844,.963,4.341,col,undefined,turn);
       row.box(cx,cy+1.196,cz,1.695,.621,2.187,0x435564,pane,turn);
       row.box(cx,cy+1.512,cz,1.72,.112,2.204,col,undefined,turn);
       for(let ax of [-1,1])for(let side of [-1,1]){
         const X=cx+Math.cos(turn)*side*.861+Math.sin(turn)*ax*1.299;
         const Z=cz-Math.sin(turn)*side*.861+Math.cos(turn)*ax*1.299;
         row.box(X,cy+.32,Z,.237,.592,.693,0x161b21,damper,turn)
       }
     }
   }
 }
 for(const a of avenue.blocks){
   // Continue the street material through the crossing, without curb cuts
   // exposing a wedge of soil. Stop lines face into the boulevard.
   strip(a-.0155,a+.0155,-7.696,7.696,macadam,.029);
   for(let k=-6;k<=13;k++){
     if(k===-1||k===0)continue;
     const d=4.76*k,g=Math.max(d,-28.2);
     strip(a-.0114,a+.0114,g,d+4.76,macadam,.028);
     if(k%2===0)strip(a-.00028,a+.00028,g+.5,d+3.07,ochre,.063);
     for(const side of [-1,1]){
       const u=a+side*.01242;
       strip(u-.00132,u+.00132,g,d+4.76,walk,.087)
     }
   }
   for(const dir of [-1,1]){
     strip(a-.0111,a+.0111,dir*7.8-.13,dir*7.8+.13,linen,.068);
     // Rounded hammerheads at the end of the city blocks.
     const end=dir<0?-28.2:66.64;
     for(let k=-4;k<=4;k++){
       const outer=.018*Math.sqrt(1-k*k/25);
       strip(a-outer,a+outer,end+k*1.14-.59,end+k*1.14+.59,macadam,.044)
     }
   }
   for(const dir of [-1,1])for(let j=-4;j<=4;j++){
     strip(a+dir*.023-.0035,a+dir*.023+.0035,j-.22,j+.22,linen,.063)
   }
 }
 // Connect the uphill ends of the access streets. The row nearest the
 // river leaves gaps between taller buildings for views of the water.
 const blocks=avenue.blocks;
 for(let j=0;j<blocks.length-1;j++){
   const from=blocks[j],to=blocks[j+1],segments=Math.ceil((to-from)*116);
   for(let k=0;k<segments;k++){
     const a=mix(from,to,k/segments),b=mix(from,to,(k+1)/segments);
     strip(a,b,65.2,72.6,0x545657,.054);
     if(k>1&&k<segments-2){
       strip(a,b,63.88,65.4,walk,.117);strip(a,b,72.49,73.96,walk,.114);
       if(k%3===1)strip(a,b,68.82,68.98,ochre,.074)
     }
   }
 }
 const existing=plots.slice();
 const rowColors=[0xd4c49f,0xbea883,0xc4ccb6,0x98abb0,0xdfc9bc,0xcfb5a0,0x9ea5a0,0xb59983];
 const tiled=[0xa35232,0x974528,0x974e36,0xbd6a45,0x968274,0x994734,0xb85739];
 const select=c=>c[Math.floor(r()*c.length)];
 for(const depth of [86,49,23,-22]){
   for(let j=0;j<115;j++){
     const a=.105+.0222*j+R(-.005,.005);
     if(depth===86&&(a<blocks[0]||a>blocks.at(-1)))continue;
     const d=depth+R(-3.2,3.2),[x,,z]=avenue.sample(a,d);
     const w=R(5.74,11.74),length=R(6.34,13.34),span=Math.hypot(w,length);
     if(!avenue.clear(x,z,span*.53))continue;
     if(plots.some(o=>Math.abs(o.x-x)<(span+o.w)*.5+1.9&&Math.abs(o.z-z)<(span+o.d)*.5+1.9))continue;
     const base=ground(x,z),angle=-a,villa=r()<.635;
     if(base<lakeLevel+4.36)continue;
     plots.push({x,z,w:span,d:span});
     const side=depth<0||depth===49?1:-1;
     const pathTo=depth>53?73.4:depth===49?64.5:depth<0?-7.2:7.2;
     const edges=Math.ceil(Math.abs(pathTo-d)/2.96);
     for(let t=0;t<edges;t++){
       const lo=mix(d,pathTo,t/edges),hi=mix(d,pathTo,(t+1)/edges);
       strip(a-.00378,a+.00378,Math.min(lo,hi),Math.max(lo,hi),0xb5aa96,.09);
     }
     const floors=villa?(r()>.48?2:1):Math.floor(R(2,5.87)),height=floors*3.244;
     const tint=select(rowColors),glass=select([0x474a43,0x2c4a55,0x405568,0x464040]);
     row.box(x,base+height*.5-1.13,z,w,height+2.26,length,tint,undefined,angle);
     row.box(x,base-.46,z,w+.613,1.608,length+.49,0x978774,cement,angle);
     for(let k=0;k<floors;k++){
       row.box(x,base+1.89+3.244*k,z,w+.074,1.283,length+.104,glass,pane,angle);
       if(!villa)row.box(x,base+1.023+k*3.244,z,w+.9,.314,length+.994,linen,undefined,angle)
     }
     for(const dir of [-1,1]){
       for(const d of [.197,.461]){
         const X=x+dir*Math.cos(a)*w*d,Z=z+dir*Math.sin(a)*w*d;
         row.box(X,base+height/2,Z,w*.082,height,length+.246,tint,undefined,angle)
       }
       for(const d of [.162,.42]){
         const X=x-dir*Math.sin(a)*length*d,Z=z+dir*Math.cos(a)*length*d;
         row.box(X,base+height/2,Z,w+.18,height,length*.133,tint,undefined,angle)
       }
     }
     const roof=select(tiled);
     if(villa){
       for(const dir of [-1,1]){
         row.box(x-dir*Math.sin(a)*length*.245,base+height+.33,z+dir*Math.cos(a)*length*.245,
                 w+1.02,.424,length*.57,roof,undefined,angle,.235*dir)
       }
     }else{
       row.box(x,base+height+.07,z,w+.88,.415,length+.89,linen,undefined,angle);
       row.box(x,base+height+1.02,z,w*.387,1.74,length*.41,tint,undefined,angle);
       row.hoop(x+w*.274,base+height+.94,z,1.503,1.843,0x345061);
     }
     const entry=w*.501*side,ex=x+Math.cos(a)*entry,ez=z+Math.sin(a)*entry;
     row.box(ex,base+1.238,ez,.197,2.63,length*.257,0x333a40,pane,angle);
     row.box(ex,base+2.75,ez,2.89,.239,length*.411,select([0x344877,0xa84a2b,0xbd9c5e,0x3b6757]),undefined,angle)
   }
 }
 for(const plot of existing){
   const [a,d]=avenue.coords(plot.x,plot.z);
   if(plot.w<=10||Math.abs(d)>58)continue;
   const pathTo=d<0?-7.1:d<35?7.1:64.72,paving=0xb3a992;
   for(let k=0;k<7;k++){
     const a0=mix(d,pathTo,k/7),a1=mix(d,pathTo,(k+1)/7);
     strip(a-.0053,a+.0053,Math.min(a0,a1),Math.max(a0,a1),paving,.075)
   }
 }
 // Small tree pits give the city blocks a second rhythm. Keep shop
 // entrances and crosswalks visible from the pavement.
 for(let i=12;i<n-12;i+=2){
    const a=east+(i+.26)*span;
    if(blocks.some(c=>Math.abs(a-c)<.025))continue;
    const d=9.76+R(-.322,.384),[x,,z]=avenue.sample(a,d);
    if(plots.some(p=>{
       const [b,depth]=avenue.coords(p.x,p.z);
       return Math.abs(a-b)<.012&&depth>0&&depth<36
    }))continue;
    orchards.push([x,z,i%6===2?4:r()<.46?2:0,R(5.4,10.58),R(.794,1.05)])
 }
 for(const [cx,cz] of [[1106,389],[1027,406],[1142,449],[68,503],[46,568],[116,611],[89,592]]){
    for(let i=0;i<45;i++){
      const x=cx+R(-34,38),z=cz+R(-26,29),h=R(6.37,21.8);
      if(!avenue.clear(x,z,h*.53)||ground(x,z)<lakeLevel+.57||x>1175)continue;
      if(Math.abs((x-613)*.1217+(z-495)*.99257)<23)continue;
      orchards.push([x,z,select([0,1,1,2,3,4,6]),h,R(.848,1.421)])
    }
 }
 waterfrontPlots.push(...plots);
 const geom=meshData(coords,tris,uv);geom.setAttribute('color',new T.Float32BufferAttribute(pigments,3));
 const mesh=new T.Mesh(geom,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.746}));
 mesh.name='Orla / avenidas e passeios';mesh.receiveShadow=true;whole.add(mesh);
 // The hillside behind the town is wooded in patches. Clusters alternate
 // with exposed grass and rock, tapering out towards the mountain pass.
 for(let j=0;j<731;j++){
   const a=R(.188,2.873),bank=R(61,154),[x,,z]=avenue.sample(a,bank);
   if(!avenue.clear(x,z,8)||ground(x,z)<0||z>994||x>1153||
      noise2(x*.016,z*.013)<.36||plots.some(p=>Math.abs(x-p.x)<p.w*.5+5&&Math.abs(z-p.z)<p.d*.5+5))continue;
   orchards.push([x,z,Math.floor(R(0,4)),R(10.3,23.4),R(.93,1.37)])
 }
 // The first belt of trees is laid out with the village, before the final
 // positions of the waterfront hotels are known. Reserve their gardens too.
 for(let i=orchards.length-1;i>=0;i--){
    const [x,z,id,h]=orchards[i];
    if(z<382)continue;
    const radius=Math.min(10,h*.36);
    if(!avenue.clear(x,z,h>11?radius:-1.8)||plots.some(p=>Math.abs(x-p.x)<p.w*.5+radius&&Math.abs(z-p.z)<p.d*.5+radius))
       orchards.splice(i,1);
 }
 row.finish()
}
