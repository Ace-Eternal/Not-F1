// Logistics on the infield side of the pit building. Each of the twelve
// teams has two adjacent garages, a transporter and an equipment awning.
function buildDepot(kit,official){
 const {site,pi,al,linen,black,red,blue,green,ochre,iron,metal,enamel,damper,pane,cement,lamp}=kit;
 const rngTeam=rng(1997186),pick=xs=>xs[Math.floor(rngTeam()*xs.length)];
 const names=['aurora','vento','serra','vale','track','radio','visita','camper','cafe'];
 const colors=[0xf5ad21,0x13545b,0xb73028,0x21433c,0x213b77,0x325078,0x4a587c,0xcc7649,0x724532];
 const base=site('Parque / pátio',0,0,0,0,646);
 const {box,hoop,beam,sign,flag}=base;
 const slab=new THREE.MeshStandardMaterial({map:scans.asphalt,roughness:.74,vertexColors:true});
 slab.name='Asphalt / hauler compound';
 box(57.2,-.229,-19.5,65.2,.466,203,0xd7c9b2,slab);
 for(const x of [27.8,61.43,70.22,87.77])box(x,.015,-26,.118,.012,182.44,0xe3dbaa);
 for(let k=0;k<24;k++)box(65.8,.021,60.5-k*7.62,.137,.011,3.86,ochre);
 for(const z of [-110,-38,36,74])for(let k=0;k<=10;k++)
    box(62.56+.659*k,.034,z,.312,.011,2.334,linen);
 for(const z of [-117,79])box(57.3,.105,z,61.4,.331,.462,0xb5ae9a,cement);
 // Removable fence panels and the banks of floodlights along the retaining wall.
 box(89.08,.399,-19.31,.65,1.195,199.19,0x948d7f,cement);
 for(let i=0;i<=46;i++){
   const z=79-i*4.29;
   hoop(89,1.87,z,.116,2.47,iron);
   if(i%6!==4)continue;
   hoop(88.24,5.77,z,.25,11.49,al);
   box(88.24,11.37,z,.37,.33,4.39,iron,metal);
   for(const t of [-1.66,-.57,.57,1.66]){
     box(88.154,11.63,z+t,.664,.872,1.052,iron,metal,0,0,.493);
     box(87.851,11.47,z+t,.048,.776,.942,0xfff3ca,lamp,0,0,.493)
   }
 }
 for(const y of [1.572,2.863])box(89,y,-19.54,.094,.085,197.33,al,metal);
 for(let i=0;i<24;i++){
   const z=43-6.23*(i+.5);
   const shade=colors[(i>>1)%colors.length];
   box(25.83,1.683,z,.152,3.583,5.737,0xa9aaa0,cement);
   box(25.972,1.584,z,.176,3.173,4.891,0x71777a,metal);
   box(26.062,3.493,z,.134,.506,5.85,shade);
   for(let k=0;k<6;k++)box(26.089,.374+.427*k,z,.082,.056,4.892,0x475051,metal);
   for(let k=0;k<4;k++){
      const edge=z+1.5*k-2.25;
      box(26.02,5.915,edge,.179,2.294,1.407,k===1?0x384b50:0x5c7374,pane);
      box(26.109,6.085,edge,.085,.067,1.508,linen)
   }
   box(25.735,4.167,z,3.19,.193,6.191,0xbfbdaa,metal);
   if(i%2)continue;
   box(21.718,7.892,z,3.006,.641,2.714,iron,metal);
   for(const d of [-.772,.772]){
     hoop(21.64+d,8.221,z,1.158,.104,black,metal);
     hoop(21.64+d,8.279,z,.448,.093,al,metal)
   }
 }
 const contacts=[],shade=(x,z,w,d)=>contacts.push([x,z,w,d]);
 function tyres(b,x,z,rr,side,axis=2){
   const {hoop}=b;
   const center=rr+.013,sign=Math.sign(side);
   hoop(x,center,z+side,rr*2,.324,0x15171b,damper,axis,true);
   hoop(x,center,z+side+sign*.157,rr*1.171,.062,al,metal,axis,true);
   hoop(x,center,z+side+sign*.213,rr*.456,.114,iron,metal,axis)
 }
 for(let team=0;team<12;team++){
   const z=43-(team+.5)*12.46,stamp=team%colors.length,paint=colors[stamp],logo=names[stamp];
   // Bay separators, clearance stripes and rolling tool chests.
   for(const d of [-5.952,5.952])box(48.77,.015,z+d,22.86,.017,.119,linen);
   box(60.216,.014,z,.127,.016,11.153,ochre);
   flag(38.52,.018,z-4.98,6.571,2.289,-.63);
   const tz=z-2.326;
   shade(49,tz,18.382,2.649);
   box(47.135,2.477,tz,13.73,3.198,2.59,paint);
   box(47.135,4.094,tz,13.852,.131,2.7,linen,metal);
   box(48.909,.826,tz,16.591,.396,2.034,black,damper);
   box(55.462,.622,tz,4.177,.866,2.421,black,damper);
   box(56.481,2.196,tz,2.67,2.691,2.504,paint);
   box(56.481,2.816,tz,2.724,.957,2.534,0x2e4149,pane);
   box(56.481,3.559,tz,2.827,.216,2.586,linen);
   box(55.435,3.775,tz,.907,.547,2.497,paint);
   box(57.844,1.623,tz,.074,.816,1.69,0x292c2b);
   for(let k=0;k<3;k++)box(57.89,1.359+k*.272,tz,.062,.061,1.603,al,metal);
   box(57.74,.726,tz,.541,.293,2.536,al,metal);
   for(const s of [-1,1]){
     const az=tz+s*1.324;
     box(47.156,1.289,az,13.774,.283,.067,0xedeade);
     box(47.156,3.922,az,13.742,.064,.084,al,metal);
     sign(logo,46.912,2.649,az+s*.018,7.965,1.688,s<0?pi:0);
     for(const x of [40.298,41.02,52.113,53.958])box(x,2.459,az,.086,3.104,.083,al,metal);
     box(57.916,1.147,tz+s*.993,.241,.281,.471,0xffebc0,lamp);
     box(40.183,.991,tz+s*1.044,.188,.234,.343,red);
     box(57.216,2.696,tz+s*1.526,.214,.431,.182,black);
     beam([57.069,3.257,tz+s*1.149],[57.211,2.882,tz+s*1.534],.047,iron);
     for(const x of [42.664,43.841,45.018,54.149,56.638])tyres(base,x,tz,.529,s*1.124)
   }
   box(40.2,2.476,tz,.217,2.937,2.394,0x9b9c99,metal);
   for(const d of [-.823,.823])box(40.064,2.467,tz+d,.127,2.868,.062,al,metal);
   const dz=z+2.733;
   for(const signX of [-1,1]){
     box(45.982,3.244,dz+signX*1.34,12.44,.128,2.78,team%2===0?linen:paint,undefined,0,.195*signX);
     box(45.982,2.86,dz+signX*2.68,12.49,.382,.061,paint);
     for(const x of [39.966,45.901,52.007])hoop(x,1.472,dz+signX*2.429,.095,2.944,al)
   }
   for(const x of [39.834,52.201]){
      box(x,2.861,dz,.081,.497,5.283,paint);
      const side=x>45?1:-1;
      sign(logo,x+side*.048,2.861,dz,4.95,.463,side*pi*.5);
      for(const d of [-1,1])beam([x,2.837,dz+2.429*d],[x,3.477,dz],.073,al,metal)
   }
   shade(45.98,dz,13.176,5.99);
   for(let i=0;i<3;i++){
     const x=41.088+i*1.682;
     box(x,.539,dz,1.274,.947,.792,i===2?red:iron,metal);
     box(x,1.021,dz,1.309,.055,.806,al,metal);
     for(let j=0;j<4;j++)box(x,.289+j*.18,dz+.414,1.04,.024,.049,al);
     for(const side of [-1,1])for(const dir of [-1,1]){
       hoop(x+side*.523,.085,dz+dir*.299,.159,.085,black,damper,1);
       box(x+side*.523,.142,dz+dir*.299,.098,.105,.093,al,metal)
     }
   }
   for(let j=0;j<3;j++)for(let k=0;k<4;k++)
     hoop(48.55+j*.794,.175+k*.327,dz+.827,.702,.321,black,damper);
   if(team%3!==2)official(base,46.318,.011,dz-1.046,paint);
   if(team%3===2){
     const cz=dz-.62;
     official(base,48.82,.011,cz,linen,true);
     box(48.82,.493,cz,.494,.074,.441,blue);
     box(48.82,.831,cz-.212,.494,.634,.058,blue);
     for(const x of [-1,1])for(const side of [-1,1])hoop(48.82+x*.199,.253,cz+.161*side,.034,.498,al,metal)
   }
   // Double-height team facilities have a glazed, shaded lounge upstairs.
   const px=78.114;
   shade(px,z,13.523,11.589);
   box(px,1.472,z,12.11,2.938,10.724,0xd9d5bf);
   box(px,3.065,z,12.74,.361,11.022,paint);
   box(px+.32,4.457,z,10.74,2.602,10.492,0x3d5154,pane);
   box(px,5.864,z,12.735,.272,11.642,linen);
   box(px,5.76,z+5.616,12.512,.472,.179,paint);
   for(const u of [-1,1]){
     box(px,.914,z+u*5.426,10.518,1.406,.168,0x4c5a5a,pane);
     for(let j=-2;j<=2;j++)box(px+j*2.552,4.479,z+u*5.289,.211,2.596,.205,al,metal)
   }
   box(px-6.134,1.321,z,.281,2.492,3.891,0x35414a,pane);
   sign(logo,px-6.426,4.447,z,8.833,1.828,-pi/2);
   box(px-6.37,4.46,z,.073,1.967,8.913,paint);
   box(px+1.667,6.235,z,2.037,.729,2.411,al,metal)
 }
 // Gated access from the pit-lane perimeter, with marked staff parking.
 box(20.2,-.122,66.112,9.45,.257,9.85,0xdacdbb,slab);
 box(23.21,1.639,58.763,3.754,3.28,3.765,linen,cement);
 box(23.21,2.134,58.763,3.828,1.327,3.868,0x335460,pane);
 box(23.21,3.273,58.763,4.324,.34,4.343,green,metal);
 box(23.47,3.964,58.763,3.562,1.044,.289,iron);
 sign('pessoal',23.47,3.964,58.937,3.49,1.008);
 flag(21.79,3.379,59.44,5.19,2.051,.26);
 for(const s of [-1,1]){
   const z=66.12+4.162*s;
   box(25.072,.673,z,.592,1.329,.573,ochre);
   box(25.072,1.079,z-s*2.01,.153,.135,4.036,linen);
   for(let k=0;k<6;k++)box(25.072,1.079,z-s*(.569+k*.611),.16,.146,.321,red)
 }
 official(base,24.66,.028,61.171,blue);
 for(let i=0;i<10;i++)box(26.623,.03,62.693+i*.753,1.831,.012,.34,linen);
 for(let i=0;i<19;i++)for(const z of [49.386,56.406,74.93]){
   const x=32.231+i*2.835;
   if(x>60&&x<72)continue;
   box(x-1.373,.024,z,.103,.011,5.683,linen);
   if(rngTeam()<.178)continue;
   const paint=pick([0x90342f,0xf5efe1,0x3f6176,0x5b686b,0x384557,0xa09278,0x27605f]);
   shade(x,z,1.941,4.414);
   box(x,.647,z,1.811,.792,4.243,paint);
   box(x,1.142,z,1.649,.695,2.433,0x354b55,pane);
   box(x,1.464,z,1.742,.093,2.453,paint);
   for(const d of [-1,1]){
      for(const side of [-1,1]){
        hoop(x+side*.849,.342,z+d*1.342,.652,.241,black,damper,1);
        box(x+side*.632,.772,z+d*2.127,.354,.196,.126,d<0?linen:red)
      }
      box(x+.821*d,1.223,z,.168,.61,.169,paint)
   }
 }
 paddockShade(base.finish(),slab,contacts)
}
// This apron sits mostly outside the player's dynamic shadow frustum. Project
// the transporters, awnings and trailers onto it along the same sun vector.
// In Cycles the real objects cast shadows directly onto the textured slab.
function paddockShade(parent,slab,contacts){
 const draw=document.createElement('canvas');
 draw.width=768;draw.height=2048;
 const pen=draw.getContext('2d'),u=draw.width/66,v=draw.height/204;
 const dx=-sunDir.x/sunDir.y,dz=-sunDir.z/sunDir.y;
 pen.fillStyle='#000';pen.fillRect(0,0,draw.width,draw.height);pen.fillStyle='#f00';
 for(const obj of parent.children){
    if(!obj.isMesh||obj.material===slab)continue;
    const pos=obj.geometry.attributes.position.array,idx=obj.geometry.index.array;
    const px=new Float32Array(pos.length/3),py=new Float32Array(px.length);
    for(let j=0;j<px.length;j++){
       const h=pos[j*3+1];
       px[j]=(pos[j*3]-24+dx*h)*u;py[j]=(pos[j*3+2]+121+dz*h)*v
    }
    // Use one winding only so coincident backfaces cannot cancel a silhouette.
    pen.beginPath();
    for(let i=0;i<idx.length;i+=3){
       const a=idx[i],b=idx[i+1],c=idx[i+2];
       const det=(px[b]-px[a])*(py[c]-py[a])-(py[b]-py[a])*(px[c]-px[a]);
       if(det<.16||Math.max(pos[3*a+1],pos[3*b+1],pos[3*c+1])<.071)continue;
       pen.moveTo(px[a],py[a]);pen.lineTo(px[b],py[b]);pen.lineTo(px[c],py[c]);pen.closePath()
    }
    pen.fill()
 }
 const soft=document.createElement('canvas');soft.width=draw.width;soft.height=draw.height;
 const ctx=soft.getContext('2d');
 ctx.filter='blur(1.33px)';ctx.drawImage(draw,0,0);
 ctx.filter='none';
 ctx.globalCompositeOperation='lighter';
 for(const [x,z,w,d] of contacts){
   ctx.save();ctx.translate((x-24)*u,(z+121)*v);ctx.scale(w*.83*u,d*.91*v);
   const shade=ctx.createRadialGradient(0,0,0,0,0,1);
   shade.addColorStop(0,'#006900');shade.addColorStop(.48,'#005000');shade.addColorStop(1,'#000000');
   ctx.fillStyle=shade;ctx.fillRect(-1,-1,2,2);ctx.restore()
 }
 const map=new THREE.CanvasTexture(soft);
 map.name='Paddock / sun projection';map.flipY=false;
 slab.onBeforeCompile=shader=>{
    shader.uniforms.trailers={value:map};
    shader.vertexShader='varying vec2 apron;\n'+shader.vertexShader.replace('#include <begin_vertex>',
       '#include <begin_vertex>\napron=(position.xz+vec2(-24.,121.))/vec2(66.,204.);');
    shader.fragmentShader='uniform sampler2D trailers; varying vec2 apron;\n'+shader.fragmentShader.replace('#include <color_fragment>',
       '#include <color_fragment>\nvec2 yard=texture2D(trailers,apron).rg;diffuseColor.rgb*=(vec3(1.35)-vec3(.89,.801,.72)*yard.r)*(1.-.83*yard.g);')
 }
}
