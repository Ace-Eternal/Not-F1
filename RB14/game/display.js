// The PCU-8D's 480:272 aperture. Group values tightly so they remain legible
// in the driver's view. All indications are driven by this car's own state.
function rb14Display(key,remote=false){
 const c=document.createElement('canvas'),scale=remote?.25:.5;
 c.width=1024*scale;c.height=580*scale;
 const g=c.getContext('2d',{alpha:false});
 g.scale(scale,scale);
 const map=new THREE.CanvasTexture(c);
 map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;
 map.generateMipmaps=!remote;map.minFilter=remote?THREE.LinearFilter:THREE.LinearMipmapLinearFilter;
 map.anisotropy=remote?1:4;
 const mat=new THREE.MeshBasicMaterial({map,toneMapped:false,side:THREE.DoubleSide});
 mat.name='RB14 · '+(key==='rb14'?'VER 33':'RIC 3')+' · LCD';
 let last=-1,gear=-3;
 function draw(s,t){
   if(gear===s.gear&&t>=last&&t-last<(remote?.2:.04))return;
   gear=s.gear;last=t;
   paintRB14Panel(g,key,s);
   map.needsUpdate=true
 }
 return {mat,draw}
}
function paintRB14Panel(g,key,s){
 const white='#f5f8f8',yellow='#ffdd3d',green='#4dff91',blue='#55c6ff',red='#ff4648';
 const box=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)};
 function line(a,x,y,n,col=white,align='center',width=350){
   g.textBaseline='middle';g.textAlign=align;
   g.font='bold '+n+'px "Arial", sans-serif';g.fillStyle=col;g.fillText(a,x,y,width)
 }
 const ms=Math.max(0,Math.floor(1000*s.lapTime));
 const timer=Math.floor(ms/60000)+':'+String(Math.floor(ms/1000)%60).padStart(2,'0')+'.'+String(ms%1000).padStart(3,'0');
 const drs=s.drs>=.5?'OPEN':s.drsReady?'RDY':'OFF';
 const push=s.boost>85;
 const net=Math.round(s.boost-s.harvest);
 const pit=!!(s.pit?.lane||s.pit?.service);
 const gear=!s.started?'N':s.gear<0?'R':String(s.gear);
 box(0,0,1024,580,'#05080a');
 box(0,0,1024,67,'#10181f');
 line(key==='rb14'?'VER 33':'RIC 3',21,36,50,white,'left');
 line(pit?'PIT':!s.started?'GRID':s.drs>.5?'DRS':push?'OT':'RACE',512,36,52,yellow);
 line(timer,1003,36,50,white,'right');
 box(0,67,1024,3,'#40505b');
 function cell(x,row,name,value,col=white){
   const y=78+130*row;
   box(x,y,266,124,'#0f161b');
   line(name,x+133,y+27,39,'#9fc5d2');
   line(value,x+133,y+86,75,col,'center',245)
 }
 cell(10,0,'BBAL',((s.brakeBias??.51)*100).toFixed(1),yellow);
 cell(10,1,'DRS',drs,s.drs>.5?green:s.drsReady?yellow:white);
 cell(10,2,'MODE',pit?'PIT':push?'OT':'STD');
 cell(748,0,'CHG',Math.round(25*s.energy)+'%',s.energy<.6?red:green);
 cell(748,1,'ERS kW',(net>0?'+':'')+net,net<0?green:blue);
 cell(748,2,'LAP',s.lap);
 line(gear,512,238,336,white);
 line(Math.round(Math.abs(s.speed)*3.6),513,420,114,green);
 const rpm=Math.round(s.rpm);
 box(0,469,1024,111,'#0d1318');
 for(let i=0;i<15;i++){
   box(12+67*i,484,58,25,rpm>=9400+i*216?(i<5?green:i<10?red:blue):'#20303a')
 }
 line('KM/H',20,548,43,green,'left');
 line(rpm+' RPM',1001,548,51,rpm>12330?yellow:white,'right');
 line(s.shifting>0?'SHIFT':'',424,548,43,yellow)
}
