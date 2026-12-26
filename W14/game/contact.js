 const contact=tex(256,512,(c,w,h)=>{
   function patch(x,z,a,b,amount){
     c.save();c.translate(w/2+x*90,h/2+(z+.518)*74);c.scale(90*a,74*b);
     const shadow=c.createRadialGradient(0,0,.07,0,0,1);
     shadow.addColorStop(0,'rgba(0,0,0,'+amount+')');shadow.addColorStop(1,'rgba(0,0,0,0)');
     c.fillStyle=shadow;c.fillRect(-1,-1,2,2);c.restore()
   }
   patch(0,-.07,1.17,2.76,.88);patch(0,-1.925,.5,1.84,.54);patch(0,-2.91,1.14,.56,.68);
   for(const corner of Object.values(w14Wheels))patch(corner.center[0],corner.center[2],corner.halfwidth*1.98,.4,.96)
 });
 const ao=new T.Mesh(new T.PlaneGeometry(256/90,512/74),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-2}));
 ao.name='Ground contact';ao.rotation.x=-Math.PI/2;ao.position.set(0,.012,-.518);root.add(ao);
