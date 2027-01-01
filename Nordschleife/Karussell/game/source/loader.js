// The same project car files are used from both the Play folder and the Garage.
const krBase='../Nordschleife/Karussell/game/assets/';
const krRuntime=window.krRuntime=Object.create(null);
const K=Object.create(null);
const el=id=>document.getElementById(id);
const tell=text=>{el('loadInfo').textContent=text};
const readSetting=(key,fallback='')=>{try{return localStorage.getItem('not-f1.karussell.'+key)??fallback}catch{return fallback}};
const storeSetting=(key,value)=>{try{localStorage.setItem('not-f1.karussell.'+key,String(value))}catch{}};
const loadScript=name=>new Promise((ok,bad)=>{
 const s=document.createElement('script');s.src=krBase+name+'.js';
 s.onload=()=>{s.remove();ok()};s.onerror=()=>{s.remove();bad(Error('找不到资源 '+name+'.js'))};
 document.head.append(s);
});
async function decodeKar(key){
 const [table,b64]=krRuntime[key];
 delete krRuntime[key];
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(b64):Uint8Array.from(atob(b64),v=>v.charCodeAt(0));
 const buffer=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const types={int16:Int16Array,uint16:Uint16Array,uint8:Uint8Array,uint32:Uint32Array,float32:Float32Array};
 for(const [k,[kind,start,n]] of Object.entries(table))K[k]=new types[kind](buffer,start,n);
}
async function unpackMaps(bundle){
 const loader=new THREE.TextureLoader(),out={};
 await Promise.all(Object.entries(bundle).map(async([id,url])=>{
   const map=await loader.loadAsync(url);map.name='Karussell / '+id;
   if(id.startsWith('Gauntlet'))map.flipY=false;
   if(!/(N|NR)$/.test(id)&&!['sky','probe','zinc','tyre','stone','traffic','sunlight','horizon','land','paint','patina','lane'].includes(id))map.colorSpace=THREE.SRGBColorSpace;
   map.wrapS=map.wrapT=THREE.RepeatWrapping;
   if(['sunlight','traffic','paint','patina','lane','land'].includes(id))map.wrapS=map.wrapT=THREE.ClampToEdgeWrapping;
   if(id==='sky'||id==='horizon')map.wrapT=THREE.ClampToEdgeWrapping;
   map.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),['zinc','tyre','stone','stoneNR','traffic','asphalt','asphaltNR','paint','patina','lane'].includes(id)?8:4);
   out[id]=map;
 }));
 return out;
}
const catalog=[
 ['w11','Mercedes','W11','2020'],['rb20','Red Bull','RB20','2024'],['mp421','McLaren','MP4-21','2006'],['x01','UNO','X-01','Unlimited'],
 ['rb14','Red Bull','RB14 · 33','2018'],['rb14d','Red Bull','RB14 Disruptobull · 3','2018'],
 ['w17','Mercedes','W17 · 63','2026'],['mac26','Cadillac','MAC-26 · 11','2026'],['w14','Mercedes','W14 · 44','2023'],['e20','Lotus','E20','2012'],
 ['sf26','Ferrari','SF-26 · 44','2026'],['rb22','Red Bull','RB22 · 03','2026'],['r26','Audi','R26 柏林版','2026'],['r26-27','Audi','R26 · 27','2026']
];
const selectionKey=location.hash.slice(1).replace(/-(cockpit|demo|chase|photo)$/,'');
const previousCar=readSetting('car','sf26');
let selection=carKeys.indexOf(selectionKey||previousCar);
if(selection<0)selection=carKeys.indexOf('sf26');
const model=carKeys[selection];
const carMeta=catalog.find(entry=>entry[0]===model);
const held=new Set(),garage=carKeys.map(()=>null);
const options={sound:readSetting('audio','1')==='1',music:false,inspect:false,watch:false,studio:false,hud:true,paused:false,
 view:location.hash.endsWith('-cockpit')?1:location.hash.endsWith('-chase')?0:clamp(Number(readSetting('camera','0'))||0,0,4)};
const grandPrix=null,woodlandTrip=null;
const inspection={mainLens(){return false},w14Part(){return 0}};
let quality=clamp(Number(readSetting('quality','2'))||0,0,2),frame=0,dirty=true,snap=true;
let car,dynamics,state,silverArrows,redBull,mclaren,scans,maps,forest,barriers,film,placeCamera,audio;
async function loadHybrid(id){
 await loadScript(id+'-data');
 const m=prepareHybrid(id+'-data');
 await m.ready;
 return m
}
async function prepareVehicle(){
 const prepare={w17:prepareW17,w14:prepareW14,mac26:prepareMAC26,sf26:prepareSF26,rb22:prepareRB22}[model];
 if(prepare)await prepare();
 if(model==='w11')silverArrows=await loadHybrid('w11');
 if(model==='x01'){
   const images=await unpackMaps(krRuntime.xGloves);
   for(const [k,v] of Object.entries(images)){v.flipY=false;v.colorSpace=k==='Glove44'?THREE.SRGBColorSpace:THREE.NoColorSpace}
   silverArrows={images};
 }
 if(model==='rb20'||audiKey(model))redBull=await loadHybrid('rb20');
 if(model==='mp421')mclaren=await loadHybrid('mp421');
 if(rb14Key(model))await prepareRB14(model);
 if(rb14Key(model)||model==='rb22')redBull={data:{arms:krRuntime.rbArms}};
 if(audiKey(model))await prepareAudi(model);
}
async function loadResources(){
 tell('正在读取测绘路面与 '+carMeta[2]);
 await Promise.all([
  ...['kar-terrain','kar-trees'].map(async key=>{await loadScript(key);await decodeKar(key)}),
  ...['vd-woodland','vd-materials','vd-gloves','vd-engines','kar-maps','driver'].map(loadScript)
 ]);
 tell('正在准备 '+carMeta[1]+' 的轮胎与驾驶舱');
 await Promise.all([prepareVehicle(),unpackMaps(krRuntime['vd-materials']).then(t=>scans=t),unpackMaps(krRuntime.maps).then(t=>maps=t)]);
 tell('正在生成林地与护栏');
}
