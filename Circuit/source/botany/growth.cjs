/* Woody skeletons in metres / nominal height. High and intermediate levels
   are tessellated from identical signed branch stations and shoot attachments.
   +Y is up and crowns can be asymmetrical about the root. */
'use strict';
const {Vector3,CatmullRomCurve3}=require('three'),{seed}=require('./scans.cjs');
const {hypot,sin,cos,PI,abs,max,min,pow,sqrt,round,floor}=Math;
const tau=2*PI,golden=PI*(3-sqrt(5)),V=(...p)=>new Vector3(...p),Y=V(0,1,0);
const names=['Laurel • fork','Laurel • hillside','Laurel • river',
 'Canopy • rain tree','Gum • silver','Canopy • jacaranda',
 'Araucaria • umbrella','Araucaria • young',
 'Pine • spire','Pine • ridge','Pine • broken skirt','Snag • lightning',
 'Scrub • evergreen','Scrub • golden','Scrub • willow','Palm • queen'];
const species=[0,0,0,1,1,1,2,2,3,3,3,4,5,5,5,6];
const bark=['bark','bark','bark','bark','barkGum','bark','barkPine','barkPine','barkPine','barkPine','barkPine','barkGum','bark','bark','barkGum','barkPalm'];
const project=(a,da,r=1)=>V(cos(a)*cos(da),sin(da),sin(a)*cos(da)).multiplyScalar(r);
const extend=(p,a,d,h)=>V(p.x+d*cos(a),p.y+h,p.z+d*sin(a));
const mix=(a,b,t)=>a+(b-a)*t,clamp=x=>min(1,max(0,x));
const point=(pts,t)=>{
 const u=clamp(t)*(pts.length-1),k=min(floor(u),pts.length-2);
 return pts[k].clone().lerp(pts[k+1],u-k)
};
function grow(id){
 const r=seed(2217+id*8119),pick=a=>a[floor(r()*a.length)];
 const kind=species[id],under=kind===5,leafless=kind===4,palm=kind===6;
 const arch=kind===2,pine=kind===3,needle=arch||pine;
 const wood=[],tips=[];
 function limb(pts,radii,order,dead=false){
   wood.push({pts,radii,order,dead,phase:r(),flute:r(0,tau),light:r(.77,1.08)});
   return pts
 }
 function bent(p,q,radius,tip,order=1,bow=.05,gravity=0,dead=false){
   const dist=p.distanceTo(q);
   const u=V().subVectors(q,p).normalize();
   let right=V().crossVectors(u,Y);
   if(right.lengthSq()<1.e-7)right=V(1,0,0);
   right.normalize();
   const kink=r(-1,1)*bow*dist,pts=[p],radii=[radius],n=order===1?6:order===2?4:3;
   for(let i=1;i<n;i++){
     const t=i/n,w=sin(t*PI);
     const c=p.clone().lerp(q,t).addScaledVector(right,w*(kink+r(-.38,.38)*bow*dist));
     c.y+=w*dist*(gravity+r(-.021,.021));pts.push(c);
     radii.push(mix(radius,tip,t**.788)*(1+.058*sin(i*4.2)+.075*(i===1)))
   }
   pts.push(q);radii.push(tip);
   return limb(pts,radii,order,dead)
 }
 function shoot(p,az,elev,len,width,tile,bow,lit,twist=0){
   tips.push({p,az,elev,len,width,tile,bow,lit,twist,mirror:r()<.5?1:-1,fold:r(.08,.192)})
 }
 const baseRadius=under?.021:palm?.0098:needle?.0124:leafless?.0153:id===4?.0149:.0174;
 const H=under?.475:palm?.793:arch?.897:pine?.968:leafless?.83:id===4?.937:.893;
 const path=[],rad=[],angle=r(0,tau),wave=r(0,4),lean=under?.092:palm?.098:needle?.022:r(.022,.086);
 const sway=r(.5,1.5);
 for(const t of [-.101,0,.027,.06,.115,.18,.255,.324,.394,.467,.539,.602,.673,.744,.814,.875,.935,1]){
   const drift=lean*(t+.168*sin(t*6.7+wave)*t);
   const p=extend(V(),angle,drift,t*H);
   const bend=t*lean*sway*.5;
   p.z+=bend*sin(6.5*t+wave)+r(-.003,.003)*t;
   p.x+=bend*cos(7.7*t+wave)+r(-.003,.003)*t;
   if(palm)p.z+=.027*sin(t*PI);
   path.push(p);
   const heel=1+.57*(1-clamp(t/.134))**2;
   rad.push(baseRadius*heel*(palm?1-.28*sin(t*2.64):.077+.923*(1-clamp(t)**1.37)**.78)*(1+.035*sin(t*56+id)))
 }
 limb(path,rad,0,leafless);
 // Structural roots merge into the fluted buttress and disappear below grade.
 if(!under){
   const roots=palm?5:9;
   for(let j=0;j<roots;j++){
     const a=golden*j+r(-.21,.23),len=baseRadius*r(2.1,5.1);
     const p=extend(path[1],a,baseRadius*r(.19,.62),baseRadius*r(1.61,3.51));
     const q=extend(path[1],a,len,-.012);
     limb([p,extend(path[1],a,baseRadius*1.15,.021),extend(path[1],a+.12,len*.71,.008),q,extend(q,a+.34,.014,-.036)],
       [baseRadius*.52,baseRadius*.54,baseRadius*.372,baseRadius*.203,.00058],4)
   }
 }
 function trunk(t){
   let j=2;
   while(j<path.length-1&&path[j].y<t*H)j++;
   return path[j-1].clone().lerp(path[j],(H*t-path[j-1].y)/(path[j].y-path[j-1].y))
 }
 if(palm){
   for(let i=0;i<31;i++){
     const u=i/30,az=i*golden+r(-.22,.22),angle=-.79+u*2.31;
     const p=trunk(.928+u*.072);
     shoot(p,az,angle,r(.21,.368)*(1-.28*u**3),r(.079,.139),11,r(.098,.157),r(.64,1.04)+.24*u,r(-.42,.42))
   }
   // Old petiole bases wrapped around the upper trunk.
   for(let j=0;j<29;j++){
     const a=j*golden,p=trunk(.817+j*.0055);
     bent(p,extend(p,a,r(.008,.023),r(.006,.021)),.0083,.0033,3,.13,0,true)
   }
 }else if(needle){
   const n=arch? (id===6?25:32):id===9?38:47;
   const start=arch?(id===6?.614:.357):[.101,.216,.276][id-8];
   const colour=arch?[8,9,10]:[8,9,8,10];
   for(let j=0;j<n;j++){
     const t=(j+r(.025,.92))/n,a=j*golden+r(-.36,.36);
     const lower=(1-t),size=arch?.281:.182;
     const d=size*(.20+.88*lower**(id===6?.496:.748))*r(.668,1.21);
     const p=trunk(start+t*(1-start));
     const y=arch?min(.374,(1-start)*H*(1-t)*r(.753,1.014)):d*mix(-.38,.73,t);
     const branch=bent(p,extend(p,a,d,y),.0061*(1-.55*t),.00073,1,.078,arch?-.228:-.126);
     const m=arch?6:5;
     for(let i=0;i<m;i++){
       const v=(i+.63)/m;
       const c=point(branch,(arch?.582:.186)+v*(arch?.418:.814));
       const side=(i%2?1:-1);
       const az=a+(i===m-1?.05:side*r(.76,1.52));
       const len=(arch?.146:.123)*r(.766,1.31)*(1-.516*t);
       const inc=r(-.389,.206)+(arch?.22:.57)*t+(arch?.37:0);
       shoot(c,az,inc,len,len*r(.68,1.01),pick(colour),arch?.012:.018,.63+v*.27+t*.33,r(-.79,.79));
       if(arch&&i===2||!arch&&i===4){
         shoot(c,az+1.473,inc+.572,len*.855,len*.914,pick(colour),.008,.83+.32*t,r(-.67,.67))
       }
     }
   }
   for(let i=0;i<6;i++)shoot(trunk(.95+r()*.047),i*golden,r(.32,1.36),r(.062,.116),.077,9,.008,1.2,r(-1,1));
   for(let j=0;j<15;j++){
     const p=trunk(r(.067,start+.2)),a=j*golden,dir=r(.026,.124);
     const twig=bent(p,extend(p,a,dir,r(-.018,.027)),.005,.00091,2,.21,-.162,true);
     if(j%3!==0)bent(twig[2],extend(twig[2],a+r(.65,1.3),.024,.006),.0018,.00037,3,.13,0,true)
   }
 }else{
   const gum=id===4,wide=kind===1&&!gum;
   const families=[[0,0,2,7],[3,7,3,2],[0,1,7,2],[7,0,2,6],[4,4,4,5],[6,6,6,3]];
   const leaves=under?[id,id,id,12]:families[id]||[1];
   const spread=under?.32:wide?.323:gum?.219:.264;
   const lowest=under?.013:gum?.381:wide?.295:id===1?.167:.225;
   const shoulders=under?10:leafless?12:14;
   for(let j=0;j<shoulders;j++){
     const t=(j+r(.05,.71))/shoulders;
     const a=golden*j+r(-.415,.415);
     const h=lowest+(1-lowest)*t;
     const w=spread*(1-.806*t**2)*r(.651,1.18);
     const rise=(under?.25:wide?.173:gum?.202:.166)*r(.67,1.38)*(1-.683*t);
     const root=trunk(h);
     const R=baseRadius*(1-.74*t)*r(.48,.742);
     const branch=bent(root,extend(root,a,w*.789,rise*.78),R,max(.0013,R*.242),1,.147,-.114,leafless);
     const n=under?3:5;
     for(let i=0;i<n;i++){
       const f=min(1,(i+1+r(.063,.521))/n);
       const p=point(branch,.168+.832*f);
       const az=a+(i%2?1:-1)*r(.42,1.46)*(i===n-1?.16:1);
       const reach=spread*r(.232,.55)*(1-.548*t);
       const q=extend(p,az,reach,rise*r(.109,.733)+r(-.032,.041));
       const b=bent(p,q,R*.392,.00081,2,.159,-.065,leafless);
       const L=(under?.284:gum?.151:wide?.178:.166)*r(.769,1.241);
       const shootCount=under?3:leafless?4:3;
       for(let m=0;m<shootCount;m++){
         const dir=az+r(-.411,.411)+(m-1)*1.17;
         const v=m===1?1:r(.391,.925),p0=point(b,v);
         const end=extend(p0,dir,L*r(.094,.348),L*r(-.102,.359));
         const twig=bent(p0,end,.00127,.00036,3,.16,-.058,leafless);
         if(leafless){
           const branch2=extend(end,dir+r(-1.2,1.2),r(.018,.062),r(.004,.053));
           bent(end,branch2,.00056,.00008,3,.23,0,true)
         }else{
           const elev=r(-.376,1.13)+(under?.24:.112)+(gum?-.236:0);
           const tilt=r(-1.19,1.19);
           const glow=(.59+.39*t+.14*f+.103*sin(az+id))*r(.761,1.25);
           const len=L*r(.794,1.18);
           shoot(end,dir,elev,len,len*r(.757,1.161),pick(leaves),len*r(.029,.153),glow,tilt);
           if(m===1&&f>.42){
             shoot(point(twig,.283),dir-1.7,r(.08,1.15),len*.843,len*.734,pick(leaves),len*.097,glow*.94,-tilt)
           }
         }
       }
     }
   }
   if(!leafless)for(let j=0;j<9;j++){
     const a=golden*j,p=trunk(.83+r()*.167);
     shoot(p,a,r(.23,1.35),under?.288:.171,under?.251:.157,pick(leaves),.036,1.12,r(-.85,.85))
   }
   // Irregular dead limbs below the living crown, with tapered broken tips.
   if(!under)for(let i=0;i<7;i++){
     const p=trunk(r(.079,.471)),a=golden*i;
     const node=bent(p,extend(p,a,r(.024,.086),r(-.019,.089)),r(.0025,.0059),.00079,2,.227,-.113,true);
     bent(node[2],extend(node[2],a+r(.51,1.61),r(.012,.042),r(.008,.043)),.00134,.00031,3,.12,0,true)
   }
 }
 return {id,kind,name:names[id],wood,tips,bark:bark[id]}
}
// A central buttress, then a short woody spur following the soil line.
// Root samples live below the canopy and do not change the crown's RNG.
function rootSections(limb){
 const {pts,radii,flute,phase}=limb;
 function sweep(points,widths,steps,small){
   const path=new CatmullRomCurve3(points,false,'centripetal');
   const result={...limb,pts:[],radii:[],rootlet:small};
   for(let i=0;i<=steps;i++){
     const t=i/steps,span=t*(widths.length-1),k=min(floor(span),widths.length-2);
     const u=span-k,v=u*u*(3-2*u),p=path.getPoint(t);
     const w=mix(widths[k],widths[k+1],mix(u,v,.46));
     // The embedded heel is broad. It flattens toward the lateral roots.
     result.pts.push(p);
     result.radii.push(w*(1+.043*sin(t*10+flute)+.024*cos(t*17+phase)))
   }
   return result
 }
 const p=pts[2].clone().lerp(pts[1],.36),a=Math.atan2(p.z,p.x)+(phase>.5?1:-1)*(.522+.432*phase);
 const d=pts[1].distanceTo(pts[3])*.735;
 const q=extend(p,a,d*.39,-.0052),end=extend(q,a+.33*sin(flute),d*.79,-.018);
 const toe=extend(end,a-.28,d*.27,-.011);
 const w=radii[2];
 return [sweep(pts,radii,12,false),sweep([p,q,end,toe],[w*.526,w*.409,w*.217,.00021],7,true)]
}
// Split the bark at its U seam, never between longitudinal stations. Parallel
// transport of the tangent frame avoids twisting the grain at each fork.
function tessellate(tree,high){
 const {id,kind,wood,tips}=tree,small=kind===5,rand=seed(59420+id*17);
 const position=[],normal=[],uv=[],color=[],index=[];
 function vertex(p,n,coord,c){
   position.push(...p.toArray());normal.push(...n.toArray());uv.push(...coord);
   color.push(...c);return position.length/3-1
 }
 const loft=(a,b,c,d)=>index.push(a,b,d,d,b,c);
 const shoulders=wood.filter(l=>l.order===4).map(l=>{
   const p=l.pts[1],n=V(p.x,0,p.z).normalize();
   return {n,height:l.pts[0].y,power:.24+.195*l.phase}
 });
 const skeleton=high?wood.flatMap(l=>l.order===4?rootSections(l):[l]):wood;
 for(const {pts,radii,order,light,phase,flute,dead,rootlet} of skeleton){
   if(!high&&order===4)continue;
   if(!high&&order===3&&kind!==4&&kind!==6){
     // Keep the connection to every spray on intermediate trees.
     const u=pts[0],e=pts.at(-1),n=e.clone().sub(u).normalize();
     let N=V().crossVectors(n,Y).normalize();
     const c=[.43,.441,.41],j=vertex(u.clone().addScaledVector(N,-radii[0]),Y,[phase,.32],c);
     vertex(u.clone().addScaledVector(N,radii[0]),Y,[phase+.037,.32],c);vertex(e,Y,[phase+.018,.66],c);
     index.push(j,j+1,j+2);continue
   }
   const sides=(high?[small?16:32,9,6,3,rootlet?7:12]:[8,4,3,3,3])[order],start=position.length/3;
   const rings=pts.map((_,i)=>i).filter(i=>high&&(order!==3||i!==2)||i===0||i===pts.length-1||order===0&&i%2===0||order===1&&i%2===1);
   let east=V(1,0,.741).normalize(),v=phase;
   const repeat=max(1,round(tau*radii[order===0?5:0]*(small?4:17)));
   for(let m=0;m<rings.length;m++){
     const j=rings[m],a=max(0,j-1),b=min(j+1,pts.length-1);
     const vec=pts[b].clone().sub(pts[a]),run=vec.length();
     const axis=vec.normalize();
     east.addScaledVector(axis,-east.dot(axis)).normalize();
     const north=V().crossVectors(axis,east).normalize();
     if(m)v+=pts[j].distanceTo(pts[rings[m-1]])*(small?4:kind===6?16:order===0?8.1:11);
     for(let k=0;k<=sides;k++){
       const t=k/sides,theta=t*tau;
       const root=order===0?pow(1-clamp(pts[j].y/.161),1.39):0;
       const radial=east.clone().multiplyScalar(cos(theta)).addScaledVector(north,sin(theta));
       const groove=.052*sin(3*theta+flute+j*.261)+.035*sin(5*theta-flute+j*.09);
       const taper=(radii[b]-radii[a])/run;
       let heel=.224*cos(6*theta+flute+j*.14)*root;
       if(high&&root&&shoulders.length){
         // Continue the bark of each major root up the trunk. Varying
         // angular widths and heights avoid an evenly spaced star pattern.
         heel=.046*root*cos(5*theta+flute+j*.14);
         for(const s of shoulders){
           const v=clamp(1-max(0,pts[j].y)/(.057+1.1*s.height));
           heel=max(heel,s.power*v*v*Math.exp((radial.dot(s.n)-1)*(34-15*v)))
         }
       }
       const p=pts[j].clone().addScaledVector(radial,radii[j]*(1+groove+heel));
       const n=radial.clone().addScaledVector(axis,-taper).normalize();
       const l=light*(1-.235*root)*(order===2?.846:order>=3?.723:1)*(dead?1.27:1)*(.89+.08*sin(theta*4+phase)+.12*clamp(p.y));
       const f=vertex(p,n,[repeat*t+phase+.19*sin(v*1.753+flute),v+.038*sin(4*theta+flute)],dead?[l,l*.961,l*.951]:[l*.858,l*.913,l]);
       if(m&&k)loft(f-sides-2,f-sides-1,f,f-1)
     }
   }
   if(high&&(order===4||order===0&&!small)){
     // Differentiate the actual swept shape across and along the grain.
     // Wrap around the duplicated UV seam and use the same normal on it.
     const at=(j,k)=>V().fromArray(position,3*(start+j*(sides+1)+(k+sides)%sides));
     for(let j=0;j<rings.length;j++)for(let k=0;k<=sides;k++){
       const tangent=at(j,k+1).sub(at(j,k-1));
       const along=at(min(j+1,rings.length-1),k).sub(at(max(0,j-1),k));
       const idx=3*(start+j*(sides+1)+k),reference=V().fromArray(normal,idx);
       const n=tangent.cross(along).normalize();
       if(n.dot(reference)<0)n.negate();
       reference.lerp(n,order===4?.744:.879).normalize().toArray(normal,idx)
     }
   }
   if(high){
     const pivot=position.length/3-sides-1;
     for(let i=1;i<sides-1;i++)index.push(pivot,pivot+i,pivot+i+1)
   }
 }
 const split=index.length;
 for(const {p,az,elev,len,width,tile,bow,lit,twist,mirror,fold} of tips){
   const palm=tile===11,pine=kind===2||kind===3;
   const dir=project(az,elev),side=V(-sin(az),0,cos(az)).applyAxisAngle(dir,twist);
   const across=V().crossVectors(side,dir).normalize();
   const rows=palm?(high?9:5):2,columns=high?2:1;
   // Bent, twisted shoots. Their normals wrap the local volume of foliage
   // instead of the plane of the cutout. The tip interpolates into skylight.
   const stationAt=(t,f)=>{
     const P=p.clone().addScaledVector(dir,(t-.04)*len);
     P.y+=4*t*(1-t)*bow;
     P.addScaledVector(side.clone().applyAxisAngle(dir,(t-.31)*twist*.71),width*f);
     P.y-=2*abs(f)*fold*width;
     // Put a transverse fold into each compound spray to break its profile
     // when it is nearly edge-on to the driver's eye.
     P.addScaledVector(across,fold*width*(.69-2.17*f*f)*(t-.32));
     return P
   };
   const root=V(p.x,p.y-(small?.47:pine?.65:.67),p.z);
   const normalRoot=root.normalize().multiplyScalar(.48).addScaledVector(Y,.58);
   for(let v=0;v<=rows;v++){
     const t=v/rows;
     const out=side.clone().applyAxisAngle(dir,(t-.31)*twist*.4);
     for(let u=0;u<=columns;u++){
       const f=u/columns-.5;
       const P=stationAt(t,f);
       const N=normalRoot.clone().addScaledVector(out,f*.838).addScaledVector(across,palm?.63:.138)
                      .addScaledVector(dir,(t-.276)*.48).addScaledVector(Y,(t-.31)*.349);
       if(palm)N.y=.884-.42*t;
       N.normalize();
       const l=lit*(.514+t*.726)*(small?.854:pine?.843:.877)*(.95+.08*mirror*f);
       const c=kind===3?[.961*l,1.026*l,1.14*l]:[l,l,l];
       const uv=[((tile%4)+.5+.99*mirror*f)/4,1-((tile>>2)+.995-.99*t)/4];
       const j=vertex(P,N,uv,c);
       if(u&&v)loft(j-columns-2,j-columns-1,j,j-1)
     }
   }
   if(high&&!palm){
     // Independent terminal blades unfurl in a third direction at the tips.
     // Unlike the broader sprays these have real convex midribs and curved
     // edges, with a UV footprint cut from one individual scanned leaf.
     const kindIndex=pine?3:tile===4||tile===5||tile===14?2:tile===1||tile===3||tile===13?1:0;
     const top=stationAt(.869,.0);
     const leafLen=(small?.039:pine?.018:.0077)*rand(.727,1.34);
     const leafCount=pine?2:small?4:3;
     for(let k=0;k<leafCount;k++){
       const theta=az+rand(-.474,.474)+(k===0?0:k%2?1:-1)*rand(.65,1.76);
       const angle=elev+rand(-.732,.461);
       const l=leafLen*rand(.836,1.458);
       const w=l*[.422,.656,.249,.889][kindIndex]*rand(.86,1.113);
       const v=project(theta,angle),h=V(-sin(theta),0,cos(theta)).applyAxisAngle(v,rand(-1.21,1.21));
       const N=V().crossVectors(h,v).normalize();
       if(N.y<0)N.negate();
       const root=top.clone().addScaledVector(dir,-k*leafLen*.207),luma=lit*rand(.883,1.52);
       for(let y=0;y<=1;y++)for(let x=0;x<3;x++){
         const q=root.clone().addScaledVector(h,(x-1)*.5*w).addScaledVector(v,l*(y-.056));
         q.y+=w*(x===1?.168:-.045)-y*y*l*.18;
         const n=N.clone().multiplyScalar(.41).addScaledVector(h,(x-1)*.25).addScaledVector(normalRoot,.52).normalize();
         const u=(kindIndex+.055+x*.445)/4;
         const j=vertex(q,n,[.75+u/4,.25-(.475-.465*y)/4],[luma*.96,luma,luma*.95]);
         if(x&&y)loft(j-4,j-3,j,j-1)
       }
     }
   }
 }
 return {position,normal,uv,color,index,split}
}
module.exports={grow,tessellate,species,names};
