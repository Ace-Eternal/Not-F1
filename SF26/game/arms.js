 const arms=redBull.data.arms,matrices=new Float32Array(arms.bones.length*12);
 function bindSleeve(rest){
   const table=new Float32Array(rest.length/3*5),stops=arms.bones,axis=arms.axis;
   for(let i=0,j=0;i<rest.length;i+=3,j+=5){
     const x=Math.abs(rest[i]),y=rest[i+1],z=rest[i+2];
     const u=(x-.152)*axis[0]+(y-.376)*axis[1]+(z+.585)*axis[2],edge=(-z-.585)/.255;
     const t=clamp((-z-.585)/.058,0,1),w=t*t*(3-2*t);
     const v=edge+w*(u-edge);
     let a=0;
     while(a<stops.length-2&&v>=stops[a+1])a++;
     const length=stops[a+1]-stops[a],f=clamp((v-stops[a])/length,0,1);
     const deriv=f>0&&f<1?(.27+4.38*f*(1-f))/length:0;
     table[j]=12*a;
     table[j+1]=f+.73*(f*f*(3-2*f)-f);
     table[j+2]=deriv*w*axis[0];
     table[j+3]=deriv*w*axis[1];
     table[j+4]=deriv*(w*axis[2]-(1-w)/.255-(u-edge)*6*t*(1-t)/.058)
   }
   return table
 }
 function suit(poseNodes=rig,wheel=rack){
   for(const side of [-1,1]){
     const sleeve=side<0?poseNodes.SleeveL:poseNodes.SleeveR;
     const v=clamp(-side*wheel.rotation.z*180/Math.PI/arms.step+arms.count,0,2*arms.count);
     const k=Math.min(v|0,arms.count*2-1),frac=v-k,das=0;
     const [[a,b],[c,d]]=arms.poses.map(bank=>[bank[k],bank[k+1]]);
     for(let i=0;i<matrices.length;i++){
       matrices[i]=mix(mix(a[i],b[i],frac),mix(c[i],d[i],frac),das)
     }
     const M=matrices;
     for(const mesh of sleeve.children){
       const {rest,normal:n,binding:B}=mesh.userData;
       const {position,normal}=mesh.geometry.attributes,p=position.array;
       for(let i=0,j=0;i<rest.length;i+=3,j+=5){
         const a=B[j],f=B[j+1],u=1-f,b=a+12;
         const x=rest[i]*side,y=rest[i+1],z=rest[i+2];
         const ax=M[a]*x+M[a+1]*y+M[a+2]*z+M[a+3],
               ay=M[a+4]*x+M[a+5]*y+M[a+6]*z+M[a+7],
               az=M[a+8]*x+M[a+9]*y+M[a+10]*z+M[a+11];
         const dx=M[b]*x+M[b+1]*y+M[b+2]*z+M[b+3]-ax,
               dy=M[b+4]*x+M[b+5]*y+M[b+6]*z+M[b+7]-ay,
               dz=M[b+8]*x+M[b+9]*y+M[b+10]*z+M[b+11]-az;
         p[i]=side*(ax+dx*f);p[i+1]=ay+dy*f;p[i+2]=az+dz*f;
         // J = interpolated rotation + (new delta) x (gradient of binding).
         // The cofactor matrix works directly on the original signed normals.
         const gx=B[j+2],gy=B[j+3],gz=B[j+4];
         const aa=u*M[a]+f*M[b]+dx*gx,ab=u*M[a+1]+f*M[b+1]+dx*gy,ac=u*M[a+2]+f*M[b+2]+dx*gz;
         const ba=u*M[a+4]+f*M[b+4]+dy*gx,bb=u*M[a+5]+f*M[b+5]+dy*gy,bc=u*M[a+6]+f*M[b+6]+dy*gz;
         const ca=u*M[a+8]+f*M[b+8]+dz*gx,cb=u*M[a+9]+f*M[b+9]+dz*gy,cc=u*M[a+10]+f*M[b+10]+dz*gz;
         const i0=n[i]*side,i1=n[i+1],i2=n[i+2];
         const nx=(bb*cc-bc*cb)*i0+(bc*ca-ba*cc)*i1+(ba*cb-bb*ca)*i2;
         const ny=(ac*cb-ab*cc)*i0+(aa*cc-ac*ca)*i1+(ab*ca-aa*cb)*i2;
         const nz=(ab*bc-ac*bb)*i0+(ba*ac-aa*bc)*i1+(aa*bb-ab*ba)*i2;
         const scale=1/Math.sqrt(Math.max(.00001,nx*nx+ny*ny+nz*nz));
         normal.setXYZ(i/3,nx*scale*side,ny*scale,nz*scale)
       }
       position.needsUpdate=normal.needsUpdate=true
     }
   }
 }
