/* A four-aspect orthographic depth bake of the full-detail trees. The rear
   four aspects use the reverse of these projections. No skyline photographs. */
'use strict';
const sharp=require('sharp'),path=require('node:path');
const {dest,raw,encode,bleed}=require('./scans.cjs');
const {min,max,ceil,floor,round,sqrt,cos,sin,PI}=Math;
const tile=384,W=8*tile,N=tile*2;
const textures=new Map();
async function sampler(id){
 if(!textures.has(id)){
   const {data,info}=await sharp(path.join(dest,id+'.webp')).ensureAlpha().raw().toBuffer({resolveWithObject:true});
   textures.set(id,{data,size:info.width})
 }
 return textures.get(id)
}
async function project(tree,theta){
 const {position:p,uv,normal:n,index:I,color:c,split}=tree.levels[0];
 const trunk=await sampler(tree.bark),leaves=await sampler('sprays');
 const f=cos(theta),s=sin(theta),v=new Float32Array(p.length),screen=new Float32Array(p.length);
 const rgba=Buffer.alloc(4*N*N),norm=Buffer.alloc(3*N*N);
 for(let j=0;j<N*N;j++){norm[3*j]=norm[3*j+1]=128;norm[3*j+2]=244}
 const z=new Float32Array(N*N).fill(-1.e7);
 for(let i=0;i<p.length;i+=3){
   screen[i]=N*(.5+(p[i]*f-p[i+2]*s)/1.68);
   screen[i+1]=N*(1-(p[i+1]+.113)/1.405);
   screen[i+2]=p[i]*s+p[i+2]*f;
   v[i]=n[i]*f-n[i+2]*s;v[i+1]=n[i+1];v[i+2]=n[i]*s+n[i+2]*f
 }
 for(let i=0;i<I.length;i+=3){
   const leaf=i>=split;
   const {data,size}=leaf?leaves:trunk;
   const a=I[i],b=I[i+1],d=I[i+2];
   const A=a*3,B=b*3,D=d*3;
   const ax=screen[A],ay=screen[A+1],bx=screen[B],by=screen[B+1],cx=screen[D],cy=screen[D+1];
   const dx=bx-ax,dy=by-ay,hx=cx-ax,hy=cy-ay,det=dx*hy-dy*hx;
   if(Math.abs(det)<.0001)continue;
   const l=max(1,ceil(min(ax,bx,cx)-.5)),r=min(N-2,floor(max(ax,bx,cx)-.5));
   const top=max(1,ceil(min(ay,by,cy)-.5)),bottom=min(N-2,floor(max(ay,by,cy)-.5));
   for(let y=top;y<=bottom;y++){
     const Y=y+.5-ay;
     for(let x=l;x<=r;x++){
       const X=x+.5-ax,h=(X*hy-Y*hx)/det,k=(Y*dx-X*dy)/det,g=1-h-k;
       if(h<0||k<0||g<0)continue;
       const key=x+y*N;
       const alt=screen[A+2]*g+screen[B+2]*h+screen[D+2]*k;
       if(z[key]>=alt)continue;
       const u=uv[2*a]*g+uv[2*b]*h+uv[2*d]*k;
       const t=1-(uv[2*a+1]*g+uv[2*b+1]*h+uv[2*d+1]*k);
       const src=4*(floor((u-floor(u))*size)+floor((t-floor(t))*size)*size);
       if(data[src+3]<100)continue;
       z[key]=alt;
       const brightness=(leaf?.92:.855)+max(0,alt)*.192+.092*min(1,1-y/N);
       rgba[key*4+3]=255;
       for(let j=0;j<3;j++){
         const factor=c[A+j]*g+c[B+j]*h+c[D+j]*k;
         rgba[key*4+j]=min(255,round(brightness*data[src+j]*sqrt(factor)));
         norm[key*3+j]=min(255,max(0,round(128+125*(v[A+j]*g+v[B+j]*h+v[D+j]*k))))
       }
     }
   }
 }
 // Occlusion around the bases of secondary branches survives the view change.
 for(let y=14;y<N-14;y++)for(let x=14;x<N-14;x++){
   const i=y*N+x;if(z[i]<-2)continue;
   let o=1;
   for(const offset of [4,-6,-4*N,6*N,-8*N+5,-11*N-12,14*N-6,9+7*N]){
     o-=.031*max(0,min(1,(z[i+offset]-z[i]-.006)*19))
   }
   for(let j=0;j<3;j++)rgba[i*4+j]=round(rgba[i*4+j]*o)
 }
 bleed(rgba,N,N,norm,3);
 const shrink=(src,ch)=>sharp(src,raw(N,N,ch)).resize(tile,tile).raw().toBuffer();
 return Promise.all([shrink(rgba,4),shrink(norm,3)])
}
async function viewtiles(trees){
 const bytes=Buffer.alloc(W*W*4),normal=Buffer.alloc(W*W*3);
 for(let id=0;id<trees.length;id++)for(let angle=0;angle<4;angle++){
   const n=4*id+angle;
   const [colour,gradient]=await project(trees[id],angle*PI/4);
   bleed(colour,tile,tile,gradient,6);
   for(let row=0;row<tile;row++){
     const p=W*(floor(n/8)*tile+row)+n%8*tile;
     colour.copy(bytes,4*p,4*row*tile,4*(row+1)*tile);
     gradient.copy(normal,3*p,3*row*tile,3*(row+1)*tile)
   }
 }
 await Promise.all([encode('woodland',bytes,W,W,4,90),encode('woodlandN',normal,W,W,3,88,1536)])
}
module.exports={viewtiles};
