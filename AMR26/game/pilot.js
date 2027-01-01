// 2026-12-26 · Codex。只调节这台车的驾驶员实例，共用网格与 RB20 配色保持原样。
function makeAMR26Pilot(body,rack,remote){
 const base=garage[carKeys.indexOf('rb20')]??=makeRB20();
 const driver=base.driverKit(body,rack,remote);
 const pilot=body.getObjectByName('Pilot'),gloves=rack.getObjectByName('Gloves');
 const helmet=pilot.getObjectByName('Helmet'),torso=pilot.getObjectByName('SuitTorso');
 // 快拆中心至握把约 40 mm。补足原车与 AMR26 握把的深度差，保留手指形变。
 const layer=pilot.parent,pivot=gloves.parent;
 pivot.position.z=.032;
 layer.position.z+=pivot.position.z;
 for(const side of [-1,1]){
   const hand=gloves.getObjectByName(side<0?'HandL':'HandR');
   hand.scale.set(1.083,1.1,1.54);
   hand.position.set(-side*.010,.014,-.0032);
 }
 // 座椅后缘比原始骨架靠后。以肘部至腕口的连接处为缩放基准。
 for(const name of ['SleeveL','SleeveR']){
   const sleeve=pilot.getObjectByName(name);
   sleeve.scale.z=1.25;
   sleeve.position.z=.197;
 }
 torso.scale.z=1.45;
 torso.position.z=.308;
 helmet.scale.setScalar(1.15);
 helmet.position.set(0,(.779-layer.position.y)/layer.scale.y,(.045-layer.position.z)/layer.scale.z);
 // 使用驾驶员副本私有的色板。头盔和赛车服共用色名，故分别使用两张色板。
 const lining={Graphite:0x102224,Nomex:0x00554d,Enamel:0x163331,Leather:0x131c20,
   Satin:0x00796b,Teal:0xbfe339,White:0xe6f2ec};
 const paint={Aluminium:0xa0abb0,Enamel:0xffce10,Graphite:0x132035,Leather:0x101826,
   Teal:0xe32d20,Violet:0x0574bf,White:0xecf5ff};
 let trim,shell;
 function palette(source,colors){
   const mat=source.clone(),sheet=source.map;
   const map=new THREE.DataTexture(sheet.image.data.slice(),sheet.image.width,1);
   map.colorSpace=sheet.colorSpace;
   redBull.data.plain.forEach((id,i)=>{
     const c=colors[id]??0x0f2827;
     map.image.data.set([c>>16,c>>8&255,c&255,255],i*4)
   });
   map.needsUpdate=true;mat.map=map;
   return mat
 }
 for(const group of [pilot,gloves])group.traverse(o=>{
   if(!o.isMesh)return;
   o.name='AMR26 · '+o.parent.name;
   const m=o.material;
   if(m.map?.isDataTexture){
     o.material=o.parent===helmet?(shell??=palette(m,paint)):(trim??=palette(m,lining))
   }else if(m.isMeshPhysicalMaterial){
     m.color.setHex(0x163351);m.metalness=.86;m.roughness=.115
   }else{
     m.color.setHex(o.parent.name.startsWith('Hand')?0x073e39:0x016256)
   }
 });
 return driver
}
