const fs=require('fs'),xs=[0,1.72,-1.72,3.44,0,-3.44,5.1,1.7,-1.7,-5.1,3.4,-3.4],lag=[0,7,7,14,14,14,21,21,21,21,28,28]
function gpSlot(i){return {s:-(12.5+4.5*i+3.56),d:i%2?2.57:-2.57}}
function smooth(a,b,t){let x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*(3-2*x)}
eval(fs.readFileSync('.codex/grid04/path.js','utf8'))
let hits={},min=1e3
for(let f=0;f<672;f++){
 const t=f/48
 for(let i=0;i<12;i++){
 let [s,x]=pose(i,t)
 for(let j=0;j<i;j++){
 let [r,y]=pose(j,t)
 if(Math.abs(s-r)<5.8&&Math.abs(x-y)<2.17)hits[i+'-'+j]=t
 if(Math.abs(x-y)<2.17)min=Math.min(min,Math.abs(s-r))
 }
 }
}
console.log(hits,min)
let minV=1e9,maxV=0
for(let i=0;i<12;i++){
for(let f=0;f<=672;f++){
 const t=f/48,speed=(pose(i,t)[0]-pose(i,t-1/48)[0])*48
 minV=Math.min(minV,speed);maxV=Math.max(maxV,speed)
}
console.log(i,pose(i,14))
}
console.log(minV,maxV)
