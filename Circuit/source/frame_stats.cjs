'use strict';
const rounded=value=>+value.toFixed(2);
function stats(rows){
 // The log records thousandths of a millisecond. Accumulate those as
 // integers so an exact one-second boundary never loses a paint to drift.
 const us=rows.map(row=>Math.round(row[0]*1000)),second=1000000;
 const dt=rows.map(row=>row[0]).sort((a,b)=>a-b),n=dt.length;
 const span=us.reduce((sum,t)=>sum+t,0);
 const at=q=>dt[Math.ceil(n*q)-1];
 let elapsed=0,first=0,min=Infinity,atMetre=null,windows=0,below60=0,minPaints=Infinity;
 // Shortest run of complete frame intervals ending at each frame that
 // covers a second. Retain the actual time, including stalls and overshoot.
 for(let i=0;i<n;i++){
   elapsed+=us[i];
   while(elapsed-us[first]>=second)elapsed-=us[first++];
   if(elapsed<second)continue;
   // Count also the completed paints in [t - 1s, t), including a
   // paint exactly at the left edge and excluding the current one.
   minPaints=Math.min(minPaints,i-first+Number(elapsed===second));
   const rate=second*(i-first+1)/elapsed;
   windows++;if(rate<60)below60++;
   if(rate<min){min=rate;atMetre=rows[i][1]}
 }
 return {frames:n,fps:span?rounded(n*second/span):null,low1s:windows?rounded(min):null,
   windows,below60,minPaints:windows?minPaints:null,endMetre:atMetre,
   p95ms:at(.95),p99ms:at(.99),maxMs:dt[n-1],over24ms:dt.filter(t=>t>24).length}
}
module.exports={stats,rounded};
