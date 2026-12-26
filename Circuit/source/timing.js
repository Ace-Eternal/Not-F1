// The scoring tower is visible from the last bend. Its two sides show the same
// lap data as the cockpit, sampled at the display's own ten hertz refresh rate.
function timekeeper(kit){
 const {site,iron,al,linen,black,sand,red,green,ochre,metal,enamel,cement,pane,lamp,damper,pi}=kit;
 const b=site('Cronometragem / torre',-13.92,0,72.6,.293,440);
 const {box,beam,hoop,oval,sign,flag}=b;
 box(0,.25,0,5.8,.76,3.84,0xaca391,cement);
 box(0,2.91,0,3.25,4.71,2.57,0xacaa94,cement);
 box(0,4.412,0,5.751,.474,2.471,iron,metal);
 box(0,9.833,0,5.654,10.533,1.723,0x23272a,metal);
 for(let u of [-1,1]){
   box(0,3.95,u*1.408,4.4,.16,.349,0xffebd3,lamp);
   box(0,14.13,u*.889,5.497,1.52,.177,green);
   sign('vale',0,14.12,1.011*u,5.432,1.328,u>0?0:pi);
   sign('radio',0,2.87,1.308*u,3,.757,u>0?0:pi);
   for(let j=0;j<4;j++){
     const y=4.714+j*2.837;
     box(0,y,.961*u,5.638,.124,.467,iron);
     box(0,y+.057,1.177*u,5.597,.045,.047,sand,metal)
   }
   for(const e of [-1,1]){
     box(2.727*e,9.72,.821*u,.192,10.34,.174,0xb7b1a4,metal);
     hoop(1.116*e,2.329,1.324*u,.139,3.543,iron);
     beam([1.164*e,2.97,1.331*u],[2.41*e,4.36,1.072*u],.119,iron);
   }
   hoop(-2.998,7.833,.33*u,.073,14.891,iron);
   oval(2.54*u,15.33,0,.157,.236,.157,0xec4b21,lamp);
 }
 for(let j=0;j<46;j++)box(-3.004,.774+j*.312,0,.056,.055,.716,al,metal);
 for(let i=0;i<8;i++){
   box(2.83,6.198+i*.459,0,.038,.194,1.129,0x171f20);
   for(let j=0;j<3;j++)box(2.865,6.134+i*.459+j*.065,0,.066,.029,1.141,al,metal,0,0,.211)
 }
 box(0,15.092,0,5.94,.271,2.47,0xb92c1b,metal);
 box(0,15.228,0,5.65,.045,2.147,al,metal);
 flag(-1.301,15.182,0,4.707,2.682,.367);
 hoop(1.888,16.32,.051,.098,2.37,iron);
 oval(1.888,17.593,.051,.163,.192,.176,0xf34521,lamp);
 const parent=b.finish();
 const panel=tex(512,832,()=>{}),g=panel.image.getContext('2d');
 panel.name='Timing matrix / current lap';
 const leds=new THREE.MeshBasicMaterial({map:panel});
 leds.name='Dot matrix lamps';leds.color.setRGB(1.68,1.47,1.248);
 const plane=new THREE.PlaneGeometry(5.175,8.393);
 for(let f of [-1,1]){
   const mesh=new THREE.Mesh(plane,leds);
   mesh.name='Cronometragem / display';mesh.position.set(0,8.956,.924*f);
   mesh.rotation.y=f>0?0:pi;parent.add(mesh)
 }
 const pad=(x,w)=>String(x).padStart(w,'0');
 const timer=sec=>pad(Math.floor(sec/60),1)+'.'+pad(Math.floor(sec%60),2)+'.'+pad(Math.floor(100*sec)%100,2);
 let prev='',shownAt=-Infinity;
 return function display(s){
   if(!parent.visible&&prev)return;
   // Speed changes on almost every frame under braking. Sample it with the
   // tower clock to avoid rebuilding and uploading the 512 × 832 board at RAF.
   if(!snap&&clock-shownAt<.099)return;
   shownAt=clock;
   const lap=pad(s.lap,2),speed=pad(Math.round(Math.abs(s.speed)*3.6),3);
   const time=s.timing?timer(Math.floor(s.lapTime*10)*.1):'0.00.00';
   const next=lap+speed+time;
   if(next===prev)return;
   prev=next;g.fillStyle='#12181b';g.fillRect(0,0,512,832);
   g.textAlign='center';g.textBaseline='middle';
   const font=' Menlo, Courier New, monospace';
   for(let [j,label,num] of [[0,'VOLTA',lap],[1,'KM/H',speed],[2,'TEMPO',time]]){
     const y=277*j;
     g.fillStyle='#f2e9c7';g.font='bold 45px'+font;g.fillText(label,256,y+47);
     g.fillStyle='#ffa531';g.shadowBlur=5;g.shadowColor='#ec5b1d';
     g.font='bold '+(j===2?111:182)+'px'+font;g.fillText(num,256,y+165,472);g.shadowBlur=0;
     g.fillStyle='#3c4646';g.fillRect(11,y+267,490,2)
   }
   g.fillStyle='#07090d62';
   for(let y=0;y<832;y+=5)g.fillRect(0,y,512,1);
   for(let x=0;x<512;x+=5)g.fillRect(x,0,1,832);
   panel.needsUpdate=true;
 }
}
