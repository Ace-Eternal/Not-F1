// Lazy single-file decoder. Use the browser's native path when available.
// A manual byte loop avoids a second array of every byte in older browsers.
function embeddedBytes(id){
 const el=document.getElementById(id);
 if(!el||!el.textContent)throw Error('Missing offline asset '+id);
 const raw=el.textContent;
 el.textContent='';
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(raw);
 const text=atob(raw),buf=new Uint8Array(text.length);
 for(let i=0;i<text.length;i++)buf[i]=text.charCodeAt(i);
 return buf
}
function inflateBytes(bytes){
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')))
}
async function inflateAsset(id){
 const text=await inflateBytes(embeddedBytes(id)).text();
 document.getElementById(id).textContent=text
}
async function getGLB(id){
 const element='vd-car-'+id;
 const data=embeddedBytes(element);
 if(document.getElementById(element).hasAttribute('data-compressed'))
    return inflateBytes(data).arrayBuffer();
 return data.buffer
}
const offlineModels=new Map();
function offlineModel(key){
 if(key==='x01')return 'w11';
 if(key==='r26'||key==='r26-27')return 'rb20';
 return ['w11','rb20','mp421'].includes(key)?key:null
}
async function loadCarData(index){
 const key=offlineModel(carKeys[index]);
 if(!key)return;
 if(offlineModels.has(key))return offlineModels.get(key);
 const request=(async()=>{
   const id=key+'-data';
   await inflateAsset(id);
   const bundle=prepareHybrid(id);
   await bundle.ready;
   if(key==='w11')silverArrows=bundle;
   if(key==='rb20')redBull=bundle;
   if(key==='mp421')mclaren=bundle
 })();
 offlineModels.set(key,request);
 return request
}
const baseMaps=Promise.all(['vd-materials','vd-woodland','vd-engines','vd-gloves'].map(inflateAsset));
