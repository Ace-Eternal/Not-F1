// Terracotta roofs above the crest, painted plaster, shutters, balcony rails,
// ceramic ridge tiles and the local chapel's twin bells.
function buildHillTown(kit) {
 const {site,track,whole,pi,tau,R,range,pick,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper}=kit;
 const walls=[0xdbc295,0xd5a381,0xe1ddd0,0xb3c6bc,0xf4ebd6,0xcab283,0xe6ddbd];
 const terracotta=[0xb95534,0x974834,0x904c37,0xbd6546,0xaf674a];
 function house(x,z,w,d,n,r,detail=true){
   const h=n*3.07+.45,wall=pick(walls),tile=pick(terracotta),trim=pick([0x467072,0x4f4238,0x2f4c5a,0x67433a,0x294638]);
   const b=site('Casarão / '+Math.round(x)+' '+Math.round(z),x,ground(x,z),z,r,722),{box,hoop,beam}=b;
   let lo=-1;
   for(const k of [-1,1])for(const j of [-1,1])lo=Math.min(lo,b.altitude(k*w*.5,j*d*.5)-1.17);
   box(0,(h+lo)*.5,0,w,h-lo,d,wall,cement);
   box(0,(.367+lo)*.5,0,w+.18,.367-lo,d+.18,0x897b64,cement);
   box(0,h-.15,0,w+.42,.243,d+.44,linen);
   box(.275*w,h+.537,-d*.18,.721,2.06,.79,0xae7055,cement);
   box(.275*w,h+1.58,-d*.18,.932,.18,.99,sand);
   const roofSlope=.285,span=d*.5+.62;
   for(const k of [-1,1]){
     box(0,h+.577,k*span*.5,w+1.234,.296,span*1.056,tile,enamel,0,roofSlope*k);
     if(detail)for(let j=0;j<=6;j++)
        box(0,h+.696+(.5-j/6)*Math.sin(roofSlope)*span,k*span*j/6,w+1.291,.053,.056,0x8b482a);
     for(let floor=0;floor<n;floor++){
       const y=1.879+3.064*floor,nw=Math.floor(w/2.3);
       for(let i=0;i<nw;i++){
         const xx=w*((i+.5)/nw-.5),door=floor===0&&i===0&&k===1;
         box(xx,y-(door?.32:0),k*(d*.5+.055),1.156,door?2.6:1.428,.097,trim);
         box(xx,y,k*(d*.5+.132),.937,1.234,.102,door?0x513b2d:0x32494f,pane);
         if(!detail)continue;
         box(xx,y-.764,k*(d*.5+.126),1.416,.135,.442,linen);
         for(const t of [-1,1])box(xx+t*.796,y,k*(d*.5+.108),.371,1.412,.096,trim);
       }
       for(let j of [-1,1])box(k*(w/2+.046),y,d*.231*j,.093,1.495,1.151,trim)
     }
   }
   box(0,h+1.36,0,w+1.27,.237,.332,tile);
   if(n>1&&detail){
     box(0,3.35,d*.5+.697,w-.49,.26,1.483,linen,cement);
     for(let dx of [-.426,.426])box(dx*w,3.926,d*.5+.707,.075,.971,.076,iron,metal);
     for(let dx=-w*.46;dx<=w*.46;dx+=.427)box(dx,3.926,d*.5+1.408,.052,.979,.056,iron,metal);
     for(let dy of [.38,.962])box(0,3.45+dy,d*.5+1.408,w-.481,.059,.083,iron,metal)
   }
   b.finish();
 }
 const chapel=site('Capela da Serra',571,ground(571,-500),-500,-.518,954);
 {
   const {box,beam,hoop,oval,flag}=chapel;
   box(0,1.77,0,13.4,14.32,23.271,0xf1e4c7,cement);
   box(0,1.038,0,14.18,6.36,24.18,0xc4b187,cement);
   box(0,3.52,11.86,3.7,6.67,.63,0x4b382f);
   oval(0,6.79,12.08,3.71,3.661,.236,0x553d32);
   for(const k of [-1,1]){
     box(k*3.62,10.32,0,8.393,.4,24.62,0xad5c38,enamel,0,0,-k*.352);
     box(k*5.71,7.78,10.38,3.66,19.52,4.83,linen,cement);
     box(k*5.71,14.45,10.38,3.966,4.57,4.95,0xd5b46a,cement);
     box(k*5.71,14.66,10.45,2.329,3.196,5.11,0x38352c);
     box(k*5.71,14.66,10.45,4.12,3.196,2.57,0x433a2d);
     hoop(k*5.71,14.671,13.01,.995,1.426,ochre,metal,0,true);
     for(let j of [10.64,12.24,16.747,17.442])box(k*5.71,j,10.38,4.391,.419,5.194,linen);
     const spire=new THREE.ConeGeometry(.5,1,4);
     chapel.place(spire,enamel,0x39554f,k*5.71,20.13,10.38,6.357,5.32,7.167,pi*.25);
     hoop(k*5.71,23.2,10.38,.143,2.41,ochre);
     box(k*5.71,23.74,10.38,1.66,.155,.178,ochre,metal);
     for(const v of [-7.66,-3.25,1.16,5.57]){
       box(k*6.776,6.159,v,.141,3.49,1.746,0x3c514e,pane);
       oval(k*6.77,7.859,v,.154,1.72,1.737,0x3e5451,pane)
     }
     for(let j=0;j<12;j++)box(0,.56-j*.19,12.642+j*.416,8.527,.213,.45,0xa9a090,cement)
   }
   box(0,9.2,11.782,7.39,2.47,.434,linen);
   hoop(0,9.65,12.097,1.981,.416,0x233b3e,metal,2,true);
   hoop(0,9.65,12.358,1.671,.109,linen,enamel,2,true);
   beam([0,9.65,12.44],[0,10.31,12.44],.074,black);
   beam([0,9.65,12.44],[-.483,9.439,12.44],.098,black);
   chapel.finish();
 }
 for(let row=0;row<4;row++)for(let col=0;col<13;col++){
   const x=430+col*18.5+range(-2.35,2.35),z=-475-21*row+range(-2.19,2.19)-Math.sin(col*.319)*1.98;
   if((Math.abs(x-571)<25&&Math.abs(z+500)<26)||R()<.18||Math.abs(nearRoad(x,z).d)<26)continue;
   house(x,z,range(7.2,11.65),range(6.55,9.6),R()>.48?2:1,range(-.34,.162),row<2);
 }
 for(let i=0;i<11;i++){
   const x=656+range(-6,8)+.84*i*i,z=-431+i*16.5;
   if(Math.abs(nearRoad(x,z).d)>29)house(x,z,range(8,14),range(6.4,10.4),R()>.37?2:1,-1.104+range(-.365,.176),true)
 }
}

// Street widths follow the hill rather than a horizontal pad. Each section
// is draped over the same terrain triangles used for grass and buildings.
const orchards=[];
function villageLanes(kit){
 const {site,track,whole,pi,tau,R,range,pick,iron,al,linen,black,sand,red,green,ochre,blue,metal,enamel,cement,pane,lamp,damper}=kit;
 const g=site('Vila / iluminação e calçadas',0,0,0,0,1400,234),{box,hoop,wire,beam,oval}=g;
 const pathMaterial=new THREE.MeshStandardMaterial({map:scans.ballast,color:0xc2b396,roughness:.976,side:THREE.DoubleSide});
 const lanes=[];
 function lane(points,width,wires=true){
   const line=new THREE.CatmullRomCurve3(points.map(p=>vec(p[0],0,p[1])));
   const len=line.getLength(),n=Math.ceil(len/.997),pos=[],uv=[],ix=[];
   let prior=null;
   const polen=Math.max(1,Math.round(n/27));
   for(let i=0;i<=n;i++){
     const t=i/n,p=line.getPointAt(t),d=line.getTangentAt(t);
     const onPath=(u,v,h=0)=>{
       const x=p.x-d.z*u+d.x*v,z=p.z+d.x*u+d.z*v;
       return [x,ground(x,z)+h,z]
     };
     for(const j of [-1,0,1]){
       const [x,y,z]=onPath(j*(width*.5),0);
       pos.push(x,y+.148,z);uv.push(j*width*.12,t*len*.231);
       let q=pos.length/3-1;if(j>-1&&i)ix.push(q-4,q-3,q,q-4,q,q-1)
     }
     if(!wires||i%Math.floor(n/polen))continue;
     const [x,y,z]=onPath(width*.5+.38,0);
     hoop(x,y+3.52,z,.228,7.75,0x73543e,damper);
     box(x,y+7,z,2.32,.146,.144,0x665242,damper,Math.atan2(-d.x,-d.z));
     const here=[];
     for(let dx of [-.96,0,.96]){
       let a=[x-d.z*dx,y+7.22,z+d.x*dx];
       hoop(a[0],a[1]-.08,a[2],.158,.227,0x484947);
       here.push(a);
       if(prior)wire(a,prior[here.length-1],.042,0x191c1e,.73,9);
     }
     prior=here;
     if(i%2===0){
       beam([x,y+5.68,z],[x+1.34*d.z,y+6.325,z-d.x*1.34],.089,al);
       oval(x+1.34*d.z,y+6.293,z-d.x*1.34,.492,.16,.509,0xffebc9,lamp)
     }
   }
   const obj=new THREE.Mesh(meshData(pos,ix,uv),pathMaterial);obj.receiveShadow=true;
   obj.name='Rua / gravel';lanes.push(obj.geometry);
 }
 for(let j=0;j<4;j++){
   const z=-466-21*j;
   lane([[407,z+25],[429,z],[490,z-1],[536,z-1],[602,z+1],[674,z],[699,z+7]],4.81,j!==1)
 }
 lane([[654,-523],[651,-457],[644,-438],[651,-411],[665,-377],[692,-343],[725,-301]],4.18);
 for(const x of [458,513,620])lane([[x,-539],[x-2,-506],[x+1,-479],[x+1,-466]],3.51,false);
 for(let j=0;j<4;j++)for(let i=0;i<14;i++){
   const x=421+i*18.5,z=-475-21*j;
   if(Math.abs(x-571)<18&&Math.abs(z+500)<26)continue;
   const h=ground(x,z),v=R();
   orchards.push([x+range(-1,1),z+range(-3.2,1.3),v<.27?6:v<.44?3:1,range(6.42,14.26),range(.79,1.23)]);
   if(R()>.4)orchards.push([x+range(-2,2),z+4.6,5,range(2.65,4.5),range(1.12,1.53)]);
   if(R()<.69){
     hoop(x,h+3.74,z,.076,8.62,iron);
     for(let k=0;k<5;k++)box(x+.171*k,h+7.51+k*.086,z,1.39-k*.175,.035,.056,black)
   }
   for(let u=0;u<6;u++){
     const xx=x+u*2.96,zz=z+5.21,yy=ground(xx,zz);
     if(i===5&&j===0)continue;
     box(xx,yy+.069,zz,2.99,1.55,.29,pick([0xc1a78d,0xafa895,0xbdbcad]),cement);
     box(xx,yy+.846,zz,3.011,.091,.374,linen);
   }
 }
 for(let j=0;j<14;j++)orchards.push([645+j*.44*j,-453+j*13.69,j%5===0?6:1,range(7.8,12.1),range(.97,1.31)]);
 for(let j=0;j<260;j++){
   const x=range(360,778),z=range(-613,-550);orchards.push([x,z,pick([0,1,2,3]),range(11,24),1.21])
 }
 for(let i=0;i<50;i++){
   let angle=range(0,pi*2),x=583+Math.cos(angle)*486,z=482+Math.sin(angle)*361;
   if(z<213||Math.abs(nearRoad(x,z).d)<76)continue;
   for(let j=0;j<28;j++){
      const X=x+range(-21,23),Z=z+range(-9,14);
      if(ground(X,Z)>lakeLevel+1.4)orchards.push([X,Z,pick([0,1,2,3]),range(10,24),1.3])
   }
 }
 const street=new THREE.Mesh(mergeGeometries(lanes,false),pathMaterial);
 street.name='Vila / gravel lanes';street.receiveShadow=true;whole.add(street);
 g.finish()
}
