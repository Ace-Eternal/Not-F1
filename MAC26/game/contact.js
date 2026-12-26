 // 轴距中点为游戏原点，四个接地点对应重建胎宽。
 const contact=tex(256,512,(c,w,h)=>{
   function patch(x,z,a,b,amount){
     c.save();c.translate(w/2+x*90,h/2+z*74);c.scale(90*a,74*b);
     const shadow=c.createRadialGradient(0,0,.07,0,0,1);
     shadow.addColorStop(0,'rgba(0,0,0,'+amount+')');shadow.addColorStop(1,'rgba(0,0,0,0)');
     c.fillStyle=shadow;c.fillRect(-1,-1,2,2);c.restore()
   }
   patch(0,.2,1.14,2.67,.88);patch(0,-1.6,.5,1.84,.54);patch(0,-2.54,1.14,.56,.68);
   for(const k of [-1,1])for(const j of [-1,1])patch((j<0?.772688:.734013)*k,1.700035*j,j<0?.35:.406,.4,.96)
 });
 const ao=new T.Mesh(new T.PlaneGeometry(256/90,512/74),new T.MeshBasicMaterial({map:contact,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-2}));
 ao.name='Ground contact';ao.rotation.x=-Math.PI/2;ao.position.y=.012;root.add(ao);
