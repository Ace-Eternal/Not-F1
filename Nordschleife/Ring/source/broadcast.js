// All tripods are fixed in world coordinates. Cuts choose a sight line
// entirely on the road side of the safety fence, with a short lead.
function mountTelephotos(){
 const seats=[],step=82;
 for(let s=0;s<trackLength;){
    const end=Math.min(trackLength,s+step);
    const near=s-80<K.joints.at(-1)&&end+28>K.joints[0]||
               s-35<K.littleJoints.at(-1)&&end+12>K.littleJoints[0];
    const a=guide.at(s+16),c=guide.at(s+46);
    const turn=Math.max(Math.abs(a.curve),Math.abs(c.curve));
    const length=near?27:turn>.022?36:turn>.01?52:turn>.005?66:step;
    const stop=Math.min(trackLength,s+length);
    const back=(seats.length%3)===1;
    const q=wrapStation(back?s-16:stop+13),v=guide.at(s+length*.5);
    const side=v.curve>0?1:-1;
    const shoulder=krOffset(q,side>0?'right':'left');
    const d=shoulder-side*(near?.31:1.03);
    const height=near?1.64:turn>.018?2.05:2.59+(seats.length%4)*.59;
    const reach=near?3.02:turn>.008?3.2:3.48;
    seats.push([stop,q,d,height,reach]);s=stop;
 }
 karBroadcast.seats=seats;
}
function karBroadcast(st,eye,current){
 const seats=karBroadcast.seats;
 let index=seats.findIndex(a=>st<a[0]);
 if(index<0)index=seats.length-1;
 if(index!==current){
    const [,s,d,h]=seats[index],p=sample(s);
    eye.set(p.x+p.rx*d,roadY(s,d)+h,p.z+p.rz*d);
 }
 return index;
}
