// Use shared trackside meshes. The older V10 uses its own procedural
// suspension rig. Pool by model to bound allocations across race restarts.
const raceCars=(()=>{
 const models=new Map();
 let active=[],target;
 function attach(event){
   detach();
   const counts={};
   for(const entry of event.field){
     if(entry===event.me)continue;
     const key=entry.model,i=carKeys.indexOf(key),n=counts[key]||0;
     counts[key]=n+1;
     if(!models.has(key))models.set(key,[]);
     const pool=models.get(key);
     if(!pool[n]){
       if(key==='f97')pool[n]=factories[i]();
       else pool[n]=(garage[i]??=factories[i]()).opponent();
     }
     const model=pool[n];model.root.name='GP · '+gpDrivers[entry.driver][0];
     active.push({model,entry});scene.add(model.root)
   }
   if(!target){
     const map=tex(256,512,(g,w,h)=>{
       g.fillStyle='#22e6bd32';g.fillRect(0,0,w,h);
       g.strokeStyle='#68ffe0';g.lineWidth=10;
       g.strokeRect(6,6,w-12,h-12);
       g.fillStyle='#78ffde';
       for(let y of [42,86,402,446]){
         g.beginPath();g.moveTo(78,y+24);g.lineTo(128,y);g.lineTo(178,y+24);
         g.lineTo(178,y+38);g.lineTo(128,y+14);g.lineTo(78,y+38);g.fill()
       }
     });
     target=new THREE.Mesh(new THREE.PlaneGeometry(2.62,6.58),
       new THREE.MeshBasicMaterial({map,transparent:true,depthWrite:false,polygonOffset:true,
         polygonOffsetFactor:-3,polygonOffsetUnits:-4,toneMapped:false}));
     target.name='GP · grid guide';target.rotation.x=-Math.PI/2
   }
   target.position.set(event.me.slot.d,.026,-event.me.slot.s);scene.add(target)
 }
 function detach(){
   for(const {model} of active)scene.remove(model.root);
   active=[];if(target)scene.remove(target)
 }
 function update(dt){
   const {me,phase}=grandPrix;
   target.visible=!grandPrix.spectating&&phase==='formation'&&!me.parked&&me.s>trackLength-212;
   for(const {model,entry} of active){
     const p=entry.p,root=model.root;
     root.visible=Math.abs(relative(state.s-p.s))<445&&(!entry.finish||grandPrix.time-entry.finish<4);
     if(!root.visible)continue;
     root.position.set(p.x,p.y,p.z);
     root.rotation.set(p.slope,-p.yaw,p.bank,'YXZ');
     model.update(dt,p,clock)
   }
 }
 return {attach,detach,update}
})();
