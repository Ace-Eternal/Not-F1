// Load the exact physics and contact grid shipped to the offline browser.
const work=require('node:path').resolve(__dirname,'../work');
const fs=require('node:fs'),zlib=require('node:zlib'),assert=require('node:assert/strict');
fs.mkdirSync(work,{recursive:true});process.chdir(work);fs.mkdirSync('../checks',{recursive:true});
global.window={krRuntime:{}};require('../assets/kar-terrain.js');
const [table,b64]=window.krRuntime['kar-terrain'],buf=zlib.gunzipSync(Buffer.from(b64,'base64')),K={};
for(const [k,[n,i,l]]of Object.entries(table)){
 const A={float32:Float32Array,uint32:Uint32Array,uint8:Uint8Array,int16:Int16Array}[n];K[k]=new A(buf.buffer,buf.byteOffset+i,l)
}
const source=fs.readFileSync('../assets/race.js','utf8');
function cut(a,b){
 const begin=source.indexOf(a),end=source.indexOf(b,begin+a.length);
 assert(begin!==-1 && end>begin,'missing production code: '+a);
 return source.slice(begin,end);
}
const base=cut('const clamp=(x','const scene=new THREE.Scene()');
const physics=cut('function makePhysics(','const krBase=');
const helpers=fs.readFileSync('../source/contact.js','utf8'),guideSource=fs.readFileSync('../source/guide.js','utf8');
assert(source.includes(helpers));assert(source.includes(guideSource))
const moduleSource=`'use strict';
${base}
${physics}
${helpers}
${guideSource}
${cut('function carPhysics(demo=false)','const turnKeys=')}
const carKeys=['w11','rb20','mp421','x01','w17','mac26','w14','e20','sf26','rb22','r26','r26-27'];
const audiKey=k=>k==='r26'||k==='r26-27'; const guide=makeGuide(),report=[];
const held=new Set(),options={watch:false};let selection,dynamics,state,run,assist;
const menu=()=>{},storeSetting=()=>{},recordName=()=>{};
${cut('function runStep(h)','function renderDrive(')}
return {names:carKeys,krContact,krRailContact,makePhysics,nearRoad,sample,roadY,krOffset,ground,karOnSlab,karJointDistance,guide,runFinish,
 runStep,held,start(i,on){selection=i;dynamics=carPhysics();state=dynamics.state;run={elapsed:0,best:0,ended:false,valid:true,next:60,top:0,enter:null,exit:null};assist=on;held.clear();return {state,run,dynamics}}};`;
const api=Function('K',moduleSource)(K);
module.exports={K,...api};
