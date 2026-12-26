/* Project individual scans on secondary and tertiary shoots. Positions are
   fractions of the frond tile, (0.5,0.96) is the binding to the woody twig.
   Every leaf carries independent pitch/roll plus the scanned normal. */
'use strict';
const {scan,raw,encode,bleed,seed}=require('./scans.cjs'),sharp=require('sharp');

const {sin,cos,PI,abs,hypot,floor,ceil,min,max,round}=Math;
const S=1120,outSize=768;
const byte=x=>max(0,min(255,round(x)));
function plate(k,library){
 const rand=seed(72849+k*2031),pick=l=>l[floor(rand(0,l.length))];
 const pixels=Buffer.alloc(S*S*4),normals=Buffer.alloc(S*S*3);
 for(let i=0;i<S*S;i++){normals[3*i]=normals[3*i+1]=128;normals[3*i+2]=255}
 const alpine=k>=8&&k<=10,palm=k===11,bush=k>=12;
 const gold=[1,5,13].includes(k);
 const tilt=gold?[1.116,.966,.77]:k===4||k===10?[.96,.963,1.04]:[.95,1.,1.025];
 const luminance=alpine?[.908,1.09,.99]:[.915,1.066,.951];
 // Each crop is a botanical cutting, with its stem at the lower centre.
 // The source sheets also contain twigs facing east and isolated grass tufts.
 function stamp(which,x,y,a,L,W,exposure=1){
   const [name,left,top,right,bottom,invert=false]=which;
   const source=library[name],rot=typeof invert==='number'?invert:0;
   let dx=sin(a),dy=-cos(a);
   const ex=x+dx*L,ey=y+dy*L;
   const xspan=abs(dy)*W*.5,yspan=abs(dx)*W*.5;
   const x0=max(0,floor((min(x,ex)-xspan)*S)),x1=min(S-1,ceil((max(x,ex)+xspan)*S));
   const y0=max(0,floor((min(y,ey)-yspan)*S)),y1=min(S-1,ceil((max(y,ey)+yspan)*S));
   const f=rand()<.5?-1:1,front=rand(-.56,.56),bend=rand(-.42,.42);
   const skew=rand(-.21,.21),red=rand(.87,1.12)*tilt[0],blue=rand(.85,1.13)*tilt[2];
   const {color,alpha,normal}=source;
   for(let iy=y0;iy<=y1;iy++){
     for(let ix=x0;ix<=x1;ix++){
       const X=(ix+.5)/S-x,Y=(iy+.5)/S-y;
       const v=(dx*X+dy*Y)/L;
       if(v<0||v>=1)continue;
       const u=.5+f*(-dy*X+dx*Y)/W;
       if(u<0||u>=1)continue;
       const px=rot===1?v:u,py=rot===1?u:1-v;
       const j=floor((left+px*(right-left))*1024/440)+1024*floor((top+py*(bottom-top))*1024/440);
       if(alpha[j]<118)continue;
       const t=3*j,i=iy*S+ix;
       const nx=(normal[t]-128)/127,ny=(normal[t+1]-128)/127;
       const U=f*((rot===1?-ny:nx)*.64+bend+.53*(u-.5));
       const V=(rot===1?nx:ny)*.64+front+.34*(v-.5);
       const hx=-dy*U+dx*V,hy=-dx*U-dy*V;
       const scale=127/hypot(hx,hy,1);
       normals[3*i]=byte(128+hx*scale);normals[3*i+1]=byte(128+hy*scale);normals[3*i+2]=byte(128+scale);
       const b=exposure*(.93+.13*v+skew*(u-.5))*(.95+.12*hy-.125*hx);
       // Separate leaf cast and size from luminosity. A dark scan in shade
       // still reads as vegetation in the wet evening light.
       const g=max(22,color[t+1]),l=(g*.61+43)*b;
       const r=min(1.04,max(.55,color[t]/g*.84+.018));
       const bl=min(.78,max(.215,color[t+2]/g*.63+.153));
       pixels[i*4]=byte(l*(.155+.845*r*red*luminance[0]));
       pixels[i*4+1]=byte(l*tilt[1]*luminance[1]);
       pixels[i*4+2]=byte(l*(.115+.86*bl*blue*luminance[2]));
       pixels[i*4+3]=255
     }
   }
 }
 function stem(x,y,z,t,width,light=1){
   const L=hypot(z-x,t-y),n=ceil(S*L*1.7);
   for(let j=0;j<=n;j++){
     const v=j/n,cx=round((x+v*(z-x))*S),cy=round((y+v*(t-y))*S);
     const R=max(.64,width*S*(1-.45*v));
     for(let dy=-ceil(R);dy<=R;dy++)for(let dx=-ceil(R);dx<=R;dx++){
       if(dx*dx+dy*dy>R*R||cx+dx<0||cy+dy<0||cx+dx>=S||cy+dy>=S)continue;
       const i=(cy+dy)*S+cx+dx;
       const lum=light*(1-.31*dx/R+.2*v);
       pixels[4*i]=byte(lum*63);pixels[4*i+1]=byte(lum*53);
       pixels[4*i+2]=byte(lum*32);pixels[4*i+3]=255;
       normals[3*i]=byte(128+90*dx/R);normals[3*i+1]=128;normals[3*i+2]=byte(255-51*abs(dx/R))
     }
   }
 }
 function limb(x,y,z,t,width,b,light){
   const control=[.5*(x+z)+b*(t-y),.5*(y+t)-b*(z-x)];
   function locate(v){
     return [x*(1-v)**2+2*(1-v)*v*control[0]+z*v*v,y*(1-v)**2+2*(1-v)*v*control[1]+t*v*v]
   }
   for(let i=0;i<5;i++)stem(...locate(i/5),...locate((i+1)/5),width*(1-.149*i),light);
   return locate
 }
 const broad=[['fig',5,8,67,179],['fig',70,8,151,174],['fig',227,15,288,164],['fig',302,6,361,184],['fig',91,250,158,438]];
 const serrate=[['lime',193,1,304,152],['lime',325,55,389,153],['lime',89,180,207,343],['lime',311,173,412,332]];
 const blade=[['gum',72,132,136,362],['gum',227,147,276,359],['gum',300,180,353,365],['gum',370,10,400,155]];
 const feather=[['purple',134,7,439,211,1]];
 const fir=[['fir',80,18,190,140],['fir',286,16,415,164],['fir',137,179,282,344],['fir',217,113,274,174]];
 const grass=[['grass',86,328,214,389],['grass',258,329,360,377],['grass',111,391,217,435],['grass',257,389,342,438]];
 if(palm){
   const ridge=limb(.50,.963,.5,.045,.013,.052,1.4);
   for(let j=0;j<64;j++){
     const v=.029+j*.0151,pt=ridge(v);
     for(let s of [-1,1]){
       const a=s*rand(1.15,1.84)*(1-.59*v**3);
       const L=(.441-.36*v**2)*rand(.75,1.07)*min(1,.36+v*7);
       stamp(pick(blade),...pt,a,L,rand(.012,.027),rand(.75,1.41))
     }
   }
 }else if(k===15){
   // Upper half is a blade atlas for true 3D shoots. The lower half
   // carries two airy tufts with no repeated solid mass at their bases.
   for(const [i,item] of [broad[1],serrate[1],blade[1],fir[0]].entries()){
     stamp(item,(i+.5)*.25,.471,0,.448,.209,1.077)
   }
   stamp(grass[0],.255,.991,0,.446,.467,1.42);
   stamp(grass[3],.75,.991,0,.443,.47,1.57);
 }else{
   const branch=limb(.5,.961,rand(.356,.611),.143,.008,rand(-.145,.145),.97);
   const cuts=alpine?fir:k===4||k===5||k===14?blade:k===6?feather:k===1||k===3||k===13?serrate:broad;
   const euc=cuts===blade,jaca=cuts===feather;
   const n=alpine?16:jaca?12:bush?12:17;
   const limbs=[];
   for(let j=0;j<n;j++){
     const sign=j%2?1:-1,v=(.095+.79*j/n)+rand(-.026,.026);
     const [x,y]=branch(v);
     const radius=(alpine?.401:.371)*(1-.77*v**2)*rand(.54,1.14);
     const x1=max(.119,min(.881,x+sign*radius));
     const y1=max(.142,y-rand(.054,.31)*(1-.48*v)+(euc?.062:0));
     const place=limb(x,y,x1,y1,rand(.0029,.0057),rand(-.22,.19),rand(.67,1.12));
     limbs.push({place,sign,v,brightness:rand(.673,1.15)+v*.183,order:rand()})
   }
   for(const {place,sign,v,brightness} of limbs.sort((a,b)=>a.order-b.order)){
     const n=alpine?7:jaca?4:bush?6:8;
     for(let j=0;j<n;j++){
       const off=j%2?1:-1;
       const u=.185+.78*(j+rand(-.29,.21))/n;
       const [x,y]=place(u),[ax,ay]=place(u+.09);
       const theta=Math.atan2(ax-x,y-ay)+off*rand(.51,1.36);
       const length=rand(.045,.144);
       const ex=min(.904,max(.094,x+sin(theta)*length));
       const ey=min(.866,max(.098,y-cos(theta)*length));
       const shoot=limb(x,y,ex,ey,rand(.00087,.0021),rand(-.24,.26),brightness);
       const count=alpine||jaca?2:bush?7:8;
       const glow=brightness*rand(.79,1.065);
       for(let i=0;i<count;i++){
         const point=shoot((i+1)/count),facing=i%2?1:-1;
         const late=i===count-1;
         const len=rand(.75,1.26)*(jaca?.176:alpine?.124:bush?.085:euc?.091:k===1||k===3?.044:.051);
         let a=theta+(late?rand(-.24,.24):facing*rand(.56,1.51));
         if(euc&&rand()<.54)a+=sign*rand(.26,1.19);
         const w=len*rand(.55,1.12)*(alpine?.93:cuts===serrate?.69:jaca?.57:euc?.21:.461);
         // Keep terminal leaves in the same cell, even for low, arching sprays.
         const edge=min(1,(min(point[0],1-point[0])-.017)/(abs(sin(a))*len+abs(cos(a))*w*.5),
                      ((cos(a)>0?point[1]:1-point[1])-.017)/(abs(cos(a))*len+abs(sin(a))*w*.5));
         if(edge>.15)stamp(pick(cuts),...point,a,len*edge,w*edge,glow*rand(.81,1.26)*(1.12-.25*point[1]))
       }
     }
   }
   stamp(pick(cuts),...branch(.999),rand(-.34,.36),.087,.043,1.23)
 }
 return {pixels,normals}
}
async function sprigs(){
 const lib={};
 for(const [key,name] of Object.entries({fig:'island_tree_01',lime:'shrub_01',gum:'shrub_02',fir:'fir_tree_01',purple:'jacaranda_tree',grass:'grass_medium_01'}))
   lib[key]=await scan(name);
 const dim=outSize*4,leaves=Buffer.alloc(dim*dim*4),relief=Buffer.alloc(dim*dim*3);
 for(let k=0;k<16;k++){
   const {pixels,normals}=plate(k,lib);
   const resize=(b,c)=>sharp(b,raw(S,S,c)).resize(outSize,outSize).raw().toBuffer();
   const [a,b]=await Promise.all([resize(pixels,4),resize(normals,3)]);
   bleed(a,outSize,outSize,b,11);
   let coverage=0;
   for(let i=0;i<outSize*outSize;i++)coverage+=Number(a[4*i+3]>=102);
   console.log('Spray',k,'foliage',Math.round(coverage/(outSize*outSize)*100)+'%');
   for(let y=0;y<outSize;y++){
     const start=outSize*(k%4)+dim*((k>>2)*outSize+y);
     a.copy(leaves,start*4,y*outSize*4,(y+1)*outSize*4);
     b.copy(relief,start*3,y*outSize*3,(y+1)*outSize*3)
   }
 }
 await Promise.all([encode('sprays',leaves,dim,dim,4,92),encode('spraysN',relief,dim,dim,3,91,2048)])
}
module.exports={sprigs};
if(require.main===module)sprigs().catch(e=>{console.error(e);process.exitCode=1})
