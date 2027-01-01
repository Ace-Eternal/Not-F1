// Run with Node only. Times are milliseconds, logged to microsecond precision.
'use strict';
const assert=require('node:assert/strict');
const {stats}=require('./frame_stats.cjs');
const steady=Array.from({length:60},(_,i)=>[i%3===2?16.666:16.667,i+1]);

function check(rows,expected){
 const measured=stats(rows);
 for(const [key,value] of Object.entries(expected))assert.equal(measured[key],value,key)
}
check(steady.slice(1),{windows:0,low1s:null,minPaints:null,below60:0});
check(steady,{windows:1,fps:60,low1s:60,minPaints:60,below60:0,endMetre:60});
// A one-microsecond overrun rounds to 60.00 FPS but still fails the threshold.
check([...steady,[16.668,61]],{windows:2,low1s:60,minPaints:59,below60:1,endMetre:61});
check([...steady,[100,61]],{windows:2,low1s:55,minPaints:55,below60:1,maxMs:100,over24ms:1});
check([[1250,1]],{windows:1,low1s:.8,minPaints:0,below60:1,maxMs:1250});
console.log('Frame statistics OK: one-second boundaries, stalls and short samples');
